"""Certified annual Voloshcha copy misfiled in AGAD 298/88, pp59–73.
Only local records or marriages involving a local spouse. Copy births are linked
rather than inventing duplicate life events. Deaths and marriages can be primary
sources where original registers are absent. Source images are linked, not hosted.
"""
import csv,sqlite3,uuid,datetime,re
from pathlib import Path
from ingest_original6360 import uid as original_uid, pair_surname
from ingest_births import person_name
from ingest_houses import uid as huid
BASE=Path(__file__).parent
REF='AGAD 1/298/0/-/88 — Voloshcha 1881 certified register'
URL='http://agadd2.home.net.pl/metrykalia/298/sygn.%2088/album/index.html'
SCAN='http://agadd2.home.net.pl/metrykalia/298/sygn.%2088/album/slides/1_298_0_0_88_{}.jpg'
CAT='https://www.szukajwarchiwach.gov.pl/en/web/guest/jednostka/-/jednostka/17815713?refererPlid=678730'
def uid(x):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-agad-298-88-1881:'+x))
# Map source death entries to reviewed corresponding birth observations. Existing
# birth-register death annotations are not independent events; preserve differing
# dates as competing evidence rather than claim a second death.
DEATH_MATCH={
 (67,1):(8908,'right row 2'),(67,2):(8908,'left row 1'),(67,4):(8902,'left row 2'),(67,7):(8907,'left row 2'),(67,8):(8903,'left row 1'),(67,11):(8873,'right row 6'),(67,10):(8902,'right row 4'),(67,12):(8903,'right row 3'),
 (68,6):(8887,'right row 3'),(68,10):(8912,'left row 4'),(68,11):(8912,'left row 2'),(68,12):(8877,'right row 3'),(68,15):(8911,'left row 2'),(68,16):(8907,'right row 3'),(69,3):(8857,'left row 7'),(69,5):(8913,'right row 5'),(69,6):(8913,'right row 6'),
}
# Identity-only joins for adult deaths supported by named household and other
# contemporary records; no speculative surname-only joins.
DEATH_ADULT={(67,3):(8906,'left row 5','father')}
# p67r8 is left unresolved until the apparent conflicting date annotation and
# sibling chronology are independently checked. p72r2 has prior spouse candidate.
DEATH_NOTES={(67,2):'Same household, named father and child, exact day/month but birth annotation reads 1884 vs death register 1881 and age one; retain discrepancy.',(67,7):'Death register 28 Jan vs birth annotation 29 Jan; matching child, father, house and age.',(68,6):'Same named father, child, date, age, divergent house 55 at death vs 22 at birth; not inferred residence continuity.',(68,11):'Same child, father, house and age; birth annotation day qualified, use certified death date separately.',(68,12):'Same child, named father, house and age; death register June vs birth annotation July; competing dates retained.',(69,6):'Charitina on original birth vs Christina on death copy, named mother/house/date all agree; birth omitted from annual copy.',(67,10):'Same child, father, house and age, original birth lacks death annotation.',(67,8):'Same child, father, house and age; original birth annotation qualified and unnormalized, preserve the death-register date.',(67,11):'1875 birth in h65 to Andreas Kuspis and Anna, named child, age close to six. Distinct later Pelagia born 1882.',(69,3):'1872 birth in h39 to Pantalemon Lew, child age nine, matching source context.'}
PAGES={59:('0045',6,'birth',7),60:('0046',6,'birth',7),61:('0046',6,'birth',7),62:('0047',6,'birth',7),63:('0047',6,'birth',7),64:('0048',4,'birth',6),65:('0048',6,'birth',6),66:('0049',2,'birth',2),67:('0049',14,'death',16),68:('0050',12,'death',16),69:('0050',6,'death',11),70:('0051',5,'marriage',6),71:('0052',5,'marriage',6),72:('0052',5,'marriage',6),73:('0053',3,'marriage',3)}
SHA={'0044': '7e2de9385ea17280f3edd8e71e8f0bfb85998c21e7d38cac18e55e08f3d5cfcf', '0045': '4613b5e7f12a0259d41043ea56702bc249c577e01fdc52eb2b138fefdf420d46', '0046': '0ec889d2d35364ef0350e831ed82efaa4e8f100deebb706300232a432eae9254', '0047': 'd3559647401362154b3597a1ad17d667cbd950e10c52700395ff0c46c32ce26a', '0048': '5d6a12cafc2f9b04e8faffc45559a6811c636af7eeb8b66d3370447381576a87', '0049': '4b4f00fd01ca80e8940d812bd9698d31e0b8ce8e312b1dc5837b966ac0522572', '0050': 'ea90a759efd7550206f61ca589e1a4135137c3fce860f8d40768b790e4e36b71', '0051': '4cf18fe551405baa814457d3cd833f6e37b25dc1dd673e364a630e14584d37ec', '0052': 'd8f3e7af33a60383574a71ddf05d0f2092b0ae4dea4a81c6725de429ed167f83', '0053': '94dd19a68a12b076b088449892bda15c3901671f8475cd8a902b82195a1ba9cc'}
def field(c,rid,k,v,norm=None,note=None,qualified=False):
 c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v or None,norm,'blank' if not v else 'qualified' if qualified or '[' in v else 'clear',note))
