"""Original Roman Catholic death register 3592, evidence-sensitive draft.
Apply only after marriage release and verification of each row.
"""
import json,sqlite3,re
from datetime import date
from pathlib import Path
from ingest_births import person_name,surname_token
from ingest_roman3592 import uid,URL
BASE=Path(__file__).resolve().parent

def correct_source_name(c,rid,field,old,new,note):
 value=c.execute('SELECT value_as_written FROM record_field WHERE record_id=? AND field_key=?',(rid,field)).fetchone()
 assert value and value[0] in (old,new),(rid,field,value)
 c.execute("UPDATE record_field SET value_as_written=?,verification='qualified',notes=? WHERE record_id=? AND field_key=?",(new,note,rid,field))
 c.execute("INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)",(rid,'earlier_qualified_'+field+'_reading',old,None,'uncertain',note))
 c.execute('UPDATE record SET exact_transcription=replace(exact_transcription,?,?) WHERE id=?',(old,new,rid))

def reviewed_corrections(c,d):
 for correction in d.get('reviewed_mother_name_corrections',[]):
  rid=correction['record_id'];old=correction['old'];new=correction['new'];note=correction['note']
  correct_source_name(c,rid,'mother',old,new,note)
  for oid,name in c.execute("SELECT id,name_as_written FROM observation WHERE source_record_id=? AND role='mother'",(rid,)).fetchall():
   assert name in (old,new),(rid,oid,name)
   c.execute('UPDATE observation SET name_as_written=? WHERE id=?',(new,oid))
   c.execute("UPDATE name_form SET name=?,notes=? WHERE observation_id=? AND kind='as_written' AND name=?",(new,note,oid,old))
 if not d.get('greek_fire_annotation'):return
 # Original Image149 right row6 says emergency midwife baptism and immediate
 # death. The baptism day cell is overwritten (5/6), while the full death
 # register records 5 May age half an hour. Preserve the recorded 6 and the
 # conflicting margin as independent source claims. The exact baptism day is
 # not established, so do not publish a falsely precise postmortem baptism.
 newborn='2144d05f-f530-5220-a810-c333d62853f7'
 note='Original 7873 Image149 right row6: birth May5; baptism day overwritten (5/6); midwife Maria Zelik baptized her and she died immediately. Original 3592 Image57 right row4 explicitly death May5 age half an hour. The exact baptism day is unresolved; retain literal and month precision.'
 old=c.execute("SELECT date_original,date_normalized FROM event WHERE id='d66444d0-b2f9-5b82-b6e1-b523e6fcc48c' AND source_record_id=?",(newborn,)).fetchone()
 assert old and old[1] in ('1891-05-06','1891-05'),old
 c.execute("UPDATE event SET date_original='Majus 6 [overwritten 5/6; qualified]',date_normalized='1891-05',date_precision='month' WHERE id='d66444d0-b2f9-5b82-b6e1-b523e6fcc48c'")
 c.execute("UPDATE record_field SET verification='qualified',notes=? WHERE record_id=? AND field_key='baptism_literal'",(note,newborn))
 c.execute("INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)",(newborn,'baptism_day_conflict','5/6 May 1891 (overwritten date); death register 5 May, half hour','1891-05','qualified',note))
 c.execute("INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)",(newborn,'death_annotation_reinspection','+ 5/5 891 [qualified]',None,'qualified',note))
 # Birth and death annotation both read Charitina in the enlarged originals.
 par=d['parallel_death_annotations']['57:right row 8']
 for rid in (par['birth_record_id'],par['annotation_record_id']):
  correct_source_name(c,rid,'child',par['earlier_name'],par['reviewed_name'],par['note'])
  for oid,name in c.execute("SELECT id,name_as_written FROM observation WHERE source_record_id=? AND role IN ('child','deceased')",(rid,)).fetchall():
   assert name in (par['earlier_name'],par['reviewed_name']),(oid,name)
   c.execute('UPDATE observation SET name_as_written=? WHERE id=?',(par['reviewed_name'],oid))
   c.execute("UPDATE name_form SET name=?,notes=? WHERE observation_id=? AND name=?",(par['reviewed_name'],par['note'],oid,par['earlier_name']))
 # Re-read the specific Greek original birth: Makarewicz not Mataczewicz.
 fire=d['greek_fire_annotation'];br=fire['birth_record_id']
 note='Original 6360 Image8946 left row4 enlarged scan clearly reads Stephanus Makarewicz, son of Francisci Makarewicz. Earlier misreading retained; do not merge identities on surname alone.'
 for field,old,new in [
  ('father','Stephanus Mataczewicz agricola filius Francisci Mataczewicz et Rosaliae de progenie Heryk','Stephanus Makarewicz agricola filius Francisci Makarewicz et Rosaliae de progenie Heryk'),
  ('paternal_grandfather','Francisci Mataczewicz','Francisci Makarewicz')]:
  correct_source_name(c,br,field,old,new,note)
 for oid,role,name in c.execute("SELECT id,role,name_as_written FROM observation WHERE source_record_id=? AND role IN ('child','father','paternal_grandfather_reference')",(br,)).fetchall():
  c.execute("UPDATE observation SET name_as_written=replace(name_as_written,'Mataczewicz','Makarewicz') WHERE id=?",(oid,))
  c.execute("UPDATE name_form SET name=replace(replace(name,'Mataczewicz','Makarewicz'),'Матачевіч','Макаревич'),notes=? WHERE observation_id=? AND (name LIKE '%Mataczewicz%' OR name LIKE '%Матачевіч%')",(note,oid))
 # Keep original birth record primary for birth/baptism; separate exact marginal annotation evidence.
 old=uid(br+':greek-death-annotation');event=fire['event_id']
 ex=c.execute("SELECT source_record_id,date_normalized FROM event WHERE id=? AND event_type='death'",(event,)).fetchone()
 new=uid(fire['roman_key']);assert ex and ex[0] in (br,new) and ex[1]=='1890-08-29',ex
 page,row=c.execute('SELECT page_id,row_locator FROM record WHERE id=?',(br,)).fetchone()
 c.execute("INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)",(old,page,row+' death annotation','death_annotation','Maria; '+fire['literal'],'Latn','clear',fire['note']))
 for key,val,norm in [('date_literal',fire['literal'],'1890-08-29'),('child','Maria',None),('birth_record_reference',row,br)]:
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(old,key,val,norm,'clear',fire['note']))
 oid=uid(old+':deceased')
 c.execute("INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)",(oid,old,fire['deceased_person_id'],'deceased','Maria','Latn',None,fire['note']))
 # The former source observation also remains a valid participant in the existing event.
 c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(event,oid,'deceased'))
 d['parallel_death_annotations'][fire['roman_key']]={'event_id':event,'annotation_record_id':old,'deceased_person_id':fire['deceased_person_id'],'birth_record_id':br,'note':fire['note']}
 if ex[0]==br:
  c.execute('UPDATE event SET source_record_id=? WHERE id=?',(old,event))

