"""Original 1859 parish and school entries visually verified in Polona."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-directories-1859:'+k))
def ingest(c):
 url='https://polona.pl/item-view/0a0ef97a-6dac-43ce-a1f4-c900cf3c1057'
 def row(key,ref,title,script,titlepage,loc,pgnum,raw,typ,locality,fields,note):
  sid,pg,rid,eid=[uid(key+':'+v) for v in ('source','page','record','event')]
  c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,url+'?page='+titlepage,None,'original',script,'Biblioteka Narodowa, P.7450 A, Polona ALMA 991008791969705066. Public domain. Original title and row visually verified in viewer; no local scan hash, link only. Separately printed titles in one bound volume.'))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,loc,url+'?page='+pgnum,None,'verified',1,'Voloshcha row only; original printed image visually checked, not OCR-derived; no saved scan hash.'))
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,loc,typ,raw,script,'clear',note))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,typ,'1859','1859','year','Gregorian (assumed)',locality,'Voloshcha',None,rid))
  for k,v in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,'clear',None))
  return rid,eid
 common='Directory year 1859, not exact appointment or payment date. No house, kinship or actual payment inferred.'
 rp,ep=row('parish','Przemyśl Greek Catholic directory 1859 — Voloshcha entry','Schematismus Universi Cleri Orientalis Ritus Catholicorum Dioeceseos Premisliensis pro Anno Domini 1859 (Premisliae, 1859)','Latn','6','Printed p. 91, entry 24; scan 97','96','24. Wołoszcza (Волоща). Parochus E. ad S. Joann. Bapt. | Patr. T. D. Xaverius L. B. Brückmann et Maria L. B. Brückmann. | Parochus Joannes Drzymalik n. 1823, o. 1844, uxor. | In Matre c. Zady Num. Anim. Gr. Cath. 1013. | — Local. Maynycz 212. | Off. Post. Drohobycz. Summa 1225.','parish_directory','Wołoszcza (Волоща)',{'directory_year':'1859','publication_year':'1859','church_dedication_as_written':'E. ad S. Joann. Bapt.','combined_mother_parish_Zady_population':'1013','Majnycz_greek_catholic_population':'212','total_parish_greek_catholic_population':'1225','priest_birth_year':'1823','priest_ordination_year':'1844','priest_marital_status_as_written':'uxor.','postal_office_as_written':'Drohobycz'},common+' Mother church and Zady count combined; Maynycz separate, not standalone village headcount. Printed ordination 1844 conflicts with 1846 in 1856, 1862 and 1868 directories; retain each source statement, not a separate ordination event. Co-patrons, no relationship stated.')
 c.execute("UPDATE record_field SET verification='qualified',notes='Clear printed 1844; conflicts with 1846 in 1856, 1862 and 1868 directories.' WHERE record_id=? AND field_key='priest_ordination_year'",(rp,))
 rs,es=row('school','Przemyśl Ruthenian school directory 1859 — Voloshcha entry','Начертаніе народныхъ училищъ и учительскихъ лицъ пôдъ управительствомъ рускои Перемыскои консисторіи на годъ 1859 (Въ Перемышли: Типомъ руского собора крылошанъ, 1859)','Cyrl','182','Printed p. 22, section 32 Mokrzany district, parish schools, row 3; scan 204','203','168 | 42 | Волоща. Іосафатъ Витрикушъ, пом. | 66 | 78','school_directory','Волоща',{'directory_year':'1859','publication_year':'1859','school_type_as_written':'Школы приходскіи','school_eligible_reported':'168','school_attending_reported':'42','school_staff_role_as_written':'пом.','annual_pay_unit_as_written':'Рôчная платежъ въ австр. валютѣ | зол. | кр.','annual_pay_austrian_florins':'66','annual_pay_kreuzer':'78'},common+' Eligible and attending are separate reported counts. Assistant role; Austrian currency.')
 def person(key,r,e,pid,role,literal,script,lat,cyrl,context):
  assert c.execute('select 1 from person where id=?',(pid,)).fetchone()
  oid=uid(key+':obs')
  c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,r,pid,role,literal,script,None,context));actual=c.execute('select person_id from observation where id=?',(oid,)).fetchone()[0]
  for n,sc,lang,kind,ver in [(literal,script,None,'as_written','observed'),(lat,'Latn',None,'latin_alias','proposed'),(cyrl,'Cyrl','uk','canonical_ukrainian','proposed')]:
   c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(key+':'+kind),actual,oid,n,sc,lang,kind,ver,context))
  c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(e,oid,role))
 person('drzymalik',rp,ep,'a3d6c440-e7cf-5e91-bd0a-35d5e20d246d','parish_priest','Joannes Drzymalik','Latn','Joannes Drzymalik','Іван Дрималик','Exact local priest name and birth 1823; conflicting printed ordination year 1844 versus 1846 elsewhere. Same identity, preserve both assertions.')
 person('xaver',rp,ep,'9f6d8da4-8e10-5eb3-bf78-3a8e0af0d38f','parish_patron','Xaverius L. B. Brückmann','Latn','Xaver von Brückmann','Ксаверій фон Брюкман','Exact name, title and locality; same co-patron with Maria in 1856. No kinship inferred.')
 person('maria',rp,ep,'6ee38dde-3bd8-5fcf-8daa-43cc367a4b50','parish_patron','Maria L. B. Brückmann','Latn','Maria Brückmann','Марія Брюкман','Exact same name/title/local co-patron as 1856; relationship to Xaver unstated.')
 person('vytrykush',rs,es,'56beb52c-3d1b-51d8-9b5f-1c7049846571','school_adjunct','Іосафатъ Витрикушъ','Cyrl','Iosafat Vytrykush','Йосафат Витрикуш','Exact same name and local parish school role as original 1852 marriage banns (7 November, museum 2-20 p61 left row 3), naming him as cantor and teacher, age 37; 21 Nov marriage describes schoolmaster (museum 2-19 p33 right row 1), and 1815 baptism also linked. No inference he still lived at house 176 in 1859.')
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=ON');ingest(c)