def record(c,rid,pg,row,t,fields,note,script='Latn'):
 tr=' | '.join(f'{k}: {v or "[blank]"}' for k,v in fields.items())
 c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,str(row),t,tr,script,'qualified' if note or '[' in tr.replace('[blank]','') else 'clear',note or None))
 for k,v in fields.items():field(c,rid,k,v,v if k in ('birth_date','baptism_date','death_date','burial_date','date') and v else None)
 return tr

def obs(c,rid,role,raw,event_links=(),sn=None,pid=None,age=None,key=None,note=None):
 if not raw:return None
 oid=uid(rid+':obs:'+(key or role));p=pid or uid(rid+':person:'+(key or role))
 if not pid:c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(p,'2026-12-31T00:00:00Z','provisional'))
 c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,p,role,raw,'Latn',age or None,note or 'Explicit source role; reference does not establish physical presence.'))
 actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
 c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':literal'),actual,oid,raw,'Latn',None,'as_written','observed',note))
 if sn and '[' in sn:sn=None
 names=person_name(raw,sn)
 if names:
  for val,sc,kind in [(names[0],'Cyrl','canonical_ukrainian'),(names[1],'Latn','latin_alias')]:c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,val,sc,'uk',kind,'proposed','Proposed normalized or transliterated search form.'))
 for e,rr in event_links:c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(e,oid,rr))
 return actual

def prior(c,img,row,role):
 rid=original_uid(f'{img}:{row}');rows=c.execute('SELECT person_id FROM observation WHERE source_record_id=? AND role=?',(rid,role)).fetchall();assert len(rows)==1,(img,row,role,rows);return rows[0][0],rid

def latin_date(v):
 d=datetime.date.fromisoformat(v);month=['Januarii','Februarii','Martii','Aprilis','Maji','Junii','Julii','Augusti','Septembris','Octobris','Novembris','Decembris'][d.month-1]
 return f'{d.day} {month} {d.year}'

def event(c,rid,kind,date,house,locality='Voloshcha',literal=None):
 if date:datetime.date.fromisoformat(date)
 eid=uid(rid+':'+kind);c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,kind,literal or (latin_date(date) if date else None),date,'day' if date else 'unknown','Gregorian (assumed)' if date else None,locality,locality,house or None,rid));return eid

def rel(c,rid,a,p,b,e,note='Explicit source relationship.',key=None):
 if a and b and a!=b:c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':rel:'+(key or p)),a,p,b,e,rid,'observed',note))

def house(c,rid,eid,number,role):
 scope='Voloshcha';era='Numbering era unresolved';did=huid('designation:'+scope+'|'+era+'|'+number)
 c.execute('INSERT OR IGNORE INTO house_designation VALUES(?,?,?,?,?)',(did,number,scope,era,'provisional'));did=c.execute('SELECT id FROM house_designation WHERE number_literal=? AND locality_scope=? AND numbering_era=?',(number,scope,era)).fetchone()[0]
 c.execute('INSERT OR IGNORE INTO house_number_observation VALUES(?,?,?,?,?,?,?)',(huid('observation:'+eid+'|'+number),did,eid,rid,number,scope,role))

