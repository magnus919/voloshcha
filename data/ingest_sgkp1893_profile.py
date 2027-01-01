"""Original 1893 geographic gazetteer entry; separate reported facts from primary census."""
import sqlite3,uuid
from pathlib import Path
from urllib.parse import urlencode
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-sgkp1893-profile:'+k))
REF='Słownik geograficzny 1893, vol. XIII — Wołoszcza z Zadami'
TITLE='Słownik geograficzny Królestwa Polskiego i innych krajów słowiańskich, t. XIII (1893)'
FILE='File:PL Słownik geograficzny Królestwa Polskiego i innych krajów słowiańskich. T. 13.pdf'
URL='https://commons.wikimedia.org/wiki/'+FILE.replace(' ','_')
PAGE_URL='https://commons.wikimedia.org/w/index.php?'+urlencode({'page':897,'title':FILE})
PAGE_SHA='bacb084085dd62be12ea7bd26441d0f20920bfee144ca28dbb901ce357497e0b'
LOC='Printed p. 897, left column, Wołoszcza z Zadami'
TYPE='historical_village_profile'
def ingest(c):
 sid,pg,rid,eid=[uid(k) for k in ('source','page','record','event')]
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,REF,TITLE,URL,None,'other','Latn','Warsaw 1893, volume XIII, entry credited Lu. Dz. Warsaw University Library scan on Wikimedia Commons; original publication is public domain, but compiled secondary rather than original census/charter. No scan republished.'))
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,LOC,PAGE_URL,PAGE_SHA,'verified',1,'Printed and PDF page 897; hash identifies retrieved original page preview, not whole volume.'))
 raw='Wołoszcza z Zadami, wś, pow. samborski. W r. 1890 było 315 dm., 1745 mk. w gm., 9 dm., 63 mk. na obsz. dwor. (1266 gr.-kat., 457 rzym.-kat., 85 izrl.; 1388 Rus., 420 Pol.). | Selected factual extract: distance from Sambor 32 km east and Łąka 9 km east; southern-west settlement elevation 276 m; Zady east; Bystrzyca southeast boundary; wooden Roman Catholic church reported built 1703 and consecrated 1858; masonry chapel on old cemetery and wooden Greek Catholic cemetery chapel; one-class school and communal loan fund 2107 złr.'
 note='Period gazetteer published 1893, not another census, royal grant or building construction event. 1890 population figures as reported; estate count of 63 conflicts with 41 in the primary census entry, scope or compilation difference unresolved. Do not alter primary count. Reported church dates and structural history require original building records, not proof of physical continuity. No house-level or named personal inference.'
 c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,LOC,TYPE,raw,'Latn','qualified',note))
 c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,TYPE,'1893','1893','year','Gregorian','Wołoszcza z Zadami','Voloshcha',None,rid))
 fields={
 'publication_year':'1893','population_report_year':'1890',
 'reported_commune_houses':'315','reported_commune_population':'1745','reported_manorial_area_houses':'9','reported_manorial_area_population':'63',
 'reported_combined_greek_catholic':'1266','reported_combined_roman_catholic':'457','reported_combined_jewish':'85',
 'reported_combined_Rus_as_labelled':'1388','reported_combined_Pol_as_labelled':'420',
 'reported_major_estate_arable_morgi':'154','reported_major_estate_meadow_garden_morgi':'3537','reported_major_estate_pasture_morgi':'36','reported_major_estate_woodland_morgi':'510',
 'reported_smallholding_arable_morgi':'487','reported_smallholding_meadow_garden_morgi':'1642','reported_smallholding_pasture_morgi':'573',
 'reported_distance_from_Sambor_km':'32','reported_distance_from_Laka_km':'9','reported_settlement_elevation_m':'276',
 'reported_roman_catholic_parish_foundation_year':'1703','reported_roman_catholic_wooden_church_construction_year':'1703','reported_roman_catholic_church_consecration_year':'1858',
 'reported_old_cemetery_masonry_chapel':'yes','reported_greek_catholic_wooden_cemetery_chapel':'yes','reported_school_classes':'1','reported_communal_loan_fund_capital_zlr':'2107',
 'reported_source_reference_1870':'Literaturnyj Sbornyk Matycy, 1870, p. 31',
 'reported_source_reference_1864':'Słowo, 1864, no. 69',
 'reported_artifact_source_reference_1888':'Szaraniewicz, Katalog wystawy archeologicznej we Lwowie, 1888, p. 9'}
 for k,v in fields.items():
  q='clear' if k=='publication_year' else 'qualified';n='Reported by the 1893 compiled gazetteer, not independently verified underlying data.' if q=='qualified' else None
  if k=='reported_manorial_area_population':n='63 as printed; primary 1890 census entry reports 41. Scope or compilation discrepancy unresolved.'
  c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,q,n))
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=ON');ingest(c)
