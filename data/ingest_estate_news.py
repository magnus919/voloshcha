"""Original provincial directory, two contemporary newspaper reports, and 1910 aggregate census."""
from pathlib import Path
import sqlite3, uuid
BASE=Path(__file__).resolve().parent
def uid(k): return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-estate-news:'+k))
def ingest(c):
    def source(key,ref,title,url,sha,page,psha,locator):
        sid=uid(key+':source'); pg=uid(key+':page')
        c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,url,sha,'original','Latn','Original printed source; full PDF and rendered original page independently checked. Link only; no scans hosted.'))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,locator,url+'#page='+str(page),psha,'verified',1,'Local entry visually verified against original scan.'))
        return pg
    def record(key,pg,loc,kind,raw,date,precision,note,fields,qualified=True):
        rid=uid(key+':record'); eid=uid(key+':event')
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,loc,kind,raw,'Latn','qualified' if qualified else 'clear',note))
        c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,kind,date,date,precision,'Gregorian','Wołoszcza','Voloshcha (subject locality)',None,rid))
        for k,v in fields.items(): c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,str(v),str(v),'qualified' if qualified else 'clear',note))
        return rid,eid
    def person(key,rid,eid,role,raw,latin,uk,context):
        pid=uid('person:'+key);oid=uid(rid+':'+role)
        c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-31T00:00:00Z','provisional'))
        c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,raw,'Latn',None,context))
        actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
        for val,script,lang,kind,status in [(raw,'Latn',None,'as_written','observed'),(latin,'Latn',None,'latin_alias','proposed'),(uk,'Cyrl','uk','canonical_ukrainian','proposed')]:
            c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,val,script,lang,kind,status,context))
        c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
    pg=source('1856','1856 Galician provincial directory — estate holdings','Handbuch des Lemberger Statthalterei-Gebietes in Galizien für das Jahr 1856 (Lemberg: k.k. galiz. Aerarial-Staats-Druckerei, 1856)','https://www.mtg-malopolska.org.pl/images/skany/schematyzmy/szematyzm_1856_w.pdf','92e75c883eaf5d9972101f7b2b8a78b931b21c0cdff789b374e5aeda9a540f5c',168,'556ee05811e2473519f41b95f33d8abc278e2fac1e37d348471ea844c14a654e','Printed p. 325; PDF p. 168; Verzeichniss der Gütercomplexe')
    note="The 1856 directory names Wilhelm Bruckmann, Freiherr von, and one unnamed co-owner. In 1848 the published directory instead names Wilhelm's heirs. The 1856 entry may reflect a successor or outdated administrative information; no assertion that the earlier Wilhelm was alive, nor a transfer or kinship."
    r,e=record('1856',pg,'Wołoszcza entry','estate_directory','Wołoszcza. Sbr. K. Bez. Łąka. Bes. Bruckmann Wilhelm, Freiherr von, und 1 Antheilsbesitzer.','1856','year',note,{'unnamed_shareholders_count':1,'estate_holder_as_written':'Bruckmann Wilhelm, Freiherr von'})
    person('wilhelm-1856-unresolved',r,e,'estate_holder','Bruckmann Wilhelm, Freiherr von','Wilhelm Bruckmann','Вільгельм Брукман',note)
    joint='Two contemporary newspapers describe the same Radziwiłłów expedition and report corresponding Ludwik/Ludwig names. The July article identifies him as Baron Ludwik Bruckmann of Voloshcha; the December article gives Ludwig Brükmann, age 24. Linked as a strong contextual identification, not as proof of a family relationship with other Bruckmanns.'
    pg=source('1863-july','Gazeta Narodowa 1863 no. 124 — Voloshcha prisoner report','Gazeta Narodowa (Lwów), 10 July 1863, no. 124, p. 3, Kronika','https://upload.wikimedia.org/wikipedia/commons/5/5f/Gazeta_Narodowa._1863%2C_nr_124_%28IA_jbc.bj.uj.edu_pl.DIGCZAS002027_1863_124%29.pdf','a675adb2f7ee0fc080307d68096e071323cc6366b1384ee92c17a6ced862b935',3,'7fb317e5b96d38a64122e2c95e513c76ae0c1811ddbaaae1ad551018feb7e0af','Printed p. 3, Kronika')
    r,e=record('1863-july',pg,'Prisoner list from Radziwiłłów expedition','historical_newspaper_report','baron Ludwik Bruckmann z Wołoszczy (Sambor)','1863-07-10','day','The newspaper lists him among prisoners taken near Radziwiłłów and held in Krzemieniec, Dubno or Zhytomyr; his individual prison is not stated. Date is publication, not the date of capture. '+joint,{'reported_status':'prisoner','reported_expedition':'Radziwiłłów','individual_prison':'not specified','date_semantics':'publication date'})
    person('ludwik-1863',r,e,'reported_person','baron Ludwik Bruckmann','Ludwik Bruckmann','Людвік Брукман',joint)
    pg=source('1863-dec','Gazeta Narodowa 1863 no. 266 — Voloshcha prisoner follow-up','Gazeta Narodowa (Lwów), 29 December 1863, no. 266, p. 2, Korespondencje Gazety Narodowej','https://upload.wikimedia.org/wikipedia/commons/6/65/Gazeta_Narodowa._1863%2C_nr_266_%28IA_jbc.bj.uj.edu_pl.DIGCZAS002027_1863_266%29.pdf','28747f1e0155a1e9b0b3dd13979999e795ebef4508a1c72643549d8024015789',2,'5c6ddb146ab375bbfa440bb5a51190d30289e6d645b3eff28b77d2e0b13b6609','Printed p. 2, correspondence from Volhynia dated 18 December')
    r,e=record('1863-dec',pg,'List of sentenced prisoners of Radziwiłłów expedition','historical_newspaper_report','Ludwig Brükmann l. 24','1863-12-29','day','A correspondent reports the prisoners were removed from the northern tower of the Kyiv citadel in early November and sentenced to Siberia. Name and age appear in the list. No individual destination, arrival, return or exact sentence date is known. Date is publication. '+joint,{'reported_age_years':24,'reported_status':'sentenced to Siberia','reported_expedition':'Radziwiłłów','correspondence_date':'1863-12-18','date_semantics':'publication date'})
    person('ludwik-1863',r,e,'reported_person','Ludwig Brükmann','Ludwig Brükmann','Людвік Брукман',joint)
    pg=source('1910','1918 Jan Bigo gazetteer — 1910 Voloshcha population','Jan Bigo, Najnowszy skorowidz wszystkich miejscowości z przysiółkami, 5th ed. (Lwów: I. Jaeger, 1918), p. 185','https://sbc.nowysacz.pl/Content/1763/PDF/1763_Najnowszy_skorowidz_wszystkich_miejscowosci_z_przy.pdf','7a3656730e8fbe15bd01832501983c5fced085f1836454c3b2f9f24c7b2fbef7',221,'bdb830dbc1197d27bc931bfb9ef2e1bc2e817fc763b53e306a56ece5cc12ea5f','Printed p. 185; PDF p. 221')
    r,e=record('1910',pg,'Wołoszcza i Zady population excerpt','population_census','Wołoszcza i Zady w. | 2309','1910','year','1918 edition preface states that population is from the 1910 calculation and the gazetteer is compiled from official data. Combined Voloshcha and Zady; the territorial inclusion of the estate is not established. This is a contemporary compilation, not the original official 1910 table. No person or house identity is inferred.',{'population_present':2309,'census_scope':'Wołoszcza and Zady combined (estate inclusion unspecified)','preface_reference':'https://sbc.nowysacz.pl/Content/1763/PDF/1763_Najnowszy_skorowidz_wszystkich_miejscowosci_z_przy.pdf#page=2','publication_year':1918,'preface_render_sha256':'1a9f9d9aed2548296afe259bdc49eba88cfb428c906cd81c4567d5d6d1222370'})
    assert not c.execute('PRAGMA foreign_key_check').fetchall()
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON');ingest(c)