def birth(c,r,pg,link):
 rid=uid(f'{r["page"]}:{r["row"]}');p,old=prior(c,r['original_image'],r['original_row'],'child');ev=c.execute("select id,date_normalized,house_number_original from event where source_record_id=? and event_type='birth'",(old,)).fetchone();assert ev
 fields={k:v for k,v in r.items() if k not in ('page','row','image','original_image','original_row','notes')};fields['religion']='Catholica';fields['parents_condition']='Agricola';fields['sponsor_condition']='Agricola'
 note='Certified annual copy matched by reviewed child, parents and sequence; not independent evidence of event. '+r['notes'];tr=record(c,rid,pg,r['row'],'birth_copy',fields,note)
 c.execute('INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)',(rid,old,'certified_copy_of',note))
 field(c,old,'agad_1881_birth_copy',f'{REF}; p. {r["page"]}, row {r["row"]}',link,note+' | '+tr,True)
 for k,v,oldv in [('birth_date',r['birth_date'],ev[1]),('house',r['house'],ev[2])]:
  if v!=oldv:field(c,old,'agad_1881_'+k,v,v,'Certified copy conflicts with original: '+str(oldv)+'; both claims remain. '+link,True)
 if r['house']!=ev[2]:house(c,rid,ev[0],r['house'],'alternate_copy_house')

def death(c,r,pg,link):
 key=int(r['page']),int(r['row']);rid=uid(f'{r["page"]}:{r["row"]}');note=r['notes']+' '+DEATH_NOTES.get(key,'')
 fields={k:v for k,v in r.items() if k not in ('page','row','image','notes')};fields['religion']='Catholica';fields['death_date_literal']=latin_date(r['death_date']);fields['burial_date_literal']=latin_date(r['burial_date'])
 p=old=None;old_death=None
 if key in DEATH_MATCH:
  p,old=prior(c,*DEATH_MATCH[key],'child');old_death=c.execute("select id,date_normalized from event where source_record_id=? and event_type='death'",(old,)).fetchone()
 if key in DEATH_ADULT:p,old=prior(c,*DEATH_ADULT[key])
 tr=record(c,rid,pg,r['row'],'death_copy_comparison' if old_death else 'death_and_burial',fields,note.strip())
 if old_death:
  eid,old_date=old_death;note+=' Local certified annual death register compared with birth-register death annotation, not a second death event.'
  c.execute('INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)',(rid,old,'parallel_register_entry',note))
  field(c,old,'agad_1881_death_'+str(key[0])+'_'+str(key[1]),f'{REF}; p. {r["page"]}, row {r["row"]}',link,note+' | '+tr,True)
  if r['death_date']!=old_date:field(c,old,'agad_1881_death_date',r['death_date'],r['death_date'],'Different death date from birth annotation '+old_date+'; '+link,True)
  house(c,rid,eid,r['house'],'death_register_house')
 else:eid=event(c,rid,'death',r['death_date'],r['house'])
 burial=event(c,rid,'burial',r['burial_date'],None)
 raw=r['name_phrase'];links=[(burial,'deceased')]+([] if old_death else [(eid,'deceased')])
 deceased=obs(c,rid,'deceased',raw,links,r['deceased_surname'] or None,p,r['age_as_written'],note=note.strip())
 if r['related_name']:
  relrole=r['related_role'];relpid=None
  if old and key in DEATH_MATCH:
   matches=c.execute('select person_id from observation where source_record_id=? and role=?',(old,relrole)).fetchall()
   if len(matches)==1:relpid=matches[0][0]
  other=obs(c,rid,relrole,r['related_name'],[] if old_death else [(eid,relrole)],pair_surname(r['related_name']),relpid)
  rel(c,rid,other,{'father':'father_of','mother':'mother_of','spouse':'spouse_of'}[relrole],deceased,eid)