def ingest_certificate(c,d,img,pg):
 cert=d.get('supplementary_death_certificate')
 if not cert or str(cert['image'])!=img:return 0
 rid=uid(img+':'+cert['row'])
 target=uid(img+':'+cert['target_row'])
 assert c.execute("SELECT page_id FROM record WHERE id=?",(target,)).fetchone()==(pg,)
 eid,pid=c.execute("""SELECT e.id,o.person_id FROM event e JOIN event_participation ep ON ep.event_id=e.id JOIN observation o ON o.id=ep.observation_id WHERE e.source_record_id=? AND e.event_type='death' AND e.date_normalized=? AND o.source_record_id=? AND o.role='deceased'""",(target,cert['date_normalized'],target)).fetchone()
 raw={k:v for k,v in cert.items() if k not in ('image','row','target_row','note')}
 c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,cert['row'],'medical_death_certificate',' | '.join(f'{k}: {v}' for k,v in raw.items()),'Latn','qualified',cert['note']))
 for key,val in raw.items():
  norm=val if key in ('date_normalized','burial_permission_date') else None
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,key,val,norm,'qualified' if key in ('cause_literal','age_literal') else 'clear',cert['note'] if key in ('cause_literal','age_literal','burial_permission_literal') else None))
 c.execute('INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)',(rid,target,'parallel_register_entry',cert['note']))
 oid=uid(rid+':observation:deceased')
 c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,'deceased',cert['deceased_literal'],'Latn',cert['age_literal'],cert['note']))
 actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
 assert actual==pid
 c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,'deceased'))
 for label,name,kind in [('literal',cert['deceased_literal'],'as_written'),('former-married','Anna Woźniak','other_alias')]:
  c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+label),pid,oid,name,'Latn',None,kind,'observed',cert['note']))
 return 1

