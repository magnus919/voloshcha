"""Original 1897 gazetteer: explicitly distinguished estate holders and population source."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-bigo-1897:'+k))
def ingest(c):
    sid=uid('source');pg=uid('page')
    url='https://sbc.org.pl/Content/9756/PDF/9756.pdf'
    title='Jan Bigo, Najnowszy skorowidz wszystkich miejscowości z przysiółkami w Królestwie Galicyi, Wielkiem Księstwie Krakowskiem i Księs. Bukowińskiem (Lwów: nakładem autora; Drukarnia Dziennika Polskiego, 1897)'
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,'1897 Jan Bigo gazetteer — Voloshcha and Zady',title,url,'1849a5dd6d4567aa6a3f70ae47f3ea3839bf9ab6ed19976f0b03381a2fcabf64','original','Latn','Original public Silesian Digital Library scan; full PDF hash and rendered page hash.'))
    c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,'Printed p. 212; PDF page 212',url+'#page=212','a5fb209002b76f5d6b78213aefc45027a407281e0eceade87a8421f88d5924d8','verified',2,'Original title page, row and column headers visually verified. One printed row, separated into observations about the 1897 directory and 1890 population.'))
    def row(key,kind,date,raw,note,fields):
        rid=uid(key+':record');eid=uid(key+':event')
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,'Wołoszcza 1) i Zady 2) w. — '+key,kind,raw,'Latn','clear',note))
        c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,kind,date,date,'year','Gregorian','Wołoszcza i Zady','Voloshcha and Zady',None,rid))
        for k,v in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,str(v),str(v),'clear',None))
        return rid,eid
    note='The 1897 directory explicitly maps the two numbered localities to separate landowners: Józef Diamantstein of Voloshcha and Albert Brückmann of Zady. No joint ownership or transfer date implied. Both parishes are local, with the post office at Łąka 9.5 km and telegraph at Dobrowlany 9.2 km. The population column refers to 1890 and is recorded separately.'
    r,e=row('directory','estate_directory','1897','Wołoszcza 1) i Zady 2) w. | Sambor | Łąka | ł. i g. loco | Łąka | Dobrowlany | 9·5 | 9·2 | 1745 | 1) Józef Diamantstein 2) Albert Brückmann',note,{'owner_of_Wołoszcza':'Józef Diamantstein','owner_of_Zady':'Albert Brückmann','district':'Sambor','judicial_district':'Łąka','parishes_as_written':'ł. i g. loco','post_office':'Łąka','post_distance_km':'9.5','telegraph_office':'Dobrowlany','telegraph_distance_km':'9.2'})
    for pid,raw,context in [
      ('d7da88ff-9c4f-5d07-b509-e3fb2ce97624','Józef Diamantstein','The school council protocol of 25 January 1880 explicitly identifies Józef Diamantstein as owner of Voloshcha. The same exact name, estate and overlapping historical roles establish strong contextual identity. Earlier records include the 1877 storm and the school contribution dispute; no specific modern parcel or transfer date inferred.'),
      ('b98d311e-9af5-58a5-a206-97444b2107d2','Albert Brückmann','The 1887 Roman Catholic birth and baptism for Felicia Sophia Stephania explicitly describes Albertus Henricus Romualdus Brückmann (qualified expanded name) as heir/owner of the Zady estate. The given name, surname, specific estate and timing support the same identity. No wider kinship asserted.')]:
        assert c.execute('SELECT 1 FROM person WHERE id=?',(pid,)).fetchone()
        oid=uid('owner:'+pid)
        c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,r,pid,'estate_holder',raw,'Latn',None,context))
        actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
        c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':as-written'),actual,oid,raw,'Latn','pl','as_written','observed',context))
        c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(e,oid,'estate_holder'))
    row('population','population_census','1890','Wołoszcza 1) i Zady 2) w. | 1745','The directory was published in 1897 but the population column specifically cites the 1890 census. The combined population agrees with the official municipality total of 1745. This is a derivative compilation, not an independently conducted census.',{'population_present':1745,'publication_year':1897,'census_scope':'Voloshcha and Zady combined','source_independence':'derivative of 1890 census'})

    # Two additional independently published original gazetteer images. Neither is a scan hosted by the Atlas.
    def scanned_source(key,ref,title,url,locator,sha,count):
        nonlocal pg
        sid=uid(key+':source');pg=uid(key+':page')
        c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,url,None,'original','Latn','National Library of Poland original scan published through Polona/Commons GLAM. Page SHA-256 is original downloaded image.'))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,locator,url,sha,'verified',count,'Original printed row and column headings visually verified.'))
    scanned_source('1868','1868 Przemyśl gazetteer — Voloshcha and Zady','Najnowszy skorowidz wszystkich miejscowości położonych w Królestwie Galicyi i Lodomeryi jakoteż w Wielkiem Księstwie Krakowskiem i Księstwie Bukowińskiem pod względem nowej politycznej organizacyi kraju (Przemyśl: Karl Dienstl, 1868), National Library of Poland 1.475.772 A','https://commons.wikimedia.org/wiki/File:Najnowszy_skorowidz_wszystkich_miejscowosci_polozonych_w_Krolestwie_Galicyi_i_Lodomeryi_1868_(103976021).jpg','Printed p. 223; Polona scan index 232','8ec393ac6d911d3c70a06b46a3ebc9f4f64cdeb707d51302f68c794fdf042d9f',1)
    r,e=row('1868-directory','estate_directory','1868','Wołoszcza z Zadami wieś | Sambor | loco r. k. i g. k. | Bronica | 1 | Bar. Brücksmann','The 1868 gazetteer names a Baron Brücksmann as holder of the combined locality. No given name is printed. This is an unresolved named occurrence and is not linked to any specific previously named Brückmann. Both local Catholic parishes are listed; Bronica postal office at one historical mile, as printed. No population column.',{'owner_as_written':'Bar. Brücksmann','district':'Sambor','parishes_as_written':'loco r. k. i g. k.','post_office':'Bronica','post_distance_literal':'1 mil','polona_original':'https://polona.pl/item/najnowszy-skorowidz-wszystkich-miejscowosci-polozonych-w-krolestwie-galicyi-i-lodomeryi,OTI4ODc4NTI/232/'})
    pid=uid('unresolved-1868-bruecksmann');oid=uid('1868-owner')
    context='Only surname and title are explicitly given. Provisional identity may be one of the named Brückmann owners; no evidence to distinguish yet.'
    c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-31T00:00:00Z','provisional'))
    c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,r,pid,'estate_holder','Bar. Brücksmann','Latn',None,context))
    actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
    for name,script,lang,kind,verification in [('Bar. Brücksmann','Latn','pl','as_written','observed'),('Brücksmann','Latn',None,'latin_alias','proposed'),('Брюксманн','Cyrl','uk','canonical_ukrainian','proposed')]:
        c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,name,script,lang,kind,verification,context))
    c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(e,oid,'estate_holder'))
    scanned_source('1904','1904 Jan Bigo gazetteer — Voloshcha and Zady','Jan Bigo, Najnowszy skorowidz wszystkich miejscowości z przysiółkami (Lwów: nakł. aut., Drukarnia Ludowa, 1904), National Library of Poland DŻS XXIII A','https://commons.wikimedia.org/wiki/File:Najnowszy_skorowidz_wszystkich_miejscowosci_z_przysiolkami_w_Krolestwie_Galicyi_1904_(80678614).jpg','Printed p. 199; Polona scan index 222','82d2019c5485e087116c5cb0948d7d1dd9f2820b4ec6f4d8ca89377444f1f638',2)
    r,e=row('1904-directory','estate_directory','1904','Wołoszcza i Zady w. | Sambor | Łąka | ł. gr. loco | Łąka | 9·5 | Dobrowlany | 9·2 | 1995 | Albert br. Brückmann','Albert Baron Brückmann is the sole named estate holder for the combined locality in this 1904 edition. The 1897 gazetteer named separate Voloshcha and Zady holders. This is evidence of a change in the reported ownership arrangement, not proof of a transfer date or parcel boundaries. Both local parishes, postal and telegraph distances also confirmed. Population refers to 1900.',{'owner_as_written':'Albert br. Brückmann','district':'Sambor','judicial_district':'Łąka','parishes_as_written':'ł. gr. loco','post_office':'Łąka','post_distance_km':'9.5','telegraph_office':'Dobrowlany','telegraph_distance_km':'9.2','polona_original':'https://polona.pl/item/najnowszy-skorowidz-wszystkich-miejscowosci-z-przysiolkami-w-krolestwie-galicyi,NjU0NTg5NTg/222/'})
    pid='b98d311e-9af5-58a5-a206-97444b2107d2';oid=uid('1904-albert');context='Same given name, surname, and estate as 1897 directory and 1887 baptism naming him as heir of Zady. Strong contextual link, no other kinship.'
    assert c.execute('SELECT 1 FROM person WHERE id=?',(pid,)).fetchone()
    c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,r,pid,'estate_holder','Albert br. Brückmann','Latn',None,context));actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':as-written'),actual,oid,'Albert br. Brückmann','Latn','pl','as_written','observed',context))
    c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(e,oid,'estate_holder'))
    row('1904-population','population_census','1900','Wołoszcza i Zady w. | 1995','The 1904 title page explicitly states the population figures are based on the 1900 calculation. The combined figure equals the municipality population 1956 plus estate population 39 in the official 1900 census, suggesting both scopes are included; no independent count or boundary change inferred.',{'population_present':1995,'publication_year':1904,'census_scope':'Voloshcha and Zady combined; matches municipality plus estate','source_independence':'derivative of 1900 census','title_reference':'https://commons.wikimedia.org/wiki/File:Najnowszy_skorowidz_wszystkich_miejscowosci_z_przysiolkami_w_Krolestwie_Galicyi_1904_(80671204).jpg','title_sha256':'fbc4bd3bc96c841523c673b4fa310a4928d26ce7600ae86ca0439ae6e336070a'})
    assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON');ingest(c)
