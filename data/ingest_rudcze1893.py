"""Official 1893 court notice for a local cadastral meadow parcel."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-rudcze1893:'+key))
def ingest(c):
    sid=uid('source');pg=uid('page');rid=uid('record');eid=uid('event')
    url='https://jbc.bj.uj.edu.pl/Content/19397/PDF/DIGCZAS002001_1893_197.pdf'
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,'Gazeta Lwowska 1893 nr.197 — Rudcze parcel','Gazeta Lwowska, 30 August 1893, no. 197, p. 8, Księgi gruntowe, L. 16810 [5234 3–3]',url,'8b82a66b98345b84551f4ca1b0b6e2dd56171f7c22152b6636f302a9273e10be','original','Latn','Jagiellonian Digital Library original newspaper; title and court notice visually verified.'))
    c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,'Printed p. 8, cols. 1–2, Księgi gruntowe',url+'#page=8','2cd10ee9f21dce0e1cc9f216752d0cc7f7c9d786c8316854f0639cd2ed61bfd6','verified',1,'Notice L. 16810 [5234 3–3], section III; local parcel only.'))
    raw='C. k. wyższy Sąd krajowy we Lwowie podaje do wiadomości, że wskutek edyktu tutejszego z dnia 26 kwietnia 1892 do l. 9801 otwarto nowe księgi gruntowe: […] III. dla parceli gruntowej lk. 1916 łąki zwanej „Rudcze“ w objętości 117 morgów 670□° położonej w gminie katastralnej Wołoszcza-Zady, powiatu sądowego Łąka, a do wykazu hipotecznego l. 318 obejmującego dobra tabularne Susułów powiatu sądowego w Komarnie w myśl uchwały c. k. wyższego sądu krajowego z dnia 20 września 1891 l. 20458 dopisać się mającej […] zaś co do parceli gruntowej pod III. bliżej opisanej z dniem 31 sierpnia 1892 upłynął. […] ażeby zarzuty swe najdalej do dnia 1 marca 1894 […] zgłosili […] Lwów, dnia 18 lipca 1893.'
    note='Official higher regional court notice dated 18 July 1893, printed 30 August, confirms the new land books had opened. Section III concerns an expressly identified local meadow called Rudcze, cadastral parcel 1916, measuring 117 morgs and 670 square fathoms in the cadastral municipality Wołoszcza-Zady. The court cites its prior ruling of 20 September 1891 (20458) for the parcel to be entered in mortgage register 318 of the Susułów estate in Komarno judicial district, and edict 9801 of 26 April 1892. Initial claims deadline for this parcel had expired on 31 August 1892; objections invited by 1 March 1894. No precise transfer completion, owner, building number or geometry is reported. The registry and parcel numbers are not house numbers.'
    c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,'L. 16810, section III — Rudcze meadow parcel','land_registry_notice',raw,'Latn','clear',note))
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'land_registry_notice','18 lipca 1893','1893-07-18','day','Gregorian','Wołoszcza-Zady','Voloshcha and Zady (cadastral municipality)',None,rid))
    fields={'court_notice_number':'16810','publication_date':'1893-08-30','court_notice_date':'1893-07-18','parcel_number_as_written':'lk. 1916','parcel_name_as_written':'Rudcze','land_kind_as_written':'łąki','area_morg':117,'area_square_fathoms':670,'cadastral_municipality':'Wołoszcza-Zady','judicial_district':'Łąka','receiving_mortgage_register':'318','receiving_estate':'Susułów','receiving_judicial_district':'Komarno','earlier_ruling_date':'1891-09-20','earlier_ruling_number':'20458','edict_date':'1892-04-26','edict_number':'9801','initial_claims_deadline':'1892-08-31','objection_deadline':'1894-03-01','scope':'local parcel only; no owner named'}
    for k,v in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,str(v),str(v),'clear',None))
    assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON');ingest(c)
