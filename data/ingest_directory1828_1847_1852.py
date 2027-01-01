"""Original JBC Greek Catholic diocesan directories, limited to four verified local rows."""
import sqlite3, uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-directory1828-1847-1852:'+k))
JAN='44b59f11-2912-5698-a60f-12c32c3b14d0'
WIL='63b80329-43cb-5f6d-af39-971977736530'
PAUL='e431bf98-b5cf-5ebb-900f-52503715c16b'
FRAN=uid('1828:patron:person')
STUB=uid('1847:school:person')
SOURCES={
 '1828':('1008796','049149f45a5f113128225a624b2de585d9549a73832fb4f44a5c926084d42344'),
 '1847':('1008808','2986d1c0ecdd867b369e5d05583cf329547cf0cf131e64fd7ccf80be59c82370'),
 '1852':('1008812','2215553364300f12a54d6edc5e9fcb2bd211997f9cf73075fe0b8098e369c21c')}
def url(y):return f'https://jbc.bj.uj.edu.pl/Content/{SOURCES[y][0]}/NDIGCZAS103480_{y}_001.pdf'
ROLE={
 'jan':(JAN,'parish_priest','Michael Janowski','Михайло Яновський','Same named local pastor in neighboring original directory years and original parish registers.'),
 'jan1852':(JAN,'parish_priest_as_listed','Michael Janowski','Михайло Яновський','The same 1852 publication lists him among the clergy deceased in 1851; this is retained office information, not evidence of life or service in 1852.'),
 'wil':(WIL,'parish_patron','Wilhelm von Brückmann','Вільгельм фон Брюкман','Same name and local patron office as 1837–1843 original directories. No estate transfer or kinship inferred.'),
 'paul':(PAUL,'parish_coadjutor','Paulus Podłuski','Павло Подлуський','Same name and local coadjutor office as original marriage officiant and father records.'),
 'fran':(FRAN,'parish_patron','Francis. L. B. Brückmann',None,'Abbreviated name only; possible link to Xaverius or Franz Xaver remains unresolved.'),
 'stub':(STUB,'school_adjunct','Basilius Stuban','Василь Стубан','Original school adjunct listing; no residence or kinship inferred.'),
 'dead':(JAN,'deceased_priest','Michael Janowski','Михайло Яновський','Same local pastor; independently corroborates documented death on 1851-11-17 without adding a duplicate personal death event.')}
