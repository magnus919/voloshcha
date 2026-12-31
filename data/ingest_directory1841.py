"""Visually verified printed parish directory entry for 1841."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-directories-1841:'+k))
def ingest(c):
 url='https://books.google.com/books?id=-p1jAAAAcAAJ'
 def row(key,ref,title,script,titlehash,pagehash,loc,pgnum,raw,typ,locality,fields,note):
  sid,pg,rid,eid=[uid(key+':'+v) for v in ('source','page','record','event')]
  citation=url+'&pg='+pgnum+'#v=onepage&q&f=false'
  c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,url,titlehash,'original',script,'Austrian National Library copy digitized by Google Books. Source hash is the observed title page, not whole volume. Link only.'))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,loc,citation,pagehash,'verified',1,'Local row only; original title and printed page checked visually.'))
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,loc,typ,raw,script,'clear',note))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,typ,'1841','1841','year','Gregorian (assumed)',locality,'Voloshcha',None,rid))
  for k,v in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,'clear',None))
  return rid,eid
 common='Directory year 1841, not exact appointment date.'
 rp,ep=row('parish','Przemyśl Greek Catholic directory 1841 — Voloshcha entry','Schematismus universi venerabilis cleri dioeceseos Graeco Catholicae Premisliensis pro anno Domini MDCCCXLI conscriptus (Premisliae: Impressum in Typographia Episcopali Rit. Graec. Cat., 1841)','Latn','449d13d3d372ca35754705a6e770c5ecc5fa70801306dd7e260f9694a006b684','e6386b4f3ebe18f9803beea31d647bb1e75a84a45279013205499f602cd898c6','Printed p. 88, XXII Decanatus Mokrzanensis, entry 2','PA88','2. WOŁOSZCZA Parochia. Eccl. ad S. Joannem Bapt: | Patronus Titl. D. Vilhelmus L. B. de Brückmann: | Parochus Michael Janowski n. 1772. o. 1802. | In Matre cum Żady Num. Anim. Gr. C. 1018: | In Filiali Majnicz 212: | Summa 1250:', 'parish_directory','WOŁOSZCZA',{'directory_year':'1841','publication_year':'1841','church_dedication_as_written':'Eccl. ad S. Joannem Bapt','combined_mother_parish_Zady_population':'1018','Majnycz_greek_catholic_population':'212','total_parish_greek_catholic_population_as_printed':'1250','priest_birth_year':'1772','priest_ordination_year':'1802'},'Mother church and Zady count combined, Majnicz separate; not standalone population or civil census. Printed total 1250 conflicts with sum of printed components (1230). Preserve both; cause not established. No exact appointment date, house, kinship or property transfer inferred.')
 c.execute("UPDATE record SET confidence='qualified' WHERE id=?",(rp,))
 c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rp,'total_parish_greek_catholic_population_calculated',None,'1230','qualified','Derived arithmetic: 1018 + 212 = 1230; printed total 1250. Not a separately observed number.'))
 def person(key,r,e,pid,role,literal,script,lat,cyrl,context):
  if pid is None:
   pid=uid(key+':person');c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'1841','provisional'))
  else:assert c.execute('select 1 from person where id=?',(pid,)).fetchone()
  oid=uid(key+':obs')
  c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,r,pid,role,literal,script,None,context));actual=c.execute('select person_id from observation where id=?',(oid,)).fetchone()[0]
  for n,sc,lang,kind,ver in [(literal,script,None,'as_written','observed'),(lat,'Latn',None,'latin_alias','proposed'),(cyrl,'Cyrl','uk','canonical_ukrainian','proposed')]:
   c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(key+':'+kind),actual,oid,n,sc,lang,kind,ver,context))
  c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(e,oid,role))
 person('janowski',rp,ep,'44b59f11-2912-5698-a60f-12c32c3b14d0','parish_priest','Michael Janowski','Latn','Michael Janowski','Михайло Яновський','Same full name, birth 1772, ordination 1802, and local parish priest role as preceding and following directories; 1843 Iwanowski remains separately identified.')
 person('wilhelm',rp,ep,'63b80329-43cb-5f6d-af39-971977736530','parish_patron','Vilhelmus L. B. de Brückmann','Latn','Wilhelm von Brückmann','Вільгельм фон Брюкман','Exact prior and later parish-patron role, name and title; no inferred kinship or estate transfer.')
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=ON');ingest(c)