def ingest(c,path):
 d=json.loads(path.read_text())
 reviewed_corrections(c,d)
 sid=uid('source')
 assert c.execute('SELECT 1 FROM source WHERE id=?',(sid,)).fetchone(), 'Run marriage source ingestion first.'
 for img,meta in d['pages'].items():
  rows=[r for r in d['entries'] if str(r['image'])==img]
  assert len(rows)==meta['expected_rows']==len({r['row'] for r in rows})
  pg=uid('page:'+img)
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,'Image '+img,URL+'#file-'+meta['anchor'],meta['sha256'],meta['status'],meta['expected_rows'],meta['note']))
  for r in rows:
   assert r['kind']=='death' and r['date'][:4]<='1906' and (not r['burial_date'] or r['burial_date'][:4]<='1906')
   rid=uid(img+':'+r['row']);eid=uid(rid+':death')
   par=d.get('parallel_death_annotations',{}).get(img+':'+r['row'])
   if par:eid=par['event_id']
   raw={k:v for k,v in r.items() if k not in ('image','row','kind','notes') and v is not None}
   cancelled=bool(r.get('cancelled')) or (img=='49' and r['row']=='right row 3')
   context=bool(r.get('source_only_context'))
   if cancelled:raw['entry_status']='cancelled/outside locality, source only'
   if context:raw['entry_status']='regional obituary recorded in parish register; non-local source only'
   c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'regional_obituary' if context else 'death',' | '.join(f'{k}: {v}' for k,v in raw.items()),'Latn','qualified',r['notes']))
   for k,v in raw.items():
    norm=v if k in ('date','burial_date') else {'F':'female','M':'male'}.get(v) if k=='sex' and 'conflict' not in r['notes'] else None
    vflag='qualified' if '[' in str(v) or '?' in str(v) or k in ('date','date_literal') and r.get('date_qualification') or k in ('sex','house_literal','age_literal') and ('uncertain' in r['notes'] or 'conflict' in r['notes'] or '/' in str(v)) else 'clear'
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,str(v),norm,vflag,None))
   if cancelled or context:continue
   dates=[r['date'],r['burial_date']]
   for val in filter(None,dates):date.fromisoformat(val if len(val)==10 else val+'-01' if len(val)==7 else val+'-01-01')
   # Original stacked numbers remain qualified source literals. Never infer a renumbering or assign a fake composite building. Two legible numbers get two provisional designation observations, without implying continuity.
   h=r.get('house_literal')
   baseline=h if h and re.fullmatch(r'\d+',h) else h.replace('/',';') if h and re.fullmatch(r'\d+/\d+',h) else None
   scope='Voloshcha parish (individual village not established)'
   c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'death',r.get('date_literal',r['date']),r['date'],{10:'day',7:'month',4:'year'}[len(r['date'])],'Gregorian (assumed)',r.get('locality_literal'),scope,baseline,rid))
   prior_person=None
   if par:
    old=par['annotation_record_id']
    existing=c.execute("SELECT source_record_id,date_normalized FROM event WHERE id=? AND event_type='death'",(eid,)).fetchone()
    assert existing and existing[0] in (old,rid) and (r['date'].startswith(existing[1]) or existing[1]==par.get('earlier_date')),(r,existing)
    legacy=c.execute("SELECT DISTINCT person_id FROM observation WHERE source_record_id=? AND role='deceased'",(old,)).fetchall()
    assert len(legacy)==1,(r,legacy)
    prior_person=legacy[0][0]
    if 'reviewed_literal' in par:
     before=par['earlier_literal'];after=par['reviewed_literal'];br=par['birth_record_id']
     # Explicitly re-reviewed marginal source: preserve old literal as an independent qualified field.
     for rr,field in [(old,'date_literal'),(br,'death_annotation_literal')]:
      present=c.execute("SELECT value_as_written FROM record_field WHERE record_id=? AND field_key=?",(rr,field)).fetchone()
      assert present and present[0] in (before,after),(rr,present)
      c.execute("UPDATE record_field SET value_as_written=?,value_normalized=?,verification='qualified',notes=? WHERE record_id=? AND field_key=?",(after,r['date'],par['note'],rr,field))
      c.execute("INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)",(rr,'earlier_qualified_death_reading',before,par['earlier_date'],'uncertain',par['note']))
      if rr==old:
       c.execute("UPDATE record SET exact_transcription=replace(exact_transcription,?,?),notes=? WHERE id=?",(before,after,par['note'],rr))
      else:
       c.execute("UPDATE record SET exact_transcription=replace(exact_transcription,?,?) WHERE id=?",(before,after,rr))

    # Reuse prior event/person identity. Original death row supplies house,
    # date and primary citation; earlier marginal annotation remains intact.
    c.execute("UPDATE event SET source_record_id=?,date_original=?,date_normalized=?,date_precision=?,locality_original=?,locality_normalized=?,house_number_original=? WHERE id=?",(rid,r['date_literal'],r['date'],{10:'day',7:'month',4:'year'}[len(r['date'])],r.get('locality_literal'),scope,baseline,eid))
    c.execute("INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)",(old,rid,'parallel_register_entry',par['note']))
    for extra in par.get('extra_annotation_record_ids',[]):
     # comparison_record_id is unique. Repoint an already-cited parallel
     # annotation to the new event's primary record rather than dropping it
     # from the public graph's one-level comparison links.
     prev=c.execute('SELECT original_record_id,relationship,review_note FROM record_equivalence WHERE comparison_record_id=?',(extra,)).fetchone()
     assert prev and prev[0] in (old,rid) and prev[1]=='parallel_register_entry',(extra,prev)
     if prev[0]==old:
      c.execute('UPDATE record_equivalence SET original_record_id=?,review_note=? WHERE comparison_record_id=?',(rid,prev[2]+' '+par['note'],extra))
    c.execute("INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)",(rid,'parallel_death_annotation_record',old,old,'clear',par['note']))
   bid=uid(rid+':burial') if r['burial_date'] or r.get('burial_reported_literal') else None
   if bid:
    bd=r['burial_date']
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(bid,'burial',r.get('burial_literal') or r.get('burial_reported_literal') or bd,bd,{10:'day',7:'month',4:'year'}[len(bd)] if bd else 'unknown','Gregorian (assumed)',r.get('burial_place_literal') or r.get('locality_literal'),scope,None,rid))
   people={}
   for key,role in [('deceased','deceased'),('father','father'),('mother','mother'),('spouse','spouse'),('prior_spouse','prior_spouse_reference'),('officiant','burial_officiant_reference')]:
    name=r.get(key)
    if not name:continue
    pid=prior_person if key=='deceased' and prior_person else uid(rid+':person:'+key);oid=uid(rid+':observation:'+key)
    c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-31','provisional'))
    c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,name,'Latn',r.get('age_literal') if key=='deceased' else None,'Named role in original death register. Presence at death not asserted.'))
    actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0];people[key]=actual
    if key!='officiant':c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
    if bid and key in ('deceased','officiant'):c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(bid,oid,role))
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':as-written'),actual,oid,name,'Latn',None,'as_written','observed',None))
    clean=name
    sn=surname_token(clean) if '[' not in clean else None
    if key=='deceased' and not sn:
     # Only parent with literal surname; never substitute husband surname for maiden name.
     parent=r.get('father') or (r.get('mother') if 'illeg' in r.get('name_phrase','').casefold() else None)
     if parent and '[' not in parent:sn=surname_token(parent)
    if key=='mother' and name=='Necypor Elisabethae':clean='Elisabethae Necypor';sn='Necypor'
    n=person_name(clean,sn) if '[' not in clean and not (key=='deceased' and r.get('unnamed')) else None
    if n:
     for val,script,kind in [(n[0],'Cyrl','canonical_ukrainian'),(n[1],'Latn','latin_alias')]:
      c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,val,script,'uk' if script=='Cyrl' else None,kind,'proposed','Proposed search normalization; original literal retained.'))
   if r.get('maiden_name_literal') and not r.get('unnamed'):
    maiden=r['deceased'].split()[0]+' '+r['maiden_name_literal'];oid=uid(rid+':observation:deceased')
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':maiden-name'),people['deceased'],oid,maiden,'Latn',None,'other_alias','observed','Explicit birth surname after nata in original death record.'))
   for key,pred in [('father','father_of'),('mother','mother_of'),('spouse','spouse_of'),('prior_spouse','former_spouse_of')]:
    if key in people and people[key]!=people['deceased']:
     c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':relationship:'+key),people[key],pred,people['deceased'],eid,rid,'observed','Explicit relationship in original death entry.'))
  extra=ingest_certificate(c,d,img,pg)
  if extra:c.execute('UPDATE page SET expected_rows=? WHERE id=?',(len(rows)+extra,pg))
  assert c.execute('SELECT count(*) FROM record WHERE page_id=?',(pg,)).fetchone()[0]==len(rows)+extra
 assert not c.execute('PRAGMA foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('PRAGMA foreign_keys=ON')
  ingest(c,BASE/'transcriptions/tsdial-618-2-3592-roman-deaths.json')
  if (BASE/'reviewed-name-updates.json').exists():
   from review_roman_parent_names import apply as apply_parent_name_review
   apply_parent_name_review(c)
