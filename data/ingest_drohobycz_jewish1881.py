"""Independently cited death of the child explicitly cross-referenced from Sambor 1879 entry 317."""
import sqlite3,uuid
from pathlib import Path
from ingest_sambor_jewish1879 import uid as birth_uid
BASE=Path(__file__).parent
REF='AGAD PL 1/300/178 — Drohobycz Jewish deaths, 1881'
URL='http://agadd2.home.net.pl/metrykalia/300_new/album/178/'
SHA='857e1489441d08196f25bc8e97015bbaed3f7d32a92399afc0e6733f6282c527'
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-agad-300-178:'+k))
def ingest(c):
 sid,pg,rid=uid('source'),uid('page:0057'),uid('record:303')
 br=birth_uid('record:317')
 assert c.execute("SELECT id FROM record WHERE id=?",(br,)).fetchone()
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,REF,'Jewish death register of Drohobycz registration district, 1881; individually reviewed Voloshcha-associated entry',URL+'index.html',None,'original','Latn','AGAD inventory: https://www.agad.gov.pl/inwentarze/Mojz300x.xml. Original register.'))
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,'Blatt 57, scan 0057',URL+'PL_1_300_178_0057.jpg',SHA,'verified',1,'Original full spread and native resolution row inspected.'))
 note='The birth register 1879 entry 317 explicitly cites this death record; matching given name, named mother, Chajm Badian, place of residence and age establish the same child. The death entry records the surname Blumenkranz; the birth entry records Eisig Hersch without surname. Named adult retained as separately reported reference, not inferred biological paternity. No physical house equivalence inferred.'
 fields={
  'deceased':('Eisig Blumenkranz',None,'clear'),
  'sex':('männlich','male','clear'),
  'age':('2 Jahre','2 years','clear'),
  'death_date':('27 November 1881','1881-11-27','clear'),
  'death_locality':('Drohobycz','Drohobycz','clear'),
  'death_house_column':('N° 274 [qualified reading]',None,'qualified'),
  'burial_date':('29 November 1881','1881-11-29','clear'),
  'burial_locality':('Drohobycz','Drohobycz','clear'),
  'certificate_date':('28 November 1881','1881-11-28','clear'),
  'birth_status':('uneheliches Kind','nonmarital child as recorded','clear'),
  'mother':('Hudie Blumenkranz',None,'clear'),
  'named_adult_reference':('Chajm Badian — Schänker [qualified occupation; named alongside mother in death entry]',None,'qualified'),
  'residence_locality':('Woloszcza','Voloshcha','clear'),
  'residence_house_column':('N° 19 [qualified reading]',None,'qualified'),
  'cause':('Hirnentzündung [qualified historical wording]',None,'qualified'),
  'cross_reference_birth_record':(br,br,'clear'),
 }
 c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,'Consecutive entry 303, Blatt 57','death',' | '.join(k+': '+v[0] for k,v in fields.items()),'Latn','qualified',note))
 for k,(raw,norm,q) in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,raw,norm,q,None))
 c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(br,'death_annotation_verified_record',rid,rid,'clear',note))
 for typ,date in [('death','1881-11-27'),('burial','1881-11-29')]:
  eid=uid('record:303:'+typ);c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,typ,fields[typ+'_date'][0],date,'day','Gregorian (assumed)','Drohobycz','Drohobycz',None,rid))
  for birth_role,role,name in [('child','deceased','Eisig Blumenkranz'),('mother','mother','Hudie Blumenkranz'),('mother_religious_spouse_reference','named_adult_reference','Chajm Badian')]:
   if typ=='burial' and role!='deceased':continue
   person=c.execute('SELECT person_id FROM observation WHERE source_record_id=? AND role=?',(br,birth_role)).fetchone()[0]
   oid=uid('record:303:obs:'+role)
   c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,person,role,name,'Latn',None,note))
   c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
   c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':name'),person,oid,name,'Latn',None,'as_written','observed',note))
   if role=='mother':
    child=c.execute('SELECT person_id FROM observation WHERE source_record_id=? AND role=?',(br,'child')).fetchone()[0]
    c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid('record:303:mother-of'),person,'mother_of',child,eid,rid,'observed','Named mother of the deceased in the original death entry.'))
 assert not c.execute('PRAGMA foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('PRAGMA foreign_keys=ON');ingest(c)
