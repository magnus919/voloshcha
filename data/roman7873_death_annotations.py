"""Dated death notes from original Roman Catholic births, with separate source evidence."""
import json
from pathlib import Path
BASE=Path(__file__).resolve().parent
def load_annotations():
    p=BASE/'transcriptions/tsdial-201-4a-7873-death-annotations.json'
    return json.loads(p.read_text())
def ingest(c,d,uid,url):
    entries={(x['image'],x['row']):x for x in d['entries']}
    for a in load_annotations():
        img,row=a['image'],a['row'];r=entries[img,row];date=a['date'];literal=a['literal']
        assert r['birth_date']<=date<='1906-12-31' and literal==r['death_annotation_literal']
        rid=uid(str(img)+':'+row);pg=uid('page:'+str(img));aid=uid(rid+':death_annotation')
        target=r.get('parallel_original_record_id') or rid
        child=c.execute("SELECT DISTINCT person_id FROM observation WHERE source_record_id=? AND role='child'",(target,)).fetchall();assert len(child)==1,(img,row,child)
        note=a['notes'];kind='death_parallel' if a.get('matched_event') else 'death_annotation'
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(aid,pg,row+' death annotation',kind,r['child']+'; '+literal,'Latn','qualified' if a.get('matched_event') else 'clear',note))
        for k,v,n in [('date_literal',literal,date),('child',r['child'],None),('birth_record_reference',row,rid)]:
            c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(aid,k,v,n,'clear',note if k=='date_literal' else None))
        if a.get('matched_event'):
            eid=a['matched_event'];existing=c.execute("SELECT source_record_id,date_normalized FROM event WHERE id=? AND event_type='death'",(eid,)).fetchone();assert existing and existing[1]==a['matched_date'],existing
            c.execute('INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)',(aid,existing[0],'parallel_register_entry',note))
            c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(existing[0],f'roman_birth_death_annotation_{img}_{row.replace(" ","_")}',literal,date,'qualified',note+' '+url+'#file-'+d['pages'][str(img)]['anchor']))
        else:
            eid=uid(aid+':death');oid=uid(aid+':deceased')
            c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'death',literal,date,'day','Gregorian (assumed)',None,None,None,aid))
            c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,aid,child[0][0],'deceased',r['child'],'Latn',None,note))
            c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,'deceased'))
