"""Ingest visually reviewed museum 2-18 death pages; IDs stable per source row/role."""
import csv, sqlite3, uuid, sys
from pathlib import Path
from datetime import date
BASE=Path(__file__).parent
SOURCE='9312e4d5-848e-5c07-a3e2-9f2ef06cad57'
PAGE_HASHES={46: '4acf227cf157108b941ab7f8c708e8ee4f797217f6eddeba1e834f10e675f721', 47: 'cfd7dc4803681e6a3ad83d3b2494700993292685fbb50d64313efa2a9b20710b', 48: '203524a3da78cc19bc6cc7508b5fc81f6cf2f46de733ff1212a6b214a50dc609'}
PAGE_HASHES.update({49: '82f0fc80624cb17d599cfd575bbc725016ca4f26a8d1a36f6fe57e0bbf582576', 50: 'c120e2103527980488a321515aaee3b3ee691b7164279c22559d77ce6f83d33d', 51: '044bfbcbfa773939e5284279c48497fa305c13e98f513c04ba75c93a595ff589'})
PAGE_HASHES.update({52: '334ee20a5d1959743ffd0ee2fe48b6903a9122e95f5fcbce727af27c67f54511', 53: '0c74ecefe67569d9a4f6f2dd4b99d20d0393eb05a42b6fcd4df84a6fe72a630d', 54: 'fab2690435cc2dfa8198c02759c69edf9cca58c2c592d6eda7c10d5145d353d3'})
NONRECORD_PAGES={1: ('6df7fd4c5eb2d4d1bb724454c960eb6ef3ad87d901a53504304bbc569900d0a2', 'Front binding and handwritten volume label; no death entries.'), 2: ('92424553e5f15cb4734bed2880942b7bd30a8c8375c7d94c2cee340f43c0dbdc', 'Inside cover and printed Latin/Polish register instructions; no death entries.'), 3: ('0fa453d5f6466c76a382369922aeed159c592ead2883291440d99589b5a237b4', 'Continuation of printed instructions and blank parish statistical table; no death entries.'), 4: ('336606df3612603a7f63724f05e8bfee1563a6484feffcc7249fad340c00790a', 'Blank Latin parish statistical table; no death entries.'), 5: ('5d81d5d7882403dd7c256f38c21bb9599f8406ca185d30d41acbfcfe6892553b', 'Blank Polish parish statistical table; no death entries.'), 55: ('13ecf3b581c430d516466461725262cf1ed5c632106752765ac9378e516631b3', 'Back binding; no death entries.')}
def uid(key): return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-museum-2-18:'+key))
def ingest(c,filename,pageno):
    page=uid('page:'+str(pageno))
    with filename.open() as f: rows=list(csv.DictReader(f,delimiter='\t'))
    assert len({r['row'] for r in rows})==len(rows)
    src=c.execute('SELECT canonical_url,artifact_sha256 FROM source WHERE id=?',(SOURCE,)).fetchone()
    crosscheck={7:'1785 rows compared with TsDIAL 201/4a/953 image 4312.',8:'Final July–November 1788 rows compared with TsDIAL 201/4a/953 image 4313.',9:'Compared all overlapping entries with TsDIAL 201/4a/953 image 4313; no duplicate individuals created.',10:'1790 rows compared with certified copy TsDIAL 201/4a/953 images 4313–4314; retain discrepancies and crossed-out entry as uncertain.',11:'1790 rows compared with TsDIAL 201/4a/953 image 4314; dated 1791 entries have no copy comparison yet.'}
    note='Every visible death row transcribed; individual locality often unstated. '+crosscheck.get(pageno,'')+' Some readings qualified; identity reconciliation pending.'
    expected={20:26,31:22,45:14}.get(pageno,len(rows))
    status='partial' if len(rows)<expected else 'transcribed'
    if pageno==54: note='Final seven death entries through 22 May 1827; opposite inside cover has a later sealed certification of 48 leaves, Sambor, 3 March (year qualified), and modern handwritten note.'
    if status=='partial': note={20:'Partial page: first 9 rows dated 1799 captured; remaining 1800 rows deferred to next decade.',31:'Partial page: first five rows dated 1809 captured; remaining 1810 rows deferred to next decade.',45:'Nine original-only deaths in 1821; five earlier 1820 deaths indexed as original comparisons by the companion ingester.'}[pageno]
    c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(page,SOURCE,f'PDF page {pageno}',src[0]+f'#page={pageno}',PAGE_HASHES.get(pageno,src[1]),status,expected,note))
    if pageno in (20,31,45): c.execute('UPDATE page SET status=?,expected_rows=?,notes=? WHERE id=?',(status,expected,note,page))

    for r in rows:
        precision={4:'year',7:'month',10:'day'}[len(r['date'])]
        date.fromisoformat(r['date']+('-01-01' if precision=='year' else '-01' if precision=='month' else ''))
        rid=uid(f'{pageno}:{r["row"]}')
        eid=uid(rid+':death')
        combined=r['name']
        if r['related_name']: combined += ' | '+r['related_name']
        combined=r.get('name_phrase') or combined
        locality=r.get('locality') or None
        locality_normalized='Mainych' if locality and 'Maynicz' in locality else None
        religion=r.get('religion','Catholica')
        transcript=' | '.join([r['date_literal'],r['house'] or '[blank]',combined,religion or '[blank]',r['sex'],r['age'] or '[blank]',r['cause'] or '[blank]'])
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,page,r['row'],'death',transcript,'Latn',r['confidence'],r['notes'] or None))
        c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'death',r['date_literal'],r['date'],precision,'Gregorian (assumed)',locality,locality_normalized,r['house'] or None,rid))
        def person(role,name,cy,latin,age=None):
            pid=uid(rid+':person:'+role); oid=uid(rid+':observation:'+role)
            c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-28T00:00:00Z','provisional'))
            c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,name,'Latn',age,None))
            c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
            for n,script,kind,verification,language in [(name,'Latn','as_written','observed',None),(cy,'Cyrl','canonical_ukrainian','proposed','uk'),(latin,'Latn','latin_alias','proposed','uk')]:
                if n: c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+kind),pid,oid,n,script,language,kind,verification,'Normalization is proposed; original spelling retained.' if verification=='proposed' else None))
            return pid
        deceased=person('deceased',r['name'],r['cyrillic'],r['latin'],r['age'] or None)
        if r['related_name']:
            related=person(r['related_role'],r['related_name'],r['related_cyrillic'],r['related_latin'])
            c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':relation'),related,r['related_role']+'_of',deceased,eid,rid,'hypothesis' if r['confidence']=='uncertain' or ('implied' in r['notes'] or 'inferred' in r['notes']) else 'observed',r['notes'] or None))
        for key,val,norm in [('religion',religion,'Catholic (register column)' if religion else None),('sex',r['sex'],{'M':'male','F':'female'}[r['sex']]),('age',r['age'],None),('cause_of_death',r['cause'],None),('house_number',r['house'],None),('locality',locality,locality_normalized)]:
            c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,key,val or None,norm,'blank' if not val else ('uncertain' if '[' in val else 'clear'),None))
        comparison=None
        if pageno==7 and r['date'].startswith('1785'): comparison=('4312','1012463')
        if pageno==8 and r['date']>='1788-07-18': comparison=('4313','1012433')
        if pageno==9: comparison=('4313','1012433')
        if pageno==10: comparison=('4313','1012433') if r['row'] in ['left row 1','left row 2','left row 3'] else ('4314','1012528')
        if pageno==11 and r['date'].startswith('1790'): comparison=('4314','1012528')
        if comparison:
            c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'comparison_source','TsDIAL 201/4a/953, image '+comparison[0],'https://archium.tsdial.archives.gov.ua/file-viewer/138212#file-'+comparison[1],'clear','Historical duplicate copy; not independent corroboration.'))
    assert c.execute("SELECT count(*) FROM record WHERE page_id=? AND record_type='death'",(page,)).fetchone()[0]==len(rows)
    return len(rows)
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON')
        # Second visual review of already-published pilot page. Preserve all existing IDs.
        c.execute("UPDATE page SET status='transcribed',notes=? WHERE source_id=? AND locator='PDF page 6'",("All 11 visible death rows transcribed and compared with historical certified copy TsDIAL 201/4a/953, image 4312 (https://archium.tsdial.archives.gov.ua/file-viewer/138212#file-1012463). Copy combines Voloshcha and Mainicz; exact individual localities are not stated. Qualified spelling readings retained.",SOURCE))
        c.execute("INSERT OR IGNORE INTO record_field SELECT r.id,'comparison_source','TsDIAL 201/4a/953, image 4312','https://archium.tsdial.archives.gov.ua/file-viewer/138212#file-1012463','clear','Historical duplicate copy; not independent corroboration.' FROM record r JOIN page p ON r.page_id=p.id WHERE p.source_id=? AND p.locator='PDF page 6'",(SOURCE,))
        for n,(sha,note) in NONRECORD_PAGES.items():
            url=c.execute('SELECT canonical_url FROM source WHERE id=?',(SOURCE,)).fetchone()[0]
            c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(uid('page:'+str(n)),SOURCE,f'PDF page {n}',url+f'#page={n}',sha,'non_record',0,note))
        for filename in sorted((BASE/'batches').glob('2-18-p*.tsv')):
            print(filename.name,ingest(c,filename,int(filename.stem.split('-p')[-1])))
        assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        assert not c.execute('PRAGMA foreign_key_check').fetchall()
