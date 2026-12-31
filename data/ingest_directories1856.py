"""Visually verified, separately printed parish and school directories for 1856."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-directories-1856:'+k))
def ingest(c):
 url='https://books.google.com/books?id=i55jAAAAcAAJ'
 def row(key,ref,title,script,titlehash,pagehash,loc,pgnum,raw,typ,locality,fields,note):
  sid,pg,rid,eid=[uid(key+':'+v) for v in ('source','page','record','event')]
  citation=url+'&vq=Woloszcza&pg='+pgnum+'#v=onepage&q=%D0%92%D0%BE%D0%BB%D0%BE%D1%89%D0%B0&f=false'
  c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,url,titlehash,'original',script,'Austrian National Library copy digitized by Google Books. Source hash is the observed title page, not whole volume. Separate printed titles and pagination; link only.'))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,loc,citation,pagehash,'verified',1,'Local row only; original title and printed page checked visually.'))
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,loc,typ,raw,script,'clear',note))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,typ,'1856','1856','year','Gregorian (assumed)',locality,'Voloshcha',None,rid))
  for k,v in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,'clear',None))
  return rid,eid
 common='Directory year 1856, not exact appointment or payment date. No house, kinship or actual payment inferred.'
 rp,ep=row('parish','Przemyśl Greek Catholic directory 1856 — Voloshcha entry','Schematismus universi cleri orientalis ritus Catholicorum Dioeceseos Premisliensis pro anno Domini 1856 (Premisliae, 1856)','Latn','ca3b9eeb9144e69621cd7678b400c480ab611ab32c9e7b608ef3d1d45f0fb2f4','2fd751b18b1c7ceaa756eab9ab647c7eff2141a8cd7d5b80c37ea87eb8c42b8a','Printed p. 93, Mokrzany deanery, entry 34 (as printed)','PA93','34. Woloszcza (Волоща). Parochia Eccl. ad S. Joan. B. | Patronus Titl. DD. Xaverius L. B. Brückmann et Maria L. B. Brückmann. | Parochus Joannes Drzymalik n. 1823. o. 1846. | In Matre c. Zady Numer. Anim Gr. Cath. — 1116. | In Local. Majnycz — — — 225. | Summa 1341.','parish_directory','Woloszcza (Волоща)',{'directory_year':'1856','publication_year':'1856','church_dedication_as_written':'Eccl. ad S. Joan. B.','combined_mother_parish_Zady_population':'1116','Majnycz_greek_catholic_population':'225','total_parish_greek_catholic_population':'1341','priest_birth_year':'1823','priest_ordination_year':'1846'},common+' Mother church and Zady count combined, Majnycz separate; not standalone village headcount. Two named patrons with no relationship specified.')
 rs,es=row('school','Przemyśl Ruthenian school directory 1856 — Voloshcha entry','Шематы́змъ народныхъ училищъ и учительскихъ лицъ подъ управительствомъ рускои Перемыскои Консисторіи на рôкъ 1856 (Przemyśl, 1856)','Cyrl','5294dc4caebd55a8841e59caf1ced8bc8027c02db276beac2540b46553c529bd','a9be6d70c7df6d61d0e6cd5e9e7790d0a00bd78ed139cb9edb0164eb04099e24','Printed p. 23, section 23 Mokrzany district, parish schools, row 2','RA1-PA23','12 | Волоща. Онофрій Чайка, дякъ | 32 | [blank]','school_directory','Волоща',{'directory_year':'1856','publication_year':'1856','school_type_as_written':'Школы приходскіи','school_pupils_reported':'12','school_staff_role_as_written':'дякъ','annual_pay_unit_as_written':'Рôчная плата въ сереб. рен. | кр.','annual_pay_silver_florins':'32','annual_pay_kreuzer_as_written':'[blank]'},common+' Dyak denotes church cantor/clerk serving at school; no claim of ordained deacon. Silver florin amount listed; kreuzer blank.')
 def person(key,r,e,pid,role,literal,script,lat,cyrl,context):
  if pid is None:
   pid=uid(key+':person');c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'1856','provisional'))
  else:assert c.execute('select 1 from person where id=?',(pid,)).fetchone()
  oid=uid(key+':obs')
  c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,r,pid,role,literal,script,None,context));actual=c.execute('select person_id from observation where id=?',(oid,)).fetchone()[0]
  for n,sc,lang,kind,ver in [(literal,script,None,'as_written','observed'),(lat,'Latn',None,'latin_alias','proposed'),(cyrl,'Cyrl','uk','canonical_ukrainian','proposed')]:
   c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(key+':'+kind),actual,oid,n,sc,lang,kind,ver,context))
  c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(e,oid,role))
 person('drzymalik',rp,ep,'a3d6c440-e7cf-5e91-bd0a-35d5e20d246d','parish_priest','Joannes Drzymalik','Latn','Joannes Drzymalik','Іван Дрималик','Exact same named local priest as 1868 original, matching birth/ordination years; 1888 baptism explicitly names same parish priest. 1856 birth year is clearly n.1823.')
 person('xaver',rp,ep,'9f6d8da4-8e10-5eb3-bf78-3a8e0af0d38f','parish_patron','Xaverius L. B. Brückmann','Latn','Xaver von Brückmann','Ксаверій фон Брюкман','Exact name, title and parish-patron role match 1830, 1833, 1835 directories; 1868 Franz Xaver likely related or identical but separate provisional until additional corroboration.')
 person('maria',rp,ep,None,'parish_patron','Maria L. B. Brückmann','Latn','Maria Brückmann','Марія Брюкман','Named co-patron; relationship with Xaver not stated; distinct from minor Marya listed 1878 unless later evidence establishes identity.')
 person('chaika',rs,es,'a06e1954-7018-555b-a1c0-12bcfd465684','school_cantor','Онофрій Чайка','Cyrl','Onuphrius Czajka','Онуфрій Чайка','Same full name, local parish school and related teaching role as 1833–37 school directory entries. Explicit dyak title now strengthens possible link to concurrently documented cantor of house 96 (father of Vasyl); those profiles remain separately identified pending more explicit corroboration.')
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=ON');ingest(c)