def marriage(c,r,pg):
 rid=uid(f'{r["page"]}:{r["row"]}');note=r['notes'];fields={k:v for k,v in r.items() if k not in ('page','row','image','notes')};fields['date_literal']=latin_date(r['date']);fields.update(groom_house_scope=r['groom_locality'],bride_house_scope=r['bride_locality'],groom_religion='Catholica',bride_religion='Catholica')
 # Both local/nonlocal source numbers retained but scopes are explicit.
 tr=record(c,rid,pg,r['row'],'marriage',fields,note,'Zyyy' if 'Cyrillic' in note or 'consent' in note or 'approval' in note else 'Latn')
 e=event(c,rid,'marriage',r['date'],';'.join(dict.fromkeys([r['groom_house'],r['bride_house']])))
 participants={}
 for role in ['groom','bride']:
  raw=r[role+'_phrase'];nm=r[role+'_name'];p=obs(c,rid,role,raw,[(e,role)],pair_surname(nm),age=r[role+'_age']);participants[role]=p
  for k in ['father','mother']:
   ref=r[role+'_'+k];q=obs(c,rid,role+'_'+k+'_reference',ref,[(e,role+'_'+k+'_reference')],ref.split()[-1] if ref else None)
   rel(c,rid,q,k+'_of',p,e,key=role+'_'+k)
 rel(c,rid,participants['groom'],'spouse_of',participants['bride'],e)
 for k in ['witness1','witness2']:obs(c,rid,'witness',r[k],[(e,'witness')],pair_surname(r[k]),key=k)
 if (int(r['page']),int(r['row'])) in [(72,6),(73,3)]:
  raw='Nicolaum Kociubaylo' if r['page']=='72' else 'Basilium Matyk';q=obs(c,rid,'bride_prior_spouse_reference',raw,[(e,'bride_prior_spouse_reference')],pair_surname(raw));rel(c,rid,q,'former_spouse_of',participants['bride'],e)
 if (int(r['page']),int(r['row']))==(73,3):
  field(c,rid,'kinship_degree_as_written','третьей ровной степени сродства','third equal degree','Consistory dispensation dated 16 November 1881; docket 649 reading qualified; specific common ancestors not documented here.',True)
  field(c,rid,'consistory_permission_date','16. Листопада 1881','1881-11-16','Przemyśl consistory permission; number read 649, qualified.',True)
  field(c,rid,'widowhood_permission_date','25. Листопада 1881','1881-11-25','Sambor c.k. starostwo no. 15293; permission from waiting period.')
  rel(c,rid,participants['groom'],'documented_kinship_to',participants['bride'],e,'Source expressly states third equal degree of kinship dispensation; exact common ancestors unestablished.')

def ingest(c):
 sid=uid('source');c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,REF,'Voloshcha Greek Catholic parish certified annual copies of births, deaths and marriages, 1881, misplaced pp.59–73; former reference 145/USC',URL,None,'certified_copy','Zyyy','Link only; AGAD archive unit description '+CAT+'; certified in Horodyszcze 3/15 February 1882, source copy is not independent of the original birth register.'))
 for page,(img,count,kind,rawcount) in PAGES.items():
  pg=uid('page:'+str(page));link=SCAN.format(img)
  path=BASE/'transcriptions'/f'agad-298-88-1881-{kind}-p{page}.tsv';rows=list(csv.DictReader(path.open(),delimiter='\t'));assert len(rows)==count and len({r['row'] for r in rows})==count
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'Page {page}, image {img}',link,SHA[img],'transcribed',count,f'All {count} locally scoped entries of {rawcount} visible rows; Mainych-only entries excluded; cross-local marriage spouse house scopes retained.'))
  for r in rows:
   if kind=='birth':birth(c,r,pg,link)
   elif kind=='death':death(c,r,pg,link)
   else:marriage(c,r,pg)
  assert c.execute('select count(*) from record where page_id=?',(pg,)).fetchone()[0]==count
  print(page,kind,count)
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('cover'),sid,'Cover, image 0044',SCAN.format('0044'),SHA['0044'],'non_record',0,'Printed parish title for the 1881 annual copies, separates these from the other parish in this unit.'))
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:c.execute('pragma foreign_keys=on');ingest(c)
