"""One original published 1968 local-history entry, factual aggregates only.

The encyclopedia is a secondary account, not the original census/land record.
Do not publish the page image, its prose, or named people.
"""
import sqlite3,uuid
from pathlib import Path
from urllib.parse import urlencode
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-soviet1968-summary:'+k))
REF='1968 History of Cities and Villages of the Ukrainian SSR — Voloshcha aggregate profile'
LOC='Printed p. 317, left column, Voloshcha entry'
TYPE='historical_village_profile'
URL='https://resource.history.org.ua/item/0010407'
PAGE_URL='https://commons.wikimedia.org/w/index.php?'+urlencode({'page':328,'title':'File:Історія міст і сіл Української РСР. Львівська область.pdf'})
PAGE_SHA='fe8544b671be4748fc30a05fd52b9587d5eb1f76f6a9408795e994e262c19e36'
TITLE='Історія міст і сіл Української РСР: Львівська область (1968)'
def ingest(c):
 sid,pg,rid,eid=[uid(k) for k in ('source','page','record','event')]
 c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,REF,TITLE,URL,None,'other','Cyrl','Kyiv, Main Editorial Office of Ukrainian Soviet Encyclopedia, Academy of Sciences of the Ukrainian SSR, Institute of History, 1968; volume editorial chair V. Yu. Malanchuk. Institute catalog and original printed page on Wikimedia Commons (file labeled CC BY-SA 4.0). No source prose or scan republished; independently extracted facts only.'))
 c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,LOC,PAGE_URL,PAGE_SHA,'verified',1,'Original printed p. 317, PDF page 328. Hash identifies retrieved page image from cited Commons viewer, not full volume. Do not publish image.'))
 c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,LOC,TYPE,'Factual extract (not transcription): publication 1968; reported population 1,590; 2,031 ha agricultural land and 750 ha arable at the May 1 collective farm; reported 1,376 ha reclaimed from marsh; eight-year school, library and club; aggregate wartime forced-labor removal count reported as 383 young people.','Latn','qualified','Source is a period Soviet state encyclopedia, not a census, contemporary land register, or independent forced-labor roster. Figures are as reported, precise observation dates unstated. Do not treat aggregate as verified individuals, repeat ideological framing, or infer household/member-level information.'))
 c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,TYPE,'1968','1968','year','Gregorian','Волоща','Voloshcha',None,rid))
 fields={
 'publication_year':('1968','clear','Publication date only; snapshot dates unspecified.'),
 'reported_population':('1590','qualified','No census date or primary enumeration identified.'),
 'collective_farm_as_written':('1-е Травня','clear','Central farm seat in the village; not all village land.'),
 'reported_collective_farm_agricultural_land_ha':('2031','qualified','Farm agricultural land as reported.'),
 'reported_collective_farm_arable_land_ha':('750','qualified','Part of reported agricultural area.'),
 'reported_reclaimed_marshland_ha':('1376','qualified','Source reports reclaimed land; geography, dates and method not stated.'),
 'reported_school_duration_years':('8','qualified','Source reports an eight-year school.'),
 'reported_library':('yes','qualified','Reported institution.'),
 'reported_club':('yes','qualified','Reported institution.'),
 'reported_wartime_forced_labor_removal_youth_count':('383','qualified','Source reports aggregate youth taken to Germany during occupation. No original list, dates or named individuals verified.'),
 'reported_distance_from_district_center_km':('27','qualified','Source describes district center to the south; no surveyed coordinate inferred.'),
 'reported_distance_from_railway_station_km':('9','qualified','Station Dobriavliany as reported; no route or geometry inferred.'),
 'data_representation':('independent factual extract; not verbatim source transcription','clear','No source prose or scan included in dataset.')}
 for k,(v,q,note) in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,q,note))
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=ON');ingest(c)
