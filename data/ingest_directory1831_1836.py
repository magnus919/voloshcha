"""Verified original Przemysl Greek Catholic directory entries, 1831 and 1836."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k): return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-directory1831-1836:'+k))
GALLERY='https://www.apokryfruski.org/wp-content/gallery/archiwum_nadsanie_schem'
def img(year,scan):return GALLERY+year+'/schematyzm_'+scan+'.jpg'
ROWS=[
('1831','001','054','116','104','227','061254ca79e80d347b8948d5689f6beb0a8f7c8f5978aebad54b8fea7b4caf50','3218c8af8380568192e7dc11bec906cdd822a6d5e1f234b634f5459b5015f597','070f7c06ac0fa3ef9e34dfa103ae576e60e8b9b465c7ebfee806b21f828f3059','2. WOŁOSZCZA Parochia. Eccl. ad S. Joannem Bapt. | Patronus Titl. D. Xaverius L. B. Brückmann. | Parochus Michaël Janowski nat. 1772, ord. 1802. | In Matre Numerus Animarum Gr. Cath. 913. | In Filiali Majnicz et Zady 280. | Schola Paroch. Adj. Onuphrius Czajka. | Summa 1193.',{'mother_parish_greek_catholic_population':'913','combined_Majnycz_Zady_population':'280','total_parish_greek_catholic_population':'1193'},'Mother church count only, Majnicz and Zady jointly counted as filial places; neither hamlet can be disaggregated; no civil population or exact appointment date inferred.'),
('1836','120','168','219','95','197','73d11e88e2dfc8addd85c285b941a4c3137744cb885abe7ee0b999e3e9055e1c','e80e96eb2ccc8df3ebac17f77b5ebedc875f030e18f55918119247692d45381f','6e92589fe6f68b3fb2ddb535e7155dee4a36e739dcaa1af9ec359983d0bd373c','2. WOŁOSZCZA Parochia Eccl. ad S. Joannem Bapt. | Patronus Titl. D. Xaverius L. B. Brückmann. | Parochus Michaël Janowski nat. 1772, ord. 1802. | In Matre cum fil. Zady Num. Anim. Gr. Cath. 956. | In Filiali Majnicz 242. | Summa 1198.',{'combined_mother_parish_Zady_population':'956','Majnycz_greek_catholic_population':'242','total_parish_greek_catholic_population':'1198'},'Mother church and Zady jointly counted, Majnicz separate. No school adjunct stated in this entry. No civil population, appointment date or person’s residence/kinship inferred.')
]
PEOPLE=[
('janowski','44b59f11-2912-5698-a60f-12c32c3b14d0','parish_priest','Michaël Janowski','Michaël Janowski','Михайло Яновський','Same full name, birth 1772, ordination 1802 and parish priest office in neighboring directory years; 1843 Iwanowski remains separately identified.'),
('bruckmann','9f6d8da4-8e10-5eb3-bf78-3a8e0af0d38f','parish_patron','Xaverius L. B. Brückmann','Xaver von Brückmann','Ксаверій фон Брюкман','Same full name and patron office as 1830, 1833 and 1835 original directory rows; no kinship, residence or property transfer inferred.'),
('czajka','a06e1954-7018-555b-a1c0-12bcfd465684','school_adjunct','Onuphrius Czajka','Onuphrius Czajka','Онуфрій Чайка','Same name and school adjunct office in 1833 and 1835 original local directory entries; no kinship or residence inferred.')]
def ingest(c):
 for year,cover,page,index,pnum,inum,hcover,hpage,hindex,raw,fields,note in ROWS:
  ref=f'Przemyśl Greek Catholic directory {year} — Voloshcha entry'
  title=f'Schematismus universi venerabilis cleri dioeceseos Gr. Cathol. Premisliensis pro anno Domini {year}'
  sid,pg,rid,eid=[uid(year+':'+k) for k in ('source','page','record','event')]
  loc=f'Printed p. {pnum}, XXII Decanatus Mokrzanensis, entry 2'
  c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,img(year,cover),hcover,'original','Latn','Apokryf Ruski historical directory photograph; source hash refers to cover, not full volume. Original cover, printed local row and index visually verified.'))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,loc,img(year,page),hpage,'verified',1,'Only original Voloshcha entry; preserve printed religious population scopes.'))
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,loc,'parish_directory',raw,'Latn','clear',note))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'parish_directory',year,year,'year','Gregorian (assumed)','WOŁOSZCZA','Voloshcha',None,rid))
  allfields={**fields,'directory_year':year,'publication_year':year,'church_dedication_as_written':'Eccl. ad S. Joannem Bapt.','priest_birth_year':'1772','priest_ordination_year':'1802','index_reference':f'Printed p. {inum}, Wołoszcza, p. {pnum}, entry 2' if year=='1831' else f'Printed p. {inum}, Wołoszcza, p. {pnum}','index_source':img(year,index),'index_sha256':hindex}
  for k,v in allfields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,'clear',None))
  for key,pid,role,literal,lat,cyrl,context in PEOPLE[:3 if year=='1831' else 2]:
   assert c.execute('select 1 from person where id=?',(pid,)).fetchone()
   oid=uid(year+':'+key+':obs')
   c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,literal,'Latn',None,context))
   actual=c.execute('select person_id from observation where id=?',(oid,)).fetchone()[0]
   for n,sc,lang,kind,ver in [(literal,'Latn',None,'as_written','observed'),(lat,'Latn',None,'latin_alias','proposed'),(cyrl,'Cyrl','uk','canonical_ukrainian','proposed')]:
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(year+':'+key+':'+kind),actual,oid,n,sc,lang,kind,ver,context))
   c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=ON');ingest(c)
