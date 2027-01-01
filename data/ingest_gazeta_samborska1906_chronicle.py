"""Three original Gazeta Samborska installments; publication reports, not primary deeds.

Source-specific historical mentions are provisional where identity is unresolved.
No unverified family edges, parcel assignments, duplicate vital events or modern GPS.
"""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-gazeta-samborska1906-chronicle:'+k))
TYPE='historical_village_chronicle'
PEOPLE={
 'korytko':(None,'Franciszek Korytko','Францішек Коритко','The chronicle names Franciszek Korytko but the 1688 original court record identifies both father and son with this name. Unresolved which person the reported events concern; do not merge either.'),
 'diamant':('d7da88ff-9c4f-5d07-b509-e3fb2ce97624','Józef Diamantstein','Йосиф Діамантштайн','Exact name and local estate-owner role corroborated by original 1877 storm memorial, school protocols, 1897 gazetteer and 1905 official estate register; the demolition and acquisition claims are still newspaper reports.'),
 'ilinski':(None,'hr. Iliński','граф Іллінський','Count Iliński, described as Russian senator; given name not stated. No identity assertion beyond this source.'),
 'zab':(None,'Zabierzewski','Забєжевський','The husband of Iliński’s daughter in the chronicle; given name not stated, relationship and death reported retrospectively, not independent evidence.'),
 'zabwife':(None,'Zabierzewska–Brückmannowa','Забєжевська-Брюкман','Iliński’s daughter, called Zabierzewska then Brückmannowa by the author. Given name not stated. Narrative only; 1831 death and chapel details not verified by original vital or construction record.'),
 'fran':(None,'Franciszek Brückmann','Францішек Брюкман','Early Franciszek, described as the widower and testator. The 1828 abbreviated Francis. and later Xaver/Franz Xaver patron records do not independently establish the same identity; keep distinct provisionally.'),
 'iskender':(None,'Iskender-pasza','Іскендер-паша','The author calls this Turkish general the brother of Zabierzewska and reports he died in 1858. No independently verified relationship or vital event.'),
 'wil':('63b80329-43cb-5f6d-af39-971977736530','Wilhelm von Brückmann','Вільгельм фон Брюкман','Same named local patron/estate holder in original 1837–1852 directories. Newspaper narrative claims 1853 death, sons and estate division; these are unverified reports, not new vital/transfer events.'),
 'lud':(None,'Ludwik Brückmann','Людвік Брюкман','Named brother of Wilhelm in reported will, owner of neighboring estate group. Do not conflate with younger 1863 prisoner or other Ludwik entries.'),
 'xav':(None,'Ksawery Brückmann','Ксаверій Брюкман','Reported son of Wilhelm, retained Wołoszcza after division. Multiple overlapping Xaver/Franciszek Xawery existing identities need independent review; no automatic merge.'),
 'hen':(None,'Henryk Brückmann','Генріх Брюкман','Reported son of Wilhelm and recipient of Majnicz; do not merge with similarly named original record observations before independent corroboration.'),
 'karol':(None,'Karol Szajnocha','Кароль Шайноха','Historian named by author; local oral birthplace claim ascribed to former nurse, not verified birth record.'),
 'nurse':(None,'Marya Stebelska, zamężna Stupnicka','Марія Стебельська, у шлюбі Ступницька','Named nurse and oral informant; claimed 1876 local death not verified in currently indexed records; no observed maiden/marital identity across other sources.'),
}
ROWS=[
 ('027','2948','1906-07-08','86c2e77c2747b10fc88017541b5991480284e7ebab987a4b9579eac6771006ff','d93b6b93440e0f87164f252e49bf61e6a89c36523a7283dfd220567b6ed8f586',
 'WOŁOSZCZA. WIEŚ W POWIECIE SAMBORSKIM.',
 'W Wołoszczy był wspaniały pałac o kilkanastu pokojach i obszernej sali, ozdobiony na zewnątrz wieżami i widetami, prawdopodobnie pobudowany przez tegoż Fr. Korytkę z drzewa, i pałac ten z biegiem czasu mocno zaczął podupadać, aż dopiero przed kilkunastu laty został rozebrany przez teraźniejszego właściciela Wołoszczy Józefa Diamantsteina i na tem miejscu, gdzie stał ten wspaniały pałac, stoi teraz pojedyncza chałupa, w której mieszka dzierżawca.',
 {'reported_17th_century_estate_complex':'Wołoszcza with Manasterzec, Terszaków and Mosty with Świniusza; Franciszek Korytko as reported owner.',
 'reported_roman_catholic_church_establishment_year':'1703','reported_town_initiative':'Korytków; synagogue and straight road toward Komarno, town name later disappeared; synagogue remained as of 1906.',
 'palace_construction_attribution':'Probably Franciszek Korytko, wooden palace with rooms, hall, towers and turrets, according to author.',
 'palace_demolition_time_as_written':'przed kilkunastu laty','reported_palace_demolition_actor':'Józef Diamantstein','reported_palace_site_1906':'Single cottage used by leaseholder on former palace site; no parcel number.',
 'reported_park_orchard_area':'More than 4 morgi.',
 'local_tradition_Zady_origin':'Author explicitly attributes story to tradition: former peasant cottages on orchard site moved about half a mile east to former manor orchards; Sady later named Zady.',
 'reported_Majnicz_origin':'Author cites parish inventory: several householders moved about half a mile west onto estate land; Korytko attribution uncertain.',
 'reported_ownership_late_18th_century':'Count Iliński, mechanism explicitly unknown; eventual dowry to his daughter as recounted.'},
 [('korytko','Franciszka Korytki'),('diamant','Józefa Diamantsteina'),('ilinski','hr. Ilińskiego'),('zab','Zabierzewskiego'),('zabwife','p. Zabierzewskiej')],
 'First installment. Publication date not actual construction, demolition or property dates. The Korytków initiative is a retrospective account separate from original charter evidence. Source explicitly describes traditional Zady origin and uncertain Korytko attribution; no house-number continuity or modern location inferred.'),
 ('028','2949','1906-07-15','a5da9dbce4ae930b76da79c350626b64508ab15aaf57f06c5c2518bc58c9157a','b7edb5026d179a28eef9d36d1f9b9024a608d65818b86ad4f60bf914c7262919',
 'WOŁOSZCZA. WIEŚ W POWIECIE SAMBORSKIM. (Ciąg dalszy)',
 'W roku 1831. zagościła do naszego kraju cholera... w drodze przed Komarnem poczuła się być słabą, kazała zatem nawrócić do Wołoszczy i tutaj w parę godzin zmarła. Pogrzebano ją w czystem polu za wsią i zasypano niegaszonem wapnem, a w rok zaś później kazał Brückmann na jej grobie wymurować kaplicę... Przy tej kaplicy znajduje się cmentarz dla parafian obr. łać.',
 {'reported_Zabierzewski_couple_arrival':'1802–1803; took management of estate, reportedly no more than ten years, then separated.',
 'reported_widow_remarriage':'Author reports return with Brückmann following first husband’s death; names and exact dates unstated.',
 'reported_widow_death_year':'1831','reported_widow_death_circumstance':'Travel toward Lviv, illness before Komarno, returned to Wołoszcza and died hours later during cholera period; no certified cause.',
 'reported_masonry_chapel_construction_relative':'One year after reported death, approximately 1832; on grave, endowed for weekly Mass.',
 'reported_latin_rite_cemetery_location':'Adjoining grave chapel as of 1906.',
 'reported_castle_hill_name':'Howda','reported_castle_condition_1906':'Reported formerly water-surrounded defensive castle, no visible trace in 1906.',
 'local_tradition_field_name':'Stojalce; reported eastern encampment story, not independently verified.',
 'reported_Bystrzyca_mills':'Three mills on former side branch in early 19th century; only traces in 1906 following changed river course.',
 'reported_Iskender_relation':'Author describes Iskender-pasza as widow’s brother; no independent verification.',
 'reported_testament':'Franciszek Brückmann reportedly left estate to two brothers; exact succession date and terms unverified.',
 'editorial_qualification':'July 22 continuation explicitly disputes portrayal of the brothers’ finances and questions prior banknote allegation. Do not adopt allegation as fact.'},
 [('ilinski','hr. Ilińskiego'),('zab','Zabierzewski'),('zabwife','ś. p. Zabierzewskiej — Brückmanowej'),('fran','Franciszek Brückman'),('iskender','Iskender-pasza')],
 'Second installment. Publication date not dates of past events. Death, chapel, mills and estate chronology are retrospective claims; no duplicate death, fabricated illness diagnosis or property transfer. The later editorial correction expressly questions the author’s alleged banknote story and corrects the brothers’ finances; accusation not adopted.'),
 ('029','2950','1906-07-22','d5e91694a596d916180f7cb97282d669b563b9372aff251013855f05cb6d5d2a','67d840a315f05c219103465e97189cf6425d5323db99a1fc7d9f0de387d85c2d',
 'WOŁOSZCZA. WIEŚ W POWIECIE SAMBORSKIM. (Dokończenie.)',
 'W r. 1853. zmarł Wilhelm B. pozostawiając majątek dwom synom Ksaweremu i Henrykowi... W samej Wołoszczy, gdzie niegdyś wznosił się zamek obronny a następnie dwór właścicieli, odróżnia się wzgórze, na którem obecnie stoi kościół i rezydencya łać. proboszcza.',
 {'reported_Wilhelm_and_Ludwik_division':'Wilhelm reportedly took Wołoszcza with Zady and Majnicz; Ludwik in Manasterzec with Terszaków and Mosty/Świniusza.',
 'reported_oak_forest_area':'Up to 1400 morgi; author reports exploitation following poor financial results.',
 'reported_Wilhelm_death_year':'1853 (retrospective account, not original vital entry).',
 'reported_Wilhelm_sons':'Ksawery and Henryk as reported, exact kinship unverified independently.',
 'reported_notarial_division':'Reported division in Wołoszcza before Drohobych notary p. B.; Ksawery retained Wołoszcza, Henryk received Majnicz and adjacent former estate lands.',
 'reported_Diamantstein_acquisition':'Former leaseholder reportedly acquired both estates after sons’ financial difficulty; dates unspecified.',
 'editorial_correction':'Editor states brothers had respectable positions in Prussia before inheritance; author’s assertion they were poor inaccurate. Editor also questions prior banknote fabrication claim.',
 'reported_castle_manor_site_1906':'Author identifies hill of former castle and manor as then-site of Roman Catholic church and rectory; no coordinate or parcel inferred.',
 'reported_Greek_Catholic_cemetery_location':'Separate hill described as cemetery of Greek Catholic parish.',
 'reported_marsh_hay_transport':'Hay from Dniester marshes transported only following severe winter freeze, as reported.',
 'reported_Szajnocha_birthplace_oral_claim':'Author attributes to nurse Marya Stebelska married Stupnicka an oral claim Karol Szajnocha born Wołoszcza, baptized Komarno; no original baptism verified.',
 'reported_nurse_death_year':'1876 (as told by author, unverified).'},
 [('fran','Franciszka B.'),('wil','Wilhelm'),('lud','Ludwik'),('xav','Ksawery'),('hen','Henryk'),('diamant','Józef Diamantstein'),('karol','Karola Szajnochy'),('nurse','Marya Stebelska, zamężna Stupnicka')],
 'Concluding installment. Explicit editorial note corrects the brothers’ finances and challenges earlier banknote allegation; do not reproduce speculation as fact. Estate division, death year, alleged birthplace and relatives remain reported claims, not original deed, baptism, burial, relationship or house records. No GPS inferred.'),
]
def ingest(c):
 for issue,edition,date,sha,psha,heading,raw,fields,mentions,note in ROWS:
  ref=f'Gazeta Samborska 1906 nr. {int(issue)} — Wołoszcza village chronicle'
  src=f'https://archive.org/download/jbc.bj.uj.edu.pl.DIGCZAS002003_1906_{issue}/DIGCZAS002003_1906_{issue}.pdf'
  landing=f'https://jbc.bj.uj.edu.pl/dlibra/doccontent?id={edition}'
  loc='Printed p. 1, lower three columns — '+heading
  sid,pg,rid,eid=[uid(issue+':'+k) for k in ('source','page','record','event')]
  c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,f'Gazeta Samborska, {date}, no. {int(issue)}, Wołoszcza — village in Sambor county',src,sha,'original','Latn','Jagiellonian Digital Library public-domain original printed newspaper scan, public Internet Archive mirror; full PDF MD5 and byte size verified against mirror metadata, SHA-256 independently calculated. Original JBC '+landing+'. Link only; no scan hosted.'))
  c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,loc,src+'#page=1',psha,'verified',1,'Original front-page lower three columns visually verified; continuous article, OCR columns interleaved.'))
  c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,loc,TYPE,heading+' | Selected original passage: '+raw,'Latn','qualified',note))
  c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,TYPE,date,date,'day','Gregorian','Wołoszcza','Voloshcha',None,rid))
  for k,v in {**fields,'date_semantics':'publication date of retrospective narrative; underlying event dates as reported','original_JBC_catalog_url':landing}.items():
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,'qualified' if k not in ('date_semantics','original_JBC_catalog_url') else 'clear',note))
  for key,literal in mentions:
   existing,lat,cyrl,context=PEOPLE[key];pid=existing or uid('person:'+key)
   if not existing:c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2027-01-01','provisional'))
   else:assert c.execute('select 1 from person where id=? and redirected_to is null',(pid,)).fetchone()
   oid=uid(issue+':'+key+':obs')
   c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,'reported_person',literal,'Latn',None,context))
   actual=c.execute('select person_id from observation where id=?',(oid,)).fetchone()[0]
   for n,sc,lang,kind,ver in [(literal,'Latn',None,'as_written','observed'),(lat,'Latn',None,'latin_alias','proposed'),(cyrl,'Cyrl','uk','canonical_ukrainian','proposed')]:
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,n,sc,lang,kind,ver,context))
   c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,'reported_person'))
 assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
  c.execute('pragma foreign_keys=ON');ingest(c)
