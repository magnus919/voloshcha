"""Index surviving original death-register rows against previously indexed archival copies.

The copy's published event and observation UUIDs remain stable. An original
row receives its own citation and an explicit parallel-entry link. Conflicts
are documentary readings, not identity aliases or duplicate life events.
"""
import csv
import sqlite3
from pathlib import Path
from ingest_deaths import SOURCE,uid
from ingest_later_deaths import uid as copy_uid
from ingest_births import person_name

BASE=Path(__file__).parent
PAGES={34:('6ad3e0c0fb17fe892c5ae68a836de8e636d92a4c10fdae12e6873ea896647338',26),33:('ba81b77263816ca48401636442a2441cf68b6e33e92e3d89bf88110ecf113658',25),32:('00eeabf5d84f601d9d64ae38e5ff54cf6efc4c8170a035141757fb313e9e44aa',23)}

def ingest(c,page):
    sha,expected=PAGES[page]
    pg=uid(f'page:{page}')
    src=c.execute('SELECT canonical_url FROM source WHERE id=?',(SOURCE,)).fetchone()
    assert src
    filename=BASE/'comparisons'/f'museum-2-18-deaths-p{page:02}.tsv'
    rows=list(csv.DictReader(filename.open(),delimiter='\t'))
    assert len(rows)==expected and len({r['row'] for r in rows})==expected
    c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,SOURCE,f'PDF page {page}',src[0]+f'#page={page}',sha,'transcribed',expected,'Original death register visually compared to previously indexed archival copy; separate source citations, existing event and identity UUIDs remain stable.'))
    for r in rows:
        rid=uid(f'{page}:{r["row"]}')
        target=copy_uid(f'{r["copy_image"]}:{r["copy_row"]}')
        match=c.execute("SELECT date_normalized,house_number_original FROM event WHERE event_type='death' AND source_record_id=?",(target,)).fetchone()
        assert match,(page,r['row'],target)
        if match[0]!=r['date_normalized'] or (match[1] or '').strip() != r['house'].strip():
            assert r['notes'],(page,r['row'],'source conflict requires note')
        keys=('date_literal','house','name_phrase','religion','sex','age','cause','locality_literal')
        tr=' | '.join(f'{k}: {r[k] or "[blank]"}' for k in keys)
        note=r['notes'] or None
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'death_parallel',tr,'Latn','qualified' if note else 'clear',note))
        for k in keys:
            v=r[k];norm=r['date_normalized'] if k=='date_literal' else {'M':'male','F':'female'}.get(v) if k=='sex' else None
            c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v or None,norm,'blank' if not v else 'qualified' if '[' in v else 'clear',None))
        c.execute('INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)',(rid,target,'parallel_register_entry','Original parish register matched to the earlier indexed archival copy. '+(note or 'No material disagreement identified in this review.')))
        # The original is legible where the earlier copy offered an overwritten
        # husband name. Add a separate source observation to the existing spouse
        # role and UUID. Do not infer which same-named Andreas is the husband.
        if page==32 and r['row']=='right row 1':
            deceased=c.execute("SELECT person_id FROM observation WHERE source_record_id=? AND role='deceased'",(target,)).fetchone()[0]
            spouse=c.execute("SELECT person_id FROM observation WHERE source_record_id=? AND role='spouse'",(target,)).fetchone()[0]
            eid=c.execute("SELECT id FROM event WHERE source_record_id=? AND event_type='death'",(target,)).fetchone()[0]
            oid=uid(rid+':observed-spouse')
            name='Andrei Necypor'
            c.execute("INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)",(oid,rid,spouse,'spouse',name,'Latn',None,'Original names her husband; copy overwrites his given name. No same-name identity merge.'))
            c.execute("INSERT OR IGNORE INTO event_participation VALUES(?,?,?)",(eid,oid,'spouse'))
            c.execute("INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)",(uid(oid+'as_written'),spouse,oid,name,'Latn',None,'as_written','observed',None))
            forms=person_name('Andreas','Necypor')
            for value,script,kind in [(forms[0],'Cyrl','canonical_ukrainian'),(forms[1],'Latn','latin_alias')]:
                c.execute("INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)",(uid(oid+kind),spouse,oid,value,script,'uk',kind,'proposed','Normalized from original observed spouse name.'))
            c.execute("INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)",(uid(rid+':spouse-of'),spouse,'spouse_of',deceased,eid,rid,'observed','Explicit uxor in original register.'))
    assert c.execute('SELECT count(*) FROM record WHERE page_id=?',(pg,)).fetchone()[0]==expected
    return expected

if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON')
        for page in sorted(PAGES):print(page,ingest(c,page))
        assert not c.execute('PRAGMA foreign_key_check').fetchall()
