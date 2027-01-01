"""Original JBC Greek Catholic directories, 1840 and 1870 exact local rows."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-directory1840-1870:'+k))
ROWS=[
 {'year':'1840','item':'1008803','sha':'a23adf5a1b7f354505d6bcf5617dd1ddff569bce73a708dccce5829592b26aae','printed':'87','pdf':89,'entry':'2','page_sha':'cc36256b98c1d0ebb5be2faa25c37689801c19495d337b2e3c8c40efbe7340b0','index_printed':'196','index_pdf':198,'index_sha':'75ebe932ec69a7db2fd7f8df8a96b0ee243c8114d57a1d2c05e59806585d89b5',
 'title':'Schematismus universi venerabilis cleri dioeceseos Graeco Cath. Premisliensis pro anno Domini MDCCCXL',
 'raw':'2. WOŁOSZCZA Parochia. Eccl. ad S. Joannem Bapt. Patronus Titl. D. Vilhelmus L. B. Brückmann. Parochus Michaël Iwanowski nat. 1772. o. 1802. In Matre cum Żady Num. Anim. Gr. Cath. 1009. In Filiali Maynicz 209. Summa 1218.',
 'fields':{'combined_mother_parish_Zady_population':'1009','Majnycz_greek_catholic_population':'209','total_parish_greek_catholic_population':'1218','priest_birth_year':'1772','priest_ordination_year':'1802','church_dedication_as_written':'Eccl. ad S. Joannem Bapt.'},
 'people':[
 ('patron','63b80329-43cb-5f6d-af39-971977736530','parish_patron','Vilhelmus L. B. Brückmann','Wilhelm von Brückmann','Вільгельм фон Брюкман','Same name and local patron office in 1837–1843 original directories. No residence, property transfer or kinship inferred.'),
 ('priest','1acbd225-6ca1-5c18-aab8-d6aaf9199b54','parish_priest','Michaël Iwanowski','Michael Iwanowski','Михайло Івановський','Same surname as printed, birth 1772, ordination 1802 and office in 1843 directory. Iwanowski remains distinct provisionally from Janowski, despite matching dates and office; spelling conflict retained.')],
 'note':'Religious parish population as reported, mother parish and Żady jointly counted, Maynicz separately. Iwanowski is distinctly printed (also 1843), not normalized to Janowski. No civil population, appointment date or identity merge inferred.'},
 {'year':'1870','item':'1009205','sha':'937f2b2d07b0358c28b9eb2ca2371c2878252e4c1827bf4ef5be9197e072be08','printed':'88','pdf':88,'entry':'24','page_sha':'cc44ade4a286c007c92221c607f7738316f0e55c383f0fd25606f8e250fd5b49','index_printed':'188','index_pdf':189,'index_sha':'588bac75465aebb3bd5c63fec1cb435d187ab12e4577b9458b0139922542fbab',
 'title':'Schematismus universi cleri Orientalis Ritus Catholicorum dioeceseos Premisliensis pro anno Domini 1870',
 'raw':'24. Woloszcza (Волоща) Parochia Ecc. ad S. Joannem Bapt. Patronus T. D. Catharina Brückmann. Parochus Joannes Drzymalik n. 1823, o. 1846, uxor. In Matre et Local. Zady num. anim. gr. cath. 1245. In Filiali Majnycz num. anim. gr. cath. 247. Distr. Sambor. Off. Post. Drohobycz. Summa 1492.',
 'fields':{'combined_mother_parish_Zady_population':'1245','Majnycz_greek_catholic_population':'247','total_parish_greek_catholic_population':'1492','priest_birth_year':'1823','priest_ordination_year':'1846','priest_marital_status_as_written':'uxor.','church_dedication_as_written':'Ecc. ad S. Joannem Bapt.','district_as_written':'Sambor','post_office_as_written':'Drohobycz'},
 'people':[
 ('patron','d9a7b2eb-8edc-529e-b2a4-66430135ec16','parish_patron','Catharina Brückmann','Katarzyna Brückmann','Катерина Брюкман','Qualified same-name, same-locality continuity: 1868/1872/1890 estate-holder and 1872 voter listings. Patron and estate-holder roles are distinct; no new claim of legal title, succession or kinship.'),
 ('priest','a3d6c440-e7cf-5e91-bd0a-35d5e20d246d','parish_priest','Joannes Drzymalik','Joannes Drzymalik','Іван Дрималик','Name, birth year, ordination, marriage status and local office agree with original 1868 and 1873 directories.')],
 'note':'Religious parish population as reported, mother parish and Zady jointly counted, Majnycz separately. Published in 1870; exact observation date and relationship to June 1870 village fire unknown. No estimate of fire losses, property transfer, new legal title, residence or kinship inferred.'}]
def ingest(c):
 for a in ROWS:
  y=a['year']; url=f"https://jbc.bj.uj.edu.pl/Content/{a['item']}/NDIGCZAS103480_{y}_001.pdf"; ref=f'Przemyśl Greek Catholic directory {y} — Voloshcha entry'
  sid,pg,rid,eid=[uid(y+':'+k) for k in ('source','page','record','event')];loc=f"Printed p. {a['printed']}, entry {a['entry']}"
  c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,a['title'],url,a['sha'],'original','Latn','Jagiellonian Digital Library original complete public-domain PDF; source hash for full volume, page hash for local rendered scan. Title, entry and index visually verified.'))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,loc,url+f"#page={a['pdf']}",a['page_sha'],'verified',1,'Original local entry verified against scan; printed page and PDF page preserved.'))
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,loc,'parish_directory',a['raw'],'Latn','clear',a['note']))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'parish_directory',y,y,'year','Gregorian (assumed)','WOŁOSZCZA','Voloshcha',None,rid))
  allfields={**a['fields'],'directory_year':y,'publication_year':y,'index_reference':f"Printed p. {a['index_printed']}, Wołoszcza, p. {a['printed']}",'index_source':url+f"#page={a['index_pdf']}",'index_sha256':a['index_sha']}
  for k,v in allfields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,'clear',None))
  for key,pid,role,literal,lat,cyrl,context in a['people']:
   assert c.execute('select 1 from person where id=? and redirected_to is null',(pid,)).fetchone()
   oid=uid(y+':'+key+':obs')
   c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,literal,'Latn',None,context))
   actual=c.execute('select person_id from observation where id=?',(oid,)).fetchone()[0]
   for n,sc,lang,kind,ver in [(literal,'Latn',None,'as_written','observed'),(lat,'Latn',None,'latin_alias','proposed'),(cyrl,'Cyrl','uk','canonical_ukrainian','proposed')]:
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(y+':'+key+':'+kind),actual,oid,n,sc,lang,kind,ver,context))
   c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=ON');ingest(c)
