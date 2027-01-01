"""Two church-owned antimensia in the verified original 1888 exhibition catalogue.

Publication year, not an invented consecration date, date of a visit, or premises.
"""
import sqlite3, uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-szaraniewicz1888-artifacts:'+k))
REF='Szaraniewicz 1888 archaeological exhibition catalogue — Voloshcha antimensia'
TITLE='Katalog archeologiczno-bibliograficznej wystawy Instytutu Stauropigiańskiego we Lwowie, 2nd corrected edition (1888)'
URL='https://sbc.org.pl/Content/7114/PDF/7114.pdf'
SHA='68c9e00af3c5fa4cd18f0a7d439bb5cb7146e77a79a3feb1266f2cab7e32b91f'
TYPE='historical_artifact_listing'
ROLE='reported_consecrator'
ROWS=[
 (34,9,14,'1adfa2219c7724803fe842e890576478fc286c305c5a080dd365260569dc6eed',
 'Antemis poświęcony przez biskupa chełmskiego Maksymiliana Ryłłę z własnoręcznym podpisem. Własność cerkwi w Wołoszczy w gr. k. dekanacie mokrzańskim.',
 'Maksymiliana Ryłłę','Maksymilian Ryłło','Максиміліян Рилло',
 {'consecrator_title_as_written':'biskupa chełmskiego','autograph_as_reported':'z własnoręcznym podpisem','owner_as_written':'cerkwi w Wołoszczy w gr. k. dekanacie mokrzańskim'}),
 (40,10,15,'b15330e9f1f12d92a2f1af247da373b41c7a32c253b2e1909bfa9862301c5700',
 'Antemis poświęcony przez Leona Szeptyckiego. Własność cerkwi w Wołoszczy.',
 'Leona Szeptyckiego','Leon Szeptycki','Лев Шептицький',
 {'owner_as_written':'cerkwi w Wołoszczy'}),
]
def ingest(c):
 sid=uid('source')
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,REF,TITLE,URL,SHA,'original','Latn','Dr Izydor Szaraniewicz, Lwów 1888. Public-domain original scan, Silesian Digital Library. 122 PDF pages, 3,226,025 bytes, SHA-256 verified. Cover and both printed rows visually inspected; no scan hosted.'))
 for no,page,pdf,psha,raw,literal,lat,cyrl,specific in ROWS:
  key=str(no);pg,rid,eid,pid,oid=[uid(key+':'+k) for k in ('page','record','event','person','observation')]
  loc=f'Printed p. {page}, item {no}'
  note='Distinct antimension (liturgical cloth) listed in the 1888 exhibition catalogue as owned by Voloshcha church. Publication year only; no exact consecration date, physical display day, personal visit, material, present whereabouts or surviving building inferred.'
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,loc,URL+f'#page={pdf}',psha,'verified',1,f'Printed p. {page}, PDF page {pdf}, item {no}; original printed row visually verified.'))
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,loc,TYPE,raw,'Latn','clear',note))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,TYPE,'1888','1888','year','Gregorian','Wołoszcza','Voloshcha',None,rid))
  for k,v in {'catalogue_item_number':key,'artifact_as_written':'Antemis','consecrator_as_written':literal,'exhibition_opening_as_printed':'1888-10-10','exhibition_scheduled_closing_as_printed':'1889-01-12','consecration_date':'not specified',**specific}.items():
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,'clear',note))
  c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2027-01-01','provisional'))
  context='Person named as consecrator in this original catalogue entry; no independent matching local identity exists. Not evidence of a personal visit to Voloshcha.'
  c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,ROLE,literal,'Latn',None,context))
  actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
  for n,sc,lang,kind,ver in [(literal,'Latn',None,'as_written','observed'),(lat,'Latn',None,'latin_alias','proposed'),(cyrl,'Cyrl','uk','canonical_ukrainian','proposed')]:
   c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,n,sc,lang,kind,ver,context))
  c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,ROLE))
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=ON');ingest(c)
