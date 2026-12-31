"""Visually verified, separately printed parish and school directories for 1862."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-directories-1862:'+k))
def ingest(c):
 url='https://books.google.com/books?id=2J5jAAAAcAAJ'
 def row(key,ref,title,script,titlehash,pagehash,loc,pgnum,raw,typ,locality,fields,note):
  sid,pg,rid,eid=[uid(key+':'+v) for v in ('source','page','record','event')]
  citation=url+'&vq=%D0%92%D0%BE%D0%BB%D0%BE%D1%89%D0%B0&pg='+pgnum+'#v=snippet&q=%D0%92%D0%BE%D0%BB%D0%BE%D1%89%D0%B0&f=false'
  c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,url,titlehash,'original',script,'Austrian National Library copy digitized by Google Books. Source hash is the observed title page, not whole volume. Separate printed titles and pagination; link only.'))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,loc,citation,pagehash,'verified',1,'Local row only; original title and printed page checked visually.'))
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,loc,typ,raw,script,'clear',note))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,typ,'1862','1862','year','Gregorian (assumed)',locality,'Voloshcha',None,rid))
  for k,v in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,'clear',None))
  return rid,eid
 common='Directory year 1862, not exact appointment or payment date. No house, kinship or actual payment inferred.'
 rp,ep=row('parish','Przemyśl Greek Catholic directory 1862 — Voloshcha entry','Schematismus universi cleri orientalis ritus catholicorum Dioeceseos Premisliensis pro anno Domini 1862 (Premisliae: Typis Rutheni Capituli Premisliensis, 1862)','Latn','7b5c8bebd3835553f90d95b30d23853ba25b732ce26ea7e36f1a63806b44cfb6','5f58ddf566d67dd8c82a2082143ebf41dd992cbc1d5fbf63a2fa428676ceecef','Printed p. 85, Mokrzany deanery, entry 24','PA85','24. Woloszcza [Волоща]. Parochia E. ad S. Joannem Bapt. | Patr. T. D. Xaverius L. B. Brückmann. | Parochus Joannes Drzymalik, n. 1823, o. 1846, uxor. | In Matre c. Zady num an. gr. cath. 1085 | — Locol. Majnycz. 222 | Off. Post. Drohobycz | Summa 1307','parish_directory','Woloszcza (Волоща)',{'directory_year':'1862','publication_year':'1862','church_dedication_as_written':'E. ad S. Joannem Bapt.','combined_mother_parish_Zady_population':'1085','Majnycz_greek_catholic_population':'222','total_parish_greek_catholic_population':'1307','priest_birth_year':'1823','priest_ordination_year':'1846','priest_marital_status_as_written':'uxor.','postal_office_as_written':'Drohobycz'},common+' Mother church and Zady count combined, Majnycz separate; not standalone village headcount or civil census.')
 rs,es=row('school','Przemyśl Ruthenian school directory 1862 — Voloshcha entry','Начертанье народныхъ училищъ и учительскихъ лицъ пôдъ правленьемъ рускои Перемышльскои консисторіи на годъ 1862 (Перемышль, 1862)','Cyrl','dd256038b28e14d50c8ea9c7208d1615055c0544917a7a5f8d8f82976fb896ea','968dcb15f3b86d95edb4d1c333e6c27d6cca18435825c8ce2860063f45f537f5','Printed p. 24, section 23 Mokrzany district, unregularized parish schools, row 2','RA1-PA24','142 | 24 | Волоща. Панько Пилиньскій пом. | 66 | 78','school_directory','Волоща',{'directory_year':'1862','publication_year':'1862','school_type_as_written':'Школы приходскіи неуправильнени','school_eligible_reported':'142','school_attending_reported':'24','school_staff_role_as_written':'пом.','annual_pay_unit_as_written':'Рôчная платежъ въ австр. валютѣ. зол. | кр.','annual_pay_austrian_florins':'66','annual_pay_kreuzer':'78'},common+' School-eligible/obligated and attending are distinct reported counts. Assistant role; annual pay is in Austrian currency. Surname reading Пилиньскій is qualified; no family connection inferred.')
 c.execute("UPDATE record SET confidence='qualified' WHERE id=?",(rs,))
 def person(key,r,e,pid,role,literal,script,lat,cyrl,context):
  if pid is None:
   pid=uid(key+':person');c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'1862','provisional'))
  else:assert c.execute('select 1 from person where id=?',(pid,)).fetchone()
  oid=uid(key+':obs')
  c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,r,pid,role,literal,script,None,context));actual=c.execute('select person_id from observation where id=?',(oid,)).fetchone()[0]
  for n,sc,lang,kind,ver in [(literal,script,None,'as_written','observed'),(lat,'Latn',None,'latin_alias','proposed'),(cyrl,'Cyrl','uk','canonical_ukrainian','proposed')]:
   c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(key+':'+kind),actual,oid,n,sc,lang,kind,ver,context))
  c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(e,oid,role))
 person('drzymalik',rp,ep,'a3d6c440-e7cf-5e91-bd0a-35d5e20d246d','parish_priest','Joannes Drzymalik','Latn','Joannes Drzymalik','Іван Дрималик','Exact local priest role, birth 1823 and ordination 1846 match independently verified 1856 and 1868 directories; married, as in 1888 baptism.')
 person('xaver',rp,ep,'9f6d8da4-8e10-5eb3-bf78-3a8e0af0d38f','parish_patron','Xaverius L. B. Brückmann','Latn','Xaver von Brückmann','Ксаверій фон Брюкман','Exact name, title and parish patron role match 1830, 1833, 1835 and 1856 directories; separate from provisional Franz Xaver 1868 until identity verified.')
 person('panko',rs,es,None,'school_adjunct','Панько Пилиньскій','Cyrl','Panko Pylynskyi','Панько Пилинський','School assistant, surname reading qualified; no matching prior full name and role identified. No house or family relationship inferred.')
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=ON');ingest(c)
