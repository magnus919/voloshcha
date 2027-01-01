"""1883 directory entry across two original source pages; no duplicate bequest event."""
import sqlite3,uuid
from pathlib import Path
from ingest_directory1882 import uid as uid1882,FIELDS as fields1882
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-directory1883:'+k))
REF='Przemyśl Greek Catholic directory 1883 — Voloshcha entry'
TITLE='Схиматісмъ всего клира руско-католического епархіи перемыскои на годъ отъ рожд. Хр. 1883'
URL='https://archive.org/download/jbc.bj.uj.edu.pl.NDIGCZAS102756_1883/NDIGCZAS102756_1883.pdf'
BASE_NOTE='Original 1883 publication, not an original census, bequest, approval, construction or death record. Underlying event dates as reported. No individual house, modern building continuity or family relationship inferred. Annual directory may reuse earlier text.'
def ingest(c):
 sid=uid('source')
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,REF,TITLE,URL,None,'original','Cyrl','JBC original id952161, public-domain Internet Archive mirror. Original cover and printed pp160–161 retrieved as individual JP2 leaves 0,161,162 and visually inspected; hashes identify each downloaded scan, not full PDF.'))
 common={k:v for k,v in fields1882.items() if not k.startswith(('reported_','parallel_')) and k not in ('district_as_written','post_office_as_written')}
 common.update(directory_year='1883',publication_year='1883',combined_mother_parish_Zady_population='1375',Majnycz_greek_catholic_population='321',total_parish_greek_catholic_population='1696',firewood_as_written='13 пôвъ латеркôвъ дровъ')
 cont={k:v for k,v in fields1882.items() if k.startswith('reported_') or k in ('district_as_written','post_office_as_written')}
 cont.update(reported_donor_as_written='Міхаиломъ Грушакомъ',reported_consistory_approval_number='1728',reported_synagogue_in_1883='yes',parallel_1882_approval_reference_as_read='1723; retain distinct reading, original decision unverified')
 cont.pop('reported_synagogue_in_1882',None)
 rows=[
 ('160',162,'2f9892c103b0ff4c742e8723f33af3c20d1e071bff96d5b2d1e8e2adb5c4ee45','4. ВОЛОЩА. Пар. Церк. дер. Собора. св. Іоанна Крест. Патроната право почивае. Пар. Пр. Іоаннъ Дрималикъ, р. 1823, рук. 1846, с п. 1852, ж. Въ матернѣй съ присѣлкомъ Зады, ч. д. р. 1375 — дочернѣй Майничъ, ч д р. 321. Всего 1696.',common,'priest','a3d6c440-e7cf-5e91-bd0a-35d5e20d246d','parish_priest','Іоаннъ Дрималикъ','Joannes Drzymalik','Іван Дрималик','Name, office and birth/ordination dates match prior original directories. Reported religious population only; geographic totals distinct.'),
 ('161',163,'6a749c4c8a29bf0378fbbe5a6583d0ff68680ca551e39b8808a011bd3fe20d42','На кладбищи есть деревляна богослужебна часовня Чуда св. Міхаила, въ которой рочно 5 Службъ Божихъ отправляеся, въ силу легата здѣланого здѣшнымъ селяниномъ Міхаиломъ Грушакомъ, а затвердженого рѣш. Епіск. Консіеторія зь 4 Іунія 1864 Ч. 1.728 и рѣш. в. ц. к. Намѣст. зь 16 Іунія 1864 Ч. 29.362. Тутъ есть и синагога жидôвска, котра осталась зь тыхъ временъ, коли село Волоща въ 18 стлѣтію было городкомъ — и звалося Корыткôвъ, жидôвъ 56. Школа етат. 300 зл.',cont,'donor',uid1882('person:donor'),'reported_donor','Міхаиломъ Грушакомъ','Michael Hruszczak','Михайло Грущак','Same reported chapel bequest and approval dates, governor number and annual services as 1882; donor surname spelling differs and 1.728 vs 1.723. Source mention only, not independently verified underlying event or matched resident.')]
 for p,pdf,psha,raw,fields,key,pid,role,literal,lat,cyrl,context in rows:
  pg,rid,eid,oid=[uid(p+':'+k) for k in ('page','record','event','observation')]
  loc=f'Printed p. {p}, entry 4'+(' continuation' if p=='161' else '')
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,loc,URL+f'#page={pdf}',psha,'verified',1,'Original JP2 leaf, page visually verified; no scan hosted.'))
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,loc,'parish_directory',raw,'Cyrl','clear',BASE_NOTE+' '+context))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'parish_directory','1883','1883','year','Gregorian (assumed)','ВОЛОЩА','Voloshcha',None,rid))
  for k,v in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,'qualified' if k.startswith(('reported_','parallel_')) else 'clear',context))
  assert c.execute('select 1 from person where id=? and redirected_to is null',(pid,)).fetchone()
  c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,literal,'Cyrl',None,context))
  actual=c.execute('select person_id from observation where id=?',(oid,)).fetchone()[0]
  for n,sc,lang,kind,ver in [(literal,'Cyrl',None,'as_written','observed'),(lat,'Latn',None,'latin_alias','proposed'),(cyrl,'Cyrl','uk','canonical_ukrainian','proposed')]:c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,n,sc,lang,kind,ver,context))
  c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=ON');ingest(c)
