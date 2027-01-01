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
 # Entries 235 and 236, one original spread. Entry 236 concerns an explicitly local resident, not a village birth.
 pg2=uid('page:0068')
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg2,sid,'Printed pp. 123–124, scan 0068',URL+'PL_1_300_1082_0068.jpg','f0752c501715803f3acbca22fb61597ff3f5e2efd9e09d2d4ad0a3771abc4872','verified',1,'Original full spread and native row crop inspected; two Voloshcha-associated entries.'))
 def add_record(n,typ,fields,notes):
  rid=uid(f'record:{n}')
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg2,f'Consecutive entry {n}, pp. 123–124',typ,' | '.join(k+': '+v[0] for k,v in fields.items()),'Latn','qualified',notes))
  for k,(v,norm,quality) in fields.items(): c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,norm,quality,None))
  return rid
 def fld(raw,norm=None,quality='clear'): return raw,norm,quality
 def observe(n,rid,key,pkey,role,name,cyrl,event,context):
  pid=uid(f'record:{n}:person:{pkey}'); oid=uid(f'record:{n}:observation:{key}')
  c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2027-01-01','provisional'))
  c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,name,'Latn',None,context))
  actual=c.execute('select person_id from observation where id=?',(oid,)).fetchone()[0]
  for nm,sc,kind,status in [(name,'Latn','as_written','observed'),(name,'Latn','latin_alias','proposed')]+([(cyrl,'Cyrl','canonical_ukrainian','proposed')] if cyrl else []):
   c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,nm,sc,'uk' if sc=='Cyrl' else None,kind,status,context))
  for eid in event:c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
  return actual
 r235=add_record(235,'birth',{
  'child':fld('Berisch'),'sex':fld('männlich','male'),'birth_status':fld('unehelich','nonmarital birth as recorded'),
  'birth_date':fld('25 October 1877','1877-10-25'),'birth_locality':fld('Woloszcza','Voloshcha'),'birth_house_column':fld('1/2',None,'qualified'),
  'naming_date':fld('31 October 1877','1877-10-31'),'naming_locality':fld('Woloszcza','Voloshcha'),'naming_house_column':fld('1/2',None,'qualified'),
  'father_column':fld('[blank]'),'mother':fld('Reche Badian'),'mother_residence':fld('Woloszcza','Voloshcha'),
  'mother_religious_spouse':fld('verheirathet nach jüdischem Ritus mit Hersch Gerstman[n] Pächter in Woloszcza',None,'qualified'),
  'maternal_grandfather':fld('Chaim Badian'),'maternal_grandmother':fld('Hudie Badian'),'maternal_grandparents_occupation':fld('Gutspächter','estate lessees'),'maternal_grandparents_residence':fld('Woloszcza','Voloshcha'),
  'sandek_or_witness':fld('Haim Badian Gutspächter in Woloszcza'), 'circumciser':fld('Isr Weinfeld Gutspächter in Woloszcza'),
  'attendant_column':fld('Haska Kaczyba[i]lo [qualified reading]; Grundwirthin in Woloszcza; Namensfertiger und Zeuge',None,'qualified'),
  'additional_witnesses':fld('Isr Weinfeld; H. Gerstermann [qualified reading]; als Zeugen',None,'qualified')},
  'Explicit mother and maternal grandparents; religious-rite husband is not recorded as father. Child column only Berisch; Badian is maternal surname, not a literal child surname. House fields both read 1/2; not normalized to a house. Attendant column records a landholder/farm woman, not proof of a medical role. The possible earlier/later Chaim Badian and Weinfeld identities remain unresolved.')
 b235,n235=uid('record:235:birth'),uid('record:235:naming')
 for eid,kind,raw,date in [(b235,'birth','25 October 1877','1877-10-25'),(n235,'jewish_circumcision','31 October 1877','1877-10-31')]:
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,kind,raw,date,'day','Gregorian (assumed)','Woloszcza','Voloshcha',None,r235))
 people235={}
 for key,pkey,role,name,cyrl,events,context in [
  ('child','child','child','Berisch','Беріш',[b235,n235],'Given name only in the original child column; mother is Reche Badian.'),
  ('mother','mother','mother','Reche Badian','Рехе Бадіан',[b235],'Mother, resident of Woloszcza.'),
  ('husband','husband','mother_religious_spouse_reference','Hersch Gerstman[n]','',[b235],'Mother said to be married according to Jewish rite to a local lessee; father column blank.'),
  ('grandfather','grandfather','maternal_grandfather_reference','Chaim Badian','Хаїм Бадіан',[b235],'Maternal grandfather, local estate lessee.'),
  ('grandmother','grandmother','maternal_grandmother_reference','Hudie Badian','Гудіє Бадіан',[b235],'Maternal grandmother, local estate lessee; birth surname unknown.'),
  ('sandek','grandfather','sandek_or_witness','Haim Badian','Хаїм Бадіан',[n235],'Same row, same name, occupation and locality as maternal grandfather; sandek/witness column.'),
  ('circumciser','weinfeld','circumciser','Isr Weinfeld','Ізр Вайнфельд',[n235],'Circumciser column identifies local estate lessee.'),
  ('attendant','attendant','naming_attendant_reference','Haska Kaczyba[i]lo [qualified reading]','',[n235],'Attendant column, occupation Grundwirthin, local; handwriting uncertain and no medical role assumed.'),
  ('weinfeld_witness','weinfeld','witness','Isr Weinfeld','Ізр Вайнфельд',[n235],'Same abbreviated name in witness column.'),
  ('h_witness','husband','witness','H. Gerstermann [qualified reading]','',[n235],'Same row, likely signature of named religious spouse; qualified surname reading.')]:
  people235[key]=observe(235,r235,key,pkey,role,name,cyrl,events,context)
 for a,p,b,context in [('mother','mother_of','child','Explicit mother.'),('grandfather','father_of','mother','Explicit maternal parentage.'),('grandmother','mother_of','mother','Explicit maternal parentage.'),('husband','spouse_of','mother','Religious-rite marriage reported; no date, civil marriage or paternity asserted.')]:
  c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(f'record:235:rel:{a}:{b}'),people235[a],p,people235[b],b235,r235,'observed',context))
 r236=add_record(236,'historical_residence_reference',{
  'external_birth_context':fld('Pinches, 22 October 1877, Glinne Nr. 15','External birth, not Voloshcha'),
  'external_naming_context':fld('30 October 1877, Glinne Nr. 15','External ritual, not Voloshcha'),
  'external_mother':fld('Feige Wechselberg in Glinne'), 'father_column':fld('[blank]'),
  'local_person':fld('Moses Kirschner'), 'occupation':fld('Krugpächter','tavern lessee','qualified'), 'locality':fld('Woloszcza','Voloshcha'),
  'relationship_context':fld('verheirathet nach jüdischem Ritus mit Moses Kirschner Krugpächter in Woloszcza',None,'qualified')},
  'External birth entry contains an explicit local resident reference. Indexed only for Moses Kirschner in Woloszcza; external child, maternal family, Glinne house and naming are not village events or persons. Father column blank; religious-rite husband is not recorded as father.')
 e236=uid('record:236:local-reference')
 c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(e236,'historical_residence_reference','October 1877','1877-10','month','Gregorian (assumed)','Woloszcza','Voloshcha',None,r236))
 observe(236,r236,'local','local','named_resident','Moses Kirschner','Мозес Кіршнер',[e236],'Local tavern lessee mentioned in an external birth entry; not a local birth, paternity or dated move.')
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=on');ingest(c)
