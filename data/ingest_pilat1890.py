"""Original 1890 landholding register, facing pages 236–237."""
import sqlite3, uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(key): return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-pilat1890:'+key))
def ingest(c):
    sid=uid('source')
    url='https://sbc.org.pl/Content/3066/PDF/3066.pdf'
    title='Tadeusz Pilat, Skorowidz dóbr tabularnych w Galicyi z Wielkiem Ks. Krakowskiem. Na podstawie najnowszych materyałów urzędowych (Lwów: nakładem autora; drukarnia Wł. Łozińskiego, 1890)'
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,'1890 Pilat landholding register — Wołoszcza',title,url,'edc81bed2b62b722cae5696a5ff52de90aca08b30d8d8de5a7a737bcbfe4a165','original','Latn','Original public Silesian Digital Library scan. Title verified at PDF page 17; facing printed pp. 236–237.'))
    for number,printed,hash_ in [(256,236,'838fff6d560b171dd0ec38187e1379a61d0565cf7017963a84f6f676c2caf4da'),(257,237,'9ae5bcdadfa7c426e6d61d5a0baac60a4d46607a56498a509ee495041e1e75ec')]:
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:'+str(number)),sid,f'Printed p. {printed}; PDF page {number}',url+f'#page={number}',hash_,'verified',1,'Original row and column headers visually verified; facing pages are continuations of the same estate row.'))
    def row(key,pdf,raw,note,fields):
        rid=uid(key+':record');eid=uid(key+':event')
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,uid('page:'+str(pdf)),'Wołoszcza — '+key,'estate_directory',raw,'Latn','clear',note))
        c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'estate_directory','1890','1890','year','Gregorian','Wołoszcza','Voloshcha (registered estate)',None,rid))
        for k,v in fields.items(): c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,str(v),str(v),'clear',None))
        return rid,eid
    r,e=row('registered owner',256,'Wołoszcza | Katarzyna br. Brückmann | Łąka 9.5 | Dobrowlany 9.2 | ł. i gr. loco | Sambor * | Łąka',
      'The 1890 landholding directory identifies Baroness Katarzyna Brückmann as registered holder of the Wołoszcza estate. The official electoral list of 28 August 1872 independently names Baroness Katarzyna Brückmann as a large-landholding voter for the same estate. The contemporary school records name Józef Diamantstein; differences in date, scope or ownership arrangements remain unresolved. No transfer date, family relationship, or exact parcel boundaries are inferred. The asterisk marks the tax-office location. The facing page contains estate land use and tax figures.',
      {'registered_owner_as_written':'Katarzyna br. Brückmann','scope':'registered estate, not necessarily the municipality','post_office':'Łąka','post_distance_km':'9.5','telegraph_office':'Dobrowlany','telegraph_distance_km':'9.2','parishes_as_written':'ł. i gr. loco','tax_office':'Sambor','judicial_district':'Łąka','continuation_citation':url+'#page=257'})
    pid='d9a7b2eb-8edc-529e-b2a4-66430135ec16';oid=uid('owner:obs')
    assert c.execute('SELECT 1 FROM person WHERE id=?',(pid,)).fetchone()
    context='Same exact given name, surname, baroness title and specific estate as 1872 official electoral list. Strong contextual identity; no kinship inferred.'
    c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,r,pid,'estate_holder','Katarzyna br. Brückmann','Latn',None,context))
    actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
    c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid('owner:as-written'),actual,oid,'Katarzyna br. Brückmann','Latn','pl','as_written','observed',context))
    c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(e,oid,'estate_holder'))
    row('land use and taxation',257,'Sambor | [no mortgage-list number printed] | karczmy 2 | gorzelnie . | browary . | młyny . | tartaki . | cegielnie . | ilość folw. 1 | role 78 morg. 1361 sążni | łąki 1456 morg. 117 sążni | ogrody . morg. 458 sążni | pastwiska 17 morg. 100 sążni | lasy 30 morg. 1184 sążni | stawy/moczary . | nieużytki . | parcele budowlane . | ogółem 1583 morg. 20 sążni | podatek gruntowy 241 zł. 41 ct | domowy 13 zł. 60 ct',
      'The facing continuation row corresponds to Wołoszcza on printed p. 236, between the rows for Mościska and Podhajce. The columns count two taverns and one folwark, or manorial farm. Area subtotals add exactly to the printed total at 1,600 square fathoms per morg. No individual house numbers, coordinates or parcel geometry are in this row. Dots and blank mortgage-list number are preserved rather than assigned numerical values. The publication year is 1890; the underlying reference date is not printed on this row.',
      {'scope':'registered estate, not necessarily the municipality','owner_row_citation':url+'#page=256','court':'Sambor','taverns':2,'manorial_farms':1,'distilleries_literal':'.','breweries_literal':'.','mills_literal':'.','sawmills_literal':'.','brickworks_literal':'.','arable_morg':78,'arable_square_fathoms':1361,'meadow_morg':1456,'meadow_square_fathoms':117,'garden_morg_literal':'.','garden_square_fathoms':458,'pasture_morg':17,'pasture_square_fathoms':100,'forest_morg':30,'forest_square_fathoms':1184,'ponds_marshes_literal':'.','wasteland_literal':'.','building_parcels_literal':'.','area_total_morg':1583,'area_total_square_fathoms':20,'land_tax_zloty':241,'land_tax_cents':41,'building_tax_zloty':13,'building_tax_cents':60})
    assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON');ingest(c)