ROWS=[
 ('1828','45',47,'entry 2','17aa26cbc85bda65782eb49304afebda04e13d6dd498cd85196890895802b5ac','parish_directory','1828','2. WOŁOSZCZA Parochia. Patr. Illmus Francis. L. B. Brückmann. Parochus Michael Janowski. Animae gr. Cath. 1195.',
 {'total_parish_greek_catholic_population':'1195'}, [('fran','Francis. L. B. Brückmann'),('jan','Michael Janowski')],'Parish religious population as reported, not civil census; no subdivided local counts, exact appointment date or patron identity merger inferred.'),
 ('1847','106',108,'entry 24','5c6adfa8d3c2874f15ee32c4aac31462a9ccf8bce63fa04f71eb8a4014e3b724','parish_directory','1847','24. Wołoszcza. Parochia E. ad S. Joan. Bapt. Patronus Titl. D. Wilhelmus L. B. de Brückmann. Parochus Michaël Janowski n. 1772. o. 1802. Coadj. priv. Paulus Podłuski n. 1822. o. 1846. In Matre c. Zady Num. Anim. G. C. 1220. In Local. Majnicz 241. Summa 1461. Schol. paroch. Adj. Basilius Stuban Juv. 12.',
 {'combined_mother_parish_Zady_population':'1220','Majnycz_greek_catholic_population':'241','total_parish_greek_catholic_population':'1461','priest_birth_year':'1772','priest_ordination_year':'1802','coadjutor_birth_year':'1822','coadjutor_ordination_year':'1846','parish_school_youth_count':'12','church_dedication_as_written':'E. ad S. Joan. Bapt.','index_reference':'Printed p. 201, Wołoszcza 106','index_sha256':'84247d655008b77e24049149f767a8acc7d8dbdfbd2225a7808b46dbaa09e8e3'},
 [('wil','Wilhelmus L. B. de Brückmann'),('jan','Michaël Janowski'),('paul','Paulus Podłuski'),('stub','Basilius Stuban')],'Mother parish and Zady counted jointly, Majnicz separately. School count describes youth, not named persons. No civil population or exact appointment dates inferred.'),
 ('1852','102',104,'entry 24','b043aba005d80c4c90e32eeef8b67ad7e8f6bffe1d5562ff01b23a237ea212b1','parish_directory','1852','24. Wołoszcza (Волоща). Parochia E. ad S. Joan. B. Patronus Titl. D. Vilhelmus L. B. Brückmann. Parochus Michael Janowski, n. 1772. o. 1802. Coadj. Paulus Podłuski, n. 1822. o. 1846. In Matre cum Zady Num. Anim. Gr. Cath. 1130. In Local. Majnicz 230. Summa 1360.',
 {'combined_mother_parish_Zady_population':'1130','Majnycz_greek_catholic_population':'230','total_parish_greek_catholic_population':'1360','priest_birth_year':'1772','priest_ordination_year':'1802','coadjutor_birth_year':'1822','coadjutor_ordination_year':'1846','church_dedication_as_written':'E. ad S. Joan. B.','index_reference':'Printed p. 196, Wołoszcza 102','index_sha256':'4935227c400c44e4fa3499823e892c95c13f0ceb8d15047096b897f455f01181','priest_status_as_reported':'Listed as pastor in the entry; same directory separately reports death in 1851.'},
 [('wil','Vilhelmus L. B. Brückmann'),('jan1852','Michael Janowski'),('paul','Paulus Podłuski')],'Publication year is 1852, not proof that each listed individual was alive then. The same directory explicitly identifies Janowski as deceased in 1851; earlier office information appears retained. Mother and Zady count joint; Majnicz separate.'),
 ('1852','174',176,'death roster row 11','aaa523ae55fd41a2421c906d33a9a0726eff9450327078d08b1be5706306670a','clergy_death_roster','1851','Presbyteri anno 1851 mortui. Janowski Michael, Parochus in Wołoszcza.',
 {'reported_death_year':'1851','roster_heading':'Presbyteri anno 1851 mortui','exact_death_date':'Not stated in this roster.'},
 [('dead','Janowski Michael')],'Independent diocesan roster corroborates the death year; the original parish death entry provides 1851-11-17. This is a roster report, not a second death event.')]
def ingest(c):
 for pid in [FRAN,STUB]:c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,?)',(pid,'2027-01-01','provisional',None))
 for y,(item,sha) in SOURCES.items():
  sid=uid(y+':source')
  c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,f'Przemyśl Greek Catholic directory {y} — Voloshcha entry',f'Schematismus cleri dioeceseos Graeco-Catholicae Premisliensis pro anno {y}',url(y),sha,'original','Latn','Jagiellonian Digital Library original complete PDF; title and exact local printed rows visually verified. Source SHA-256 refers to full PDF; page hash to locally rendered scan.'))
 for y,num,pdf,loc,h,typ,date,raw,fields,people,note in ROWS:
  sid=uid(y+':source'); pg,rid,eid=[uid(y+':'+num+':'+k) for k in ['page','record','event']]
  locator=f'Printed p. {num}, {loc}'
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,locator,url(y)+f'#page={pdf}',h,'verified',1,'Original local row visually verified; PDF page differs from printed page.'))
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,locator,typ,raw,'Latn','clear',note))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,typ,date,date,'year','Gregorian (assumed)','Wołoszcza','Voloshcha',None,rid))
  for k,v in {**fields,'directory_year':y,'publication_year':y}.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,'clear',None))
  for key,literal in people:
   pid,role,lat,cyrl,context=ROLE[key]
   assert c.execute('select 1 from person where id=? and redirected_to is null',(pid,)).fetchone()
   oid=uid(y+':'+num+':'+key+':obs')
   c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,literal,'Latn',None,context))
   actual=c.execute('select person_id from observation where id=?',(oid,)).fetchone()[0]
   for n,sc,lang,kind,ver in [(literal,'Latn',None,'as_written','observed'),(lat,'Latn',None,'latin_alias','proposed')]+([(cyrl,'Cyrl','uk','canonical_ukrainian','proposed')] if cyrl else []):
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(y+':'+num+':'+key+':'+kind),actual,oid,n,sc,lang,kind,ver,context))
   c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=ON');ingest(c)
