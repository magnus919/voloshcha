"""Original 1882 Greek Catholic parish directory, including the reported chapel bequest."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-directory1882:'+k))
REF='Przemyśl Greek Catholic directory 1882 — Voloshcha entry'
TITLE='Схиматісмъ всего клира руско-католического епархіи перемыскои на годъ отъ рожд. Хр. 1882'
URL='https://archive.org/download/jbc.bj.uj.edu.pl.NDIGCZAS102756_1882/NDIGCZAS102756_1882.pdf'
SHA='f9b39aa4042c75642731107403070fb216e91543576bab912d7e66e58cc49821'
PSHA='fe8bdd1700c88ec42b53cb69b144ef5f41afff44425279e645e11f41586a539b'
LOC='Printed p. 174, entry 4'
RAW='4. ВОЛОЩА, Пар. Церк. дер. Собора св. Іоанна Крест. Патроната право почивае. Пар. Пр. Іоаннъ Дрималикъ, р 1823, рук. 1846, с. п. 1852, ж. Въ матерней съ присѣлкомъ Зады, число душъ р. 1350 — дочерней Майничъ, число душъ р. 320. Всего 1670. | На кладбищи есть деревляна богослужебна часовня Чуда св. Міхаила, въ которой рочно 5 службъ Божихъ отправляеся, въ силу легата здѣланого здѣшнымъ селяниномъ Міхаиломъ Грущакомъ, а затвердженого рѣшеніемъ Епіск. Консіеторія зь дня 4 Іунія 1864 Ч. 1.723 и рѣш. в. ц. к. Намѣстн. зь дня 16 Іунія 1864 Ч. 29.362. | Суть есть и синагога жидôвска, котра осталась зь тыхъ временъ, коли село Волоща въ 18 столѣтію было городкомъ — и звалося Корыткôвъ, жидôвъ 56. Школа етатова, 300 зл.'
NOTE='Original 1882 publication, not original 1864 bequest or approvals, census, construction, burial or death record. Reported religious counts have differing scope: mother parish with Zady and Majnycz separately; Jewish count scope unspecified. The synagogue’s historical town origin is retrospective. No construction date, physical continuity, present whereabouts, house assignment, actual service date, individual Jewish residents or family relationship inferred. The 1883 edition reads approval number 1.728; 1882 scan reads 1.723, retain both as printed/read. The donor named in the report is not uniquely identifiable among similarly named parish residents.'
FIELDS={
 'directory_year':'1882','publication_year':'1882','combined_mother_parish_Zady_population':'1350','Majnycz_greek_catholic_population':'320','total_parish_greek_catholic_population':'1670',
 'priest_birth_year':'1823','priest_ordination_year':'1846','priest_local_service_since_year_as_reported':'1852','priest_marital_status_as_written':'ж.','church_dedication_as_written':'Собора св. Іоанна Крест.','church_material_as_written':'дер.','patronage_as_written':'Патроната право почивае.',
 'parish_endowment_arable_morgi':'8','parish_endowment_arable_square_fathoms':'1237','parish_endowment_meadow_morgi':'32','parish_endowment_meadow_square_fathoms':'343','parish_endowment_pasture_as_written':'пасов. съ громадою','firewood_as_written':'13 пôвъ латеркôвъ дровъ','congrua_supplement_zlr':'221','congrua_supplement_kr':'62','congrua_decision_date_as_reported':'1867-12-31','congrua_decision_number_as_reported':'80889',
 'reported_cemetery_chapel_dedication_as_written':'Чуда св. Міхаила','reported_cemetery_chapel_material':'wooden','reported_annual_chapel_services':'5','reported_donor_as_written':'Міхаиломъ Грущакомъ','reported_donor_description_as_written':'здѣшнымъ селяниномъ','reported_consistory_approval_date':'1864-06-04','reported_consistory_approval_number':'1723','reported_governor_approval_date':'1864-06-16','reported_governor_approval_number':'29362',
 'parallel_1883_approval_reference_as_printed':'1728; 1882 read 1723, possible typography or reading discrepancy; underlying approval not seen.',
 'reported_synagogue_in_1882':'yes','reported_synagogue_origin':'Author attributes it to 18th-century Korytków town; no independent construction record.','reported_Jewish_population':'56','reported_state_school_zlr':'300','district_as_written':'Самбôръ','post_office_as_written':'Лука'
}
def ingest(c):
 sid,pg,rid,eid=[uid(k) for k in ('source','page','record','event')]
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,REF,TITLE,URL,SHA,'original','Cyrl','Przemyśl 1882, Jagiellonian Digital Library public-domain original id952160, Internet Archive mirror verified size and MD5 (55,579,587 bytes; e52e4c8c84e976cb0453a35193ef01fa), independent SHA-256. Original cover and p174 visually verified, direct link only.'))
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,LOC,URL+'#page=176',PSHA,'verified',1,'Printed p. 174, PDF176, entry 4. 350 DPI closer reading of 1864 decision number 1.723; no scan hosted.'))
 c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,LOC,'parish_directory',RAW,'Cyrl','clear',NOTE))
 c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'parish_directory','1882','1882','year','Gregorian (assumed)','ВОЛОЩА','Voloshcha',None,rid))
 for k,v in FIELDS.items():
  q='qualified' if k.startswith('reported_') else 'clear'
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,q,NOTE if q=='qualified' else None))
 priest='a3d6c440-e7cf-5e91-bd0a-35d5e20d246d';donor=uid('person:donor')
 assert c.execute('select 1 from person where id=? and redirected_to is null',(priest,)).fetchone()
 c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(donor,'2027-01-01','provisional'))
 for key,pid,role,literal,lat,cyrl,context in [
 ('priest',priest,'parish_priest','Іоаннъ Дрималикъ','Joannes Drzymalik','Іван Дрималик','Printed name, birth and ordination match original 1856–1873 local clergy directories; same office.'),
 ('donor',donor,'reported_donor','Міхаиломъ Грущакомъ','Michael Hruszczak','Михайло Грущак','Local villager named as bequest donor, confirmed in this edition only; multiple historic namesakes and no unique identity, no specific house or death.')]:
  oid=uid('observation:'+key)
  c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,literal,'Cyrl',None,context))
  actual=c.execute('select person_id from observation where id=?',(oid,)).fetchone()[0]
  for n,sc,lang,kind,ver in [(literal,'Cyrl',None,'as_written','observed'),(lat,'Latn',None,'latin_alias','proposed'),(cyrl,'Cyrl','uk','canonical_ukrainian','proposed')]:
   c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,n,sc,lang,kind,ver,context))
  c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=ON');ingest(c)
