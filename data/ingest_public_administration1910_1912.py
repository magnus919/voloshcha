"""Local personless extracts from original fiscal and medical-district notices."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-public-admin:'+k))
def ingest(c):
    reports=[
      ('1910-10-29','1910-11-08','Gazeta Lwowska 1910 nr.253 — aggregate fiscal auction notice','Gazeta Lwowska, 8 November 1910, no. 253, p. 7, fiscal notice L.34.738/10','https://jbc.bj.uj.edu.pl/Content/26871/PDF/DIGCZAS002001_1910_253.pdf','61f22742940dce384419b8c37587c0095c25aca4e96e9a4a262a92e37ff62889',7,'ea57cfdf1e0ac54aadac8e36edb61557a23767636d96d6fef3900fcdde43b8d9','fiscal_auction_notice',[
       ('Sambor fiscal notice L.34.738/10, row 2','Łąka-Wołoszcza | Podatek spożywczy od wina moszczu winnego i owocowego | 450 | 45','Łąka-Wołoszcza','Laka–Voloshcha fiscal district',{'notice_reference':'L.34.738/10','tax_as_written':'Podatek spożywczy od wina moszczu winnego i owocowego','starting_bid_crowns':'450','deposit_crowns':'45','proposed_lease_start':'1911-01-01','proposed_lease_end':'1913-12-31','auction_scheduled':'1910-11-15','tariff_as_written':'Taryfa C. ustawy z dnia 18 maja 1875 Dz. p. p. Nr. 84','regional_supplement_percent':'30'})]),
      ('1911-07-22','1911-07-30','Gazeta Lwowska 1911 nr.172 — aggregate medical district notice','Gazeta Lwowska, 30 July 1911, no. 172, p. 9, district physician vacancy L.2952','https://jbc.bj.uj.edu.pl/Content/37074/PDF/DIGCZAS002001_1911_172.pdf','8999382fe8531bb189b58a3b351d4445e7c572bc82d10d9179a9c9abbd246557',9,'a0aa8b5cfe64d979c5d3db8a61a496e9362600fd830d6db11aa50fc573c9715a','medical_district_notice',[
       ('Sambor district physician vacancy L.2952 — local excerpt','lekarza okręgowego z siedzibą w Łące | 9 sierpnia 1892 l. 38.180 | Wołoszcza | 1000 kor. | 600 kor.','Wołoszcza','Voloshcha (Laka sanitary district)',{'notice_reference':'L.2952','position_as_written':'lekarza okręgowego z siedzibą w Łące','seat_as_written':'Łąka','district_ruling_date':'1892-08-09','district_ruling_reference':'38.180','annual_salary_crowns':'1000','annual_travel_allowance_crowns':'600','application_deadline':'1911-09-01','provisional_appointment_period':'one year'})]),
      ('1912-09-30','1912-10-11','Gazeta Lwowska 1912 nr.234 — aggregate fiscal auction notice','Gazeta Lwowska, 11 October 1912, no. 234, p. 7, fiscal notice L.30733/912','https://jbc.bj.uj.edu.pl/Content/37619/PDF/DIGCZAS002001_1912_234.pdf','f9a57acdf259c90f8e7d5914ea090b46553e1453e0526c503f90e3c588e453d9',7,'1240a6d4ed3224fff545afd488701ce6502bc7960f00780e254a55ee8d387260','fiscal_auction_notice',[
       ('Sambor fiscal notice L.30733/912, row 1','Łąka-Wołoszcza | mięsa | 1572 K','Łąka-Wołoszcza','Laka–Voloshcha fiscal district',{'notice_reference':'L.30733/912','tax_as_written':'mięsa','starting_bid_crowns':'1572','deposit_percent':'10','proposed_lease_start':'1913-01-01','proposed_lease_end':'1915-12-31','auction_scheduled':'1912-10-24'}),
       ('Sambor fiscal notice L.30733/912, row 10','Łąka-Wołoszcza | wina | 367 K','Łąka-Wołoszcza','Laka–Voloshcha fiscal district',{'notice_reference':'L.30733/912','tax_as_written':'wina','starting_bid_crowns':'367','deposit_percent':'10','proposed_lease_start':'1913-01-01','proposed_lease_end':'1915-12-31','auction_scheduled':'1912-10-24'})])]
    for date,pub,ref,title,url,sha,page,psha,typ,rows in reports:
        sid=uid(date+':source');pg=uid(date+':page');citation=url+f'#page={page}'
        c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,url,sha,'original','Latn','Original Jagiellonian Digital Library scan, masthead and local notice visually verified.'))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,f'Printed p. {page}, Sambor district notice',citation,psha,'verified',1,'Only local aggregate evidence transcribed; no personal or house data published.'))
        for row,raw,local,norm,fields in rows:
            rid=uid(date+':record:'+row);eid=uid(date+':event:'+row)
            note=('Advertised annual starting bid for the combined fiscal district’s right to collect the specified tax; neither realized tax revenue nor winning bid, actual contract, individual lessee or house. Auction schedule and proposed lease period are not proof of performance or termination of another lease.' if typ=='fiscal_auction_notice' else 'Public vacancy for district physician seated in Łąka; the notice cites the 1892 ruling including Voloshcha. No appointment, physician name, local clinic, patient or house is documented in the local excerpt.')
            c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,row,typ,raw,'Latn','clear',note))
            c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,typ,date,date,'day','Gregorian',local,norm,None,rid))
            fields.update({'publication_date':pub,'notice_signed_date':date,'scope':'public aggregate administrative notice, no individuals or houses'})
            for k,v in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,str(v),str(v),'clear',None))
    assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON');ingest(c)
