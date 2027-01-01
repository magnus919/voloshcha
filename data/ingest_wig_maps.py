"""Source-only historical cartographic evidence; no house identities or coordinates inferred."""
import sqlite3, uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(key): return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-wig-map:'+key))
MAPS=[
 ('1879','K.u.K. Spezialkarte 1:75,000 Zone 7 Col. XXIX — 1879','K.u.K. Militärgeographisches Institut, RUDKI und KOMARNO, Zone 7 Col. XXIX, Spezialkarte der österreichisch-ungarischen Monarchie, 1879',
 'http://maps.mapywig.org/m/K.u.K._maps/series/075K/400dpi/ZONE_7_COL_XXIX_RUDKI_und_KOMARNO_1879_400dpi.jpg',
 '1b78c22289c137e11e10cec2cdc0b5da085bdfd0d2ecf5e2fe491580c6501679',
 'Wołoszcza — northern 1879 sheet','Wołoszcza | Las Wołoszcza | Rudcze | Majnicz | J.H.',
 'Original edition marks Voloshcha on the southern sheet edge, with mapped building blocks, roads, cross symbols, adjacent forest and wetlands. Abbreviations and individual symbols require the contemporary map key. The print year is not necessarily the survey date; no numbered houses, owners or building continuity established.',
 {'map_scale':'1:75000','print_year':'1879','sheet':'Zone 7 Col. XXIX','southern_neatline_latitude':'49°30′ N','longitude_reference':'Ferro'}),
 ('1880','K.u.K. Spezialkarte 1:75,000 Zone 8 Col. XXIX — 1880','K.u.K. Militärgeographisches Institut, DROHOBYCZ, Zone 8 Col. XXIX, Spezialkarte der österreichisch-ungarischen Monarchie, 1880',
 'http://maps.mapywig.org/m/K.u.K._maps/series/075K/400dpi/ZONE_8_COL_XXIX_DROHOBYCZ_1880_400dpi.jpg',
 '6a250048caa8c2bae72ae52c0744319cf4f014d28e7695261ef601f928865b17',
 'Wołoszcza and Zady — southern 1880 sheet','zu Wołoszcza | Zady | Moczary | BYSTRZYCA Fl. | Tynów | Hruszów',
 'The adjacent southern sheet marks the southern continuation of Voloshcha and the separate mapped cluster Zady, with buildings and roads crossing the Bystrzyca to Tynów. Different edition date does not establish actual construction dates or differences in recorded buildings. No house numbers, count or ownership shown. Pink annotations have unverified origin.',
 {'map_scale':'1:75000','print_year':'1880','sheet':'Zone 8 Col. XXIX','northern_neatline_latitude':'49°30′ N','longitude_reference':'Ferro'}),
 ('1933','WIG 1:25,000 P50-S37-H — 1933','Polish Military Geographical Institute, detailed topographic map P50-S37-H, 1933 print, Library of Congress G6520 s25 .P6',
 'http://maps.mapywig.org/m/WIG_maps/series/025K/P50-S37-H_1933_LoC_G6520_s25_.P6.jpg',
 '939ae0682568e84a97b28c1b18a629233443c32b4f4b0a5c2691642a392b803f',
 'Wołoszcza — northern detailed sheet','Wołoszcza | Folw. Podgarbie | Las Wołoszcza | Nowka Długa | Podkopanka | Rudcze',
 'The detailed map depicts roads, building footprints, church and cemetery symbols, estate and field names. The print year is not necessarily the survey year. It is not a numbered-house cadastre and establishes neither individual house identities nor surviving modern structures.',
 {'map_scale':'1:25000','print_year':'1933','sheet_extent':'23°30′–23°40′ E; 49°30′–49°35′ N'}),
 ('1934','WIG 1:100,000 P51 S37 DROHOBYCZ — 1934','Polish Military Geographical Institute, Mapa taktyczna Polski PAS51 SŁUP37 DROHOBYCZ, Warsaw 1934, National Library ZZK S-2 638 A',
 'http://maps.mapywig.org/m/WIG_maps/series/100K/P51_S37_DROHOBYCZ_1934_nn4Xm6X_BN_Sygn.ZZK_S-2_638_A.jpg',
 '18c62c35b7bf4f79f9b3da470b56ef3d434821db4fb191aaeb13136c6c37f052',
 'Wołoszcza and Zady — southern tactical sheet','Wołoszcza | Zady | Bystrzyca',
 'The map shows the southern continuation of Voloshcha, the distinct mapped cluster Zady, the road toward Tynów over the Bystrzyca and wetlands. The adjacent undated detailed sheet P51-S37-B shows additional footprints. Neither supplies numbered-house identities. The 1934 print was compiled in 1933–34 from detailed maps checked in 1932.',
 {'map_scale':'1:100000','print_year':'1934','underlying_map_check_year':'1932','undated_detailed_sheet_catalog':'https://igrek.amzp.pl/details.php?id=11802515','undated_detailed_sheet_sha256':'4421b20743162b8246c07c111a53b6781ffeff3e9af6cd7414bab3c21ce37e4f'}),
 ('1935','WIG 1:100,000 P50 S37 RUDKI — 1935','Polish Military Geographical Institute, Mapa taktyczna Polski PAS50 SŁUP37 RUDKI, Warsaw 1935, National Library ZZK S-251 A',
 'http://maps.mapywig.org/m/WIG_maps/series/100K/P50_S37_RUDKI_1935_nnRR45n_BN_Sygn.ZZK_S-251_A.jpg',
 '0738f021d467e7d398c1fb2f235cf8daba9619e3b9fdbffd32938fd1960d24ea',
 'Wołoszcza — printed settlement count','Wołoszcza | 459',
 'The original 1937 WIG map key (printed p. 9, PDF p. 6) confirms that numbers below settlement names at 1:100,000 indicate the number of houses. The 1935 sheet marks Wołoszcza with 459. This is a cartographic aggregate, not a population, highest house number, or count of individually identified numbered houses. Its underlying count date and whether Zady is included are unspecified. The map margin references detailed maps checked in 1933.',
 {'map_scale':'1:100000','print_year':'1935','underlying_map_check_year':'1933','mapped_settlement_house_count':'459','count_reference_date':'not specified','Zady_count_inclusion':'not specified','official_map_key':'https://zbrojownia.cbw.wp.mil.pl/Content/309/download#page=6','map_key_sha256':'03c7d212c35ae1abe7fc44152e6b41248127a3b5a054379bbf3982b40b4ee6a6'})
]
def ingest(c):
    typ='historical_topographic_map'
    for year,ref,title,url,sha,row,raw,note,fields in MAPS:
        sid,pg,rid,eid=[uid(year+':'+k) for k in ('source','page','record','event')]
        c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,url,sha,'original','Latn','Original printed historical map scan visually verified; no scans hosted here.'))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,row,url,sha,'verified',1,'Only settlement-level cartographic evidence, no identified households.'))
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,row,typ,raw,'Latn','clear',note))
        c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,typ,year,year,'year','Gregorian','Wołoszcza','Voloshcha',None,rid))
        for k,v in fields.items(): c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,'clear',None))
    assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON');ingest(c)
