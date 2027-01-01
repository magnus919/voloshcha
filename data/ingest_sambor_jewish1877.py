"""Jewish birth register, Sambor registration district, 1877. Only verified Voloshcha entries."""
import sqlite3, uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
REF='AGAD PL 1/300/1082 — Sambor Jewish births, 1877'
URL='http://agadd2.home.net.pl/metrykalia/300_new/album/1082/'
def uid(k): return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-agad-300-1082:'+k))
def ingest(c):
 sid=uid('source')
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,REF,'Jewish birth register of Sambor registration district, 1877; selected Voloshcha entries',URL+'index.html',None,'original','Latn','AGAD inventory: https://www.agad.gov.pl/inwentarze/Mojz300x.xml. Bilingual German/Polish register; original handwritten entries individually inspected. Only local records indexed.'))
 # Record 38: a single document records a birth and subsequent naming.
 pg=uid('page:0009'); rid=uid('record:38')
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,'Printed pp. 17–18, scan 0009',URL+'PL_1_300_1082_0009.jpg','27b9731c1d0be18c85f14c50c3c053dab513b708c34207fa1d7656f04c0bf667','verified',1,'One explicitly local record among four visible entries. Original image inspected at page and row-crop scale.'))
 note='Birth and naming recorded in Woloszcza; no house number or father recorded. Mother described as single housekeeper with Israel Weinfeld, not a statement of his paternity. Her named parents are reported as estate holders residing in Woloszcza. No marriage of maternal grandparents inferred. Names from signatures/attendant column are qualified where handwriting is uncertain.'
 fields={
 'birth_date':('8 März 1877','1877-03-08'), 'birth_locality':('Woloszcza','Voloshcha'),
 'naming_date':('10 März 1877','1877-03-10'), 'naming_locality':('Woloszcza','Voloshcha'),
 'child':('Ruchel Diamantstein',None),'sex':('weiblich','female'),'birth_status':('unehelich','nonmarital birth as recorded'),
 'father_column':('[blank]',None),'birth_house_column':('[blank]',None),'naming_house_column':('[blank]',None),
 'mother':('Feige Diamantstein',None),'mother_status':('ledig','single'),
 'mother_occupation_and_association':('Wirthschafterin bei Israel Weinfeld','housekeeper with Israel Weinfeld'),
 'maternal_grandparents_phrase':('Tochter des Josef und Lea Diamantstein Gutsbesitzern in Woloszcza wohnhaft',None),
 'maternal_grandfather':('Josef Diamantstein',None),'maternal_grandmother':('Lea Diamantstein',None),
 'maternal_grandparents_residence':('Woloszcza','Voloshcha'),
 'naming_witness':('Isaak Weinfeld; Namensfertiger und Zeuge',None),
 'signature_witness':('Josef Helfer',None),'attendant_column':('Kocieb[o]lska Renik [qualified reading]; Namensfertiger und Zeuge',None),
 'other_witness':('Jacob Woloski; Zeuge',None),
 'registration_context':('Geburts-Matrikel','Jewish birth register; naming, not baptism')
 }
 c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,'Consecutive entry 38, pp. 17–18','birth',' | '.join(k+': '+v[0] for k,v in fields.items()),'Latn','qualified',note))
 for k,(v,n) in fields.items(): c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,n,'qualified' if k in ('attendant_column','maternal_grandparents_phrase') else 'clear',None))
 birth,naming=uid('record:38:birth'),uid('record:38:naming')
 for eid,kind,raw,date in [(birth,'birth','8 März 1877','1877-03-08'),(naming,'jewish_naming','10 März 1877','1877-03-10')]:
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,kind,raw,date,'day','Gregorian (assumed)','Woloszcza','Voloshcha',None,rid))
 rows=[
 ('child','child','Ruchel Diamantstein','Рухель Діамантштайн',None,[birth,naming],'Name and sex explicitly recorded.'),
 ('mother','mother','Feige Diamantstein','Фейге Діамантштайн',None,[birth],'Explicit maternal parentage; no attendance at naming asserted.'),
 ('grandfather','maternal_grandfather_reference','Josef Diamantstein','Йосиф Діамантштайн','d7da88ff-9c4f-5d07-b509-e3fb2ce97624',[birth],'Named local estate holder; matches exact name, location and estate role in overlapping 1877 and 1880 original local records.'),
 ('grandmother','maternal_grandmother_reference','Lea Diamantstein','Лея Діамантштайн',None,[birth],'Named maternal grandmother and local estate holder; birth surname not established.'),
 ('employer','mother_employer_reference','Israel Weinfeld','Ізраель Вайнфельд',None,[birth],'Mother described as housekeeper with him; not father. Two possible existing local administrative identities remain unresolved.'),
 ('isaak','naming_witness','Isaak Weinfeld','Ісаак Вайнфельд',None,[naming],'Namensfertiger und Zeuge; no family link inferred.'),
 ('helfer','witness','Josef Helfer','Йосиф Гельфер',None,[naming],'Signature in witness/attendant columns, no kinship inferred.'),
 ('attendant','naming_attendant_reference','Kocieb[o]lska Renik [qualified reading]','',None,[naming],'Name reading uncertain; entry in attendant column says Namensfertiger und Zeuge; no medical role assumed.'),
 ('woloski','witness','Jacob Woloski','Якуб Волоський',None,[naming],'Signature with Zeuge; surname not evidence of residence.'),
 ]
 people={}
 for key,role,literal,cyrl,pid,events,context in rows:
  if pid: assert c.execute('select 1 from person where id=? and redirected_to is null',(pid,)).fetchone()
  else:
   pid=uid('record:38:person:'+key)
   c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2027-01-01','provisional'))
  oid=uid('record:38:observation:'+key)
  c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,literal,'Latn',None,context))
  actual=c.execute('select person_id from observation where id=?',(oid,)).fetchone()[0];people[key]=actual
  forms=[(literal,'Latn','as_written','observed')]
  if cyrl: forms.extend([(literal,'Latn','latin_alias','proposed'),(cyrl,'Cyrl','canonical_ukrainian','proposed')])
  for n,sc,kind,v in forms:c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,n,sc,'uk' if sc=='Cyrl' else None,kind,v,context))
  for eid in events:c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
 for a,p,b in [('mother','mother_of','child'),('grandfather','father_of','mother'),('grandmother','mother_of','mother')]:
  c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid('record:38:rel:'+a+':'+b),people[a],p,people[b],birth,rid,'observed','Explicit parentage in original entry.'))
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=on');ingest(c)
