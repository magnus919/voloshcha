"""1873 Przemyśl Greek Catholic schematism, original Voloshcha entry."""
import sqlite3, uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k): return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-greek-catholic-directory-1873:'+k))
def ingest(c):
    sid,pg,rid,eid=map(uid,['source','p90','parish','event'])
    url='https://jbc.bj.uj.edu.pl/Content/1009206/NDIGCZAS103480_1873_001.pdf'
    cite=url+'#page=94'
    title='Schematismus Universi Venerabilis Cleri Ruthenorum Catholicorum Dioeceseos Premisliensis, Samboriensis et Sanocensis pro Anno Domini 1873'
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,'Przemyśl Greek Catholic directory 1873 — Voloshcha entry',title,url,'c5de3f423aa55eda37be94b1ca948d2dbe2fedb4977fd2a88e0124d1f896aa4a','original','Latn','Jagiellonian Library original digitized 1873 edition; SHA-256 identifies the entire source PDF. Link only; no scan published.'))
    c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,'Printed p. 90, entry 24 (PDF p. 94)',cite,'ce8bb423e89921e2bae76724b4fd3d11830c77c66ccd3d88954a8f501542a4fd','verified',1,'Original rendered page checked; Voloshcha entry only.'))
    raw='Wołoszcza (Волоща) Parochia Ecc. ad S. Joannem Bapt. | Patronus T. D. Franciscus L. B. Brückmann | Parochus Joannes Drzymalik n. 1823, o. 1846. uxor. | In Matre et Local. Zady num. anim. gr. cath. 1286 | In Filiali Majnycz num. anim. gr. cath. 263 | Distr. Sambor Off. Post. Łąka | Summa 1549'
    note='Directory year 1873, not appointment date. The main church and Zady are counted together (1286 Greek Catholics); filial Majnycz separately (263), parish total 1549. Not an all-faith civil census or separate village headcount. Priest born 1823 and ordained 1846, married according to the directory; 1859 edition conflicts on ordination year (1844). Ecclesiastical patronage does not establish ownership, acquisition or kinship. Franciscus is a shorter recorded name than the 1868 patron Franz Xaver Brückmann; same parish, baron title and patron role five years apart support the provisional identity link, but further documentary corroboration is desirable. No linkage to the father Franciscus in the 1906 death record or earlier Xaverius inferred.'
    c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,'Entry 24 — Wołoszcza (Волоща)','parish_directory',raw,'Latn','qualified',note))
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'parish_directory','1873','1873','year','Gregorian (assumed)','Wołoszcza (Волоща)','Voloshcha',None,rid))
    fields={'directory_year':'1873','publication_year':'1873','church_dedication_as_written':'Ecc. ad S. Joannem Bapt.','patron_as_written':'T. D. Franciscus L. B. Brückmann','parish_priest_as_written':'Joannes Drzymalik','priest_birth_year_as_written':'n. 1823','priest_ordination_year':'1846','priest_marital_status_as_written':'uxor.','mother_church_greek_catholics':'1286','daughter_church_as_written':'Majnycz','daughter_church_greek_catholics':'263','total_parish_greek_catholics':'1549','district_as_written':'Sambor','postal_office_as_written':'Łąka','population_scope':'Greek Catholic parish; mother church and Zady combined, Majnycz filial church separately'}
    for k,v in fields.items(): c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,'clear',note if k=='population_scope' else None))
    people=[
        ('priest','a3d6c440-e7cf-5e91-bd0a-35d5e20d246d','parish_priest','Joannes Drzymalik','Joannes Drzymalik','Іван Дрималик','Same local priest, name, birth and ordination years confirmed across 1856, 1862 and 1868 directory entries.'),
        ('patron','5cd99d0b-e2c5-5184-831b-8f31ba7cb1e4','parish_patron','T. D. Franciscus L. B. Brückmann','Franciscus Brückmann','Франц Брюкман','Provisional continuity with 1868 named Franz Xaver Brückmann: same titled patron, parish and first given name. No Xaverius or 1906 father link inferred.')
    ]
    for key,pid,role,literal,lat,cyrl,context in people:
        assert c.execute('select 1 from person where id=?',(pid,)).fetchone()
        oid=uid(key+':obs')
        c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,literal,'Latn',None,context))
        actual=c.execute('select person_id from observation where id=?',(oid,)).fetchone()[0]
        for n,sc,lang,kind,ver in [(literal,'Latn','la','as_written','observed'),(lat,'Latn',None,'latin_alias','proposed'),(cyrl,'Cyrl','uk','canonical_ukrainian','proposed')]:
            c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(key+':'+kind),actual,oid,n,sc,lang,kind,ver,context))
        c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
    assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('pragma foreign_keys=ON')
        ingest(c)
