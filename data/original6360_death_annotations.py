"""Reviewed dated annotations on original birth pages already indexed as comparisons."""
import csv
from pathlib import Path
BASE=Path(__file__).parent

def load_annotations():
    path=BASE/'original6360_death_annotation_map.tsv'
    with path.open() as f:return {(int(r['image']),r['row']):r for r in csv.DictReader(f,delimiter='\t')}

def add(c,r,img,pg,rid,link,uid,target,annotation):
    if not annotation:return
    a=annotation;date=a['death_date'];literal=a['death_literal'];assert r['birth_normalized']<=date<='1906-12-31'
    assert literal in r['notes'],(img,r['row'],literal)
    aid=uid(rid+':death_annotation');etype='death_parallel' if a['matched_death_event'] else 'death_annotation'
    note=a['notes'];row=r['row']+' death annotation'
    script='Zyyy' if any('\u0400'<=ch<='\u04ff' for ch in literal) else 'Latn'
    raw=f'{r["child"]}; {literal}'
    c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(aid,pg,row,etype,raw,script,'qualified' if 'unresolved' in note or 'whereas' in note else 'clear',note))
    for k,v,n in [('date_literal',literal,date),('child',r['child'],None),('birth_record_reference',r['row'],rid)]:
        c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(aid,k,v,n,'clear',None))
    kids=c.execute("SELECT DISTINCT person_id FROM observation WHERE source_record_id=? AND role='child'",(target,)).fetchall();assert len(kids)==1
    pid=kids[0][0]
    if a['matched_death_event']:
        eid=a['matched_death_event'];old=c.execute("SELECT source_record_id,date_normalized FROM event WHERE id=? AND event_type='death'",(eid,)).fetchone();assert old and old[1]==date,(img,row,eid,old)
        c.execute('INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)',(aid,old[0],'parallel_register_entry',note))
        c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(old[0],f'original_birth_death_annotation_{img}_{r["row"].replace(" ","_")}',literal,date,'clear',note+' '+link))
    else:
        eid=uid(aid+':death')
        c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'death',literal,date,'day','Gregorian (assumed)',None,None,None,aid))
        oid=uid(aid+':deceased');c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,aid,pid,'deceased',r['child'],'Latn',None,note));c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,'deceased'))
