"""Verified 1868 Przemyśl Greek Catholic directory, printed 1867, Voloshcha entry only."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-greek-catholic-directory-1868:'+k))
def ingest(c):
 sid,pg,rid,eid=map(uid,['source','p83','parish','event'])
 url='https://books.google.com/books?id=9J5jAAAAcAAJ'
 citation=url+'&vq=%D0%92%D0%BE%D0%BB%D0%BE%D1%89%D0%B0&pg=PA83#v=onepage&q=%D0%92%D0%BE%D0%BB%D0%BE%D1%89%D0%B0&f=false'
 title='Схиматісмъ всего клира каѳоліковъ обряду греческо-руского епархіи Перемыской на годъ 1868 (Przemyśl, printed 1867)'
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,'Przemyśl Greek Catholic directory 1868 — Voloshcha entry',title,url,'7a4dbfbe00b05c776309df6736667e1f76f2c91adbd41b3f0f3646bbd835c418','original','Cyrl','Austrian National Library copy digitized by Google Books; source hash identifies observed title-page image, not whole volume. Title page explicitly prints directory year 1868 and publication year 1867. Link only; no scan published.'))
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,'Printed p. 83, entry 4, XXI Decanatus Mokrzanensis (heading p. 82)',citation,'2e65c62a5043e309a1314a262c28e54b198b0a51224e87c1ed735b89f82f3590','verified',1,'Original rendered page image visually checked; only Voloshcha entry indexed.'))
 raw='Волоща (Woloszcza). Пар., Церк. Собора св. Іоанна Кр. | Ктіторъ: Т. Г. Францъ Ксаверій бар. Брикманъ. | Парохъ Іоаннъ Дрималикъ, у. 1823, рук. 1846, жен. | Въ матернѣй число душъ гр. руск. 1203 | — дочернѣй Майничъ, ч. д. р. 242 | Повѣтъ Самбôръ; ур. пошт. Дрогобычь. Всего 1445'
 note='1868 directory year, printed 1867. Mother church congregation 1203, daughter church Majnycz 242, parish total 1445; not a civil census or standalone village headcount. Zady not separately specified. Priest ordained 1846, marked married; abbreviation before 1823 reads у., probably birth year by directory convention, qualified interpretation. No exact appointment, residence, property transfer, kinship or house inferred.'
 c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,'Mokrzany deanery, entry 4 — Волоща (Woloszcza)','parish_directory',raw,'Cyrl','qualified',note))
 c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'parish_directory','1868','1868','year','Gregorian (assumed)','Волоща (Woloszcza)','Voloshcha',None,rid))
 fields={'directory_year':'1868','publication_year':'1867','deanery_as_written':'ДЕКАНАТЪ МОКРЯНСКІЙ. Decanatus Mokrzanensis','church_dedication_as_written':'Церк. Собора св. Іоанна Кр.','patron_as_written':'Т. Г. Францъ Ксаверій бар. Брикманъ','parish_priest_as_written':'Іоаннъ Дрималикъ','priest_birth_year_as_written':'у. 1823','priest_ordination_year':'1846','priest_marital_status_as_written':'жен.','mother_church_greek_catholics':'1203','daughter_church_as_written':'Майничъ','daughter_church_greek_catholics':'242','total_parish_greek_catholics':'1445','district_as_written':'Самбôръ','postal_office_as_written':'Дрогобычь','population_scope':'Greek Catholic parish; mother church and named daughter church, Zady not separately enumerated'}
 for k,v in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,'qualified' if k=='priest_birth_year_as_written' else 'clear',note if k in ['priest_birth_year_as_written','population_scope'] else None))
 priest='a3d6c440-e7cf-5e91-bd0a-35d5e20d246d'
 patron=uid('person:franz-xaver-brueckmann')
 assert c.execute('select 1 from person where id=?',(priest,)).fetchone()
 c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(patron,'1868','provisional'))
 for key,pid,role,literal,lat,cyrl,context in [
 ('priest',priest,'parish_priest','Іоаннъ Дрималикъ','Ioann Drymalyk','Іван Дрималик','Same named local parish priest explicitly identified in 1888 birth/baptism row (R. Joannis Drymalik parochi in Woloszcza, married to Balbina); original 1868 directory confirms spelling and married clerical role.'),
 ('patron',patron,'parish_patron','Т. Г. Францъ Ксаверій бар. Брикманъ','Franz Xaver Brückmann','Франц Ксаверій Брюкман','Exact 1868 name and patron role; possible same person as Xaver von Brückmann in 1830–35 directories, but separate provisional identity because time gap and full name differ. No inferred ownership or kinship.')]:
  oid=uid(key+':obs')
  c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,literal,'Cyrl',None,context))
  actual=c.execute('select person_id from observation where id=?',(oid,)).fetchone()[0]
  for n,sc,lang,kind,ver in [(literal,'Cyrl',None,'as_written','observed'),(lat,'Latn',None,'latin_alias','proposed'),(cyrl,'Cyrl','uk','canonical_ukrainian','proposed')]:
   c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(key+':'+kind),actual,oid,n,sc,lang,kind,ver,context))
  c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=ON');ingest(c)
