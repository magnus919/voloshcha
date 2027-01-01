#!/usr/bin/env python3
"""Index source-verified medieval Voloshcha mentions, not inferred genealogy."""
import json, sqlite3, uuid
from pathlib import Path
BASE = Path(__file__).resolve().parent
DATA = BASE / 'transcriptions' / 'medieval-voloshcha.json'

def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'voloshcha-medieval:' + key))

def ingest(c):
    d = json.loads(DATA.read_text())
    for key, s in d['sources'].items():
        c.execute('INSERT OR IGNORE INTO source VALUES (?,?,?,?,?,?,?,?)', (uid('source:'+key),s['archive_ref'],s['title'],s['url'],s['sha'],s['edition'],'Latn',s['rights']))
        if s.get('update_existing_source'):
            prev=c.execute('SELECT artifact_sha256 FROM source WHERE id=?',(uid('source:'+key),)).fetchone()[0]
            assert prev in (None,s['sha']), (key,prev)
            c.execute('UPDATE source SET canonical_url=?,artifact_sha256=?,rights_note=? WHERE id=?',(s['url'],s['sha'],s['rights'],uid('source:'+key)))
    for r in d['records']:
        sk=r['source']; source=d['sources'][sk]; page=uid('page:'+sk+':'+r['page']); rid=uid('record:'+r['id']); eid=uid('event:'+r.get('event_id',r['id']))
        page_count=sum(q['source']==sk and q['page']==r['page'] for q in d['records'])
        c.execute('INSERT OR IGNORE INTO page VALUES (?,?,?,?,?,?,?,?)',(page,uid('source:'+sk),r['page'],r['url'],r.get('page_sha',source['sha']),'partial',page_count,'Selected Voloshcha-related clauses/entries only; other material on this page not yet indexed.'))
        if r.get('update_existing_page'):
            prev=c.execute('SELECT artifact_sha256 FROM page WHERE id=?',(page,)).fetchone()[0]
            assert prev in (None,r['page_sha']), (page,prev)
            c.execute('UPDATE page SET artifact_sha256=?,canonical_url=? WHERE id=?',(r['page_sha'],r['url'],page))
        c.execute('INSERT OR IGNORE INTO record VALUES (?,?,?,?,?,?,?,?)',(rid,page,r['row'],r['type'],r['text'],'Latn','qualified',r['notes']))
        if r.get('comparison_only'):
            if r.get('update_existing_page'):
                c.execute('UPDATE record SET exact_transcription=?,notes=? WHERE id=?',(r['text'],r['notes'],rid))
            original=uid('record:'+r['comparison_only'])
            rel=r.get('comparison_relationship','earlier_transcription_of' if r['type']=='charter_transcript' else 'parallel_register_entry')
            note=r.get('comparison_note','Later undated endorsement on reverse of same original parchment; contextual source, not an independent event.')
            c.execute('INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)',(rid,original,rel,note))
            c.execute('INSERT OR REPLACE INTO record_field VALUES(?,?,?,?,?,?)',(rid,r.get('date_reference_field','charter_date_reference'),r['date_literal'],r.get('date_reference_normalized',r['date']),'qualified',r['notes']))
            if not r['people']:
                continue
            existing=c.execute('SELECT id,date_normalized FROM event WHERE source_record_id=?',(original,)).fetchone()
            assert existing and existing[1]==r['date'],existing
            eid=existing[0]
        else:
            c.execute('INSERT OR IGNORE INTO event VALUES (?,?,?,?,?,?,?,?,?,?)',(eid,r['type'],r['date_literal'],r['date'],r.get('date_precision','day'),r.get('calendar','Julian (historical source date)'),r['locality'],'Voloshcha (document subject; event location in original)',None,rid))
            c.execute('UPDATE record SET exact_transcription=?,notes=? WHERE id=?',(r['text'],r['notes'],rid))
            if r.get('supersedes_primary'):
                old=uid('record:'+r['supersedes_primary'])
                existing=c.execute("SELECT source_record_id,date_normalized,event_type FROM event WHERE id=?",(eid,)).fetchone()
                assert existing and existing[0] in (old,rid) and existing[1:] == (r['date'],r['type']),existing
                c.execute("UPDATE event SET source_record_id=?,locality_original=? WHERE id=?",(rid,r['locality'],eid))
                c.execute("INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)",(old,rid,'certified_copy_of','1530 royal transumpt recites the 1443 charter; original 465 Perg. now verified. Same 1443 act, 1530 confirmation remains a distinct event.'))

            c.execute('UPDATE event SET date_original=?,date_normalized=?,calendar=? WHERE id=?',(r['date_literal'],r['date'],r.get('calendar','Julian (historical source date)'),eid))
            for field,literal,norm in [('date_as_recorded',r['date_literal'],r['date']),('locality_as_recorded',r['locality'],None),('scope','Selected relevant excerpt; not complete original document',None)]:
                c.execute('INSERT OR REPLACE INTO record_field VALUES (?,?,?,?,?,?)',(rid,field,literal,norm,'qualified',None))
        for k,literal in r.get('fields',{}).items():
            c.execute('INSERT OR REPLACE INTO record_field VALUES (?,?,?,?,?,?)',(rid,k,literal,None,'qualified',None))
        for k,url in r.get('related_url_fields',{}).items():
            c.execute('INSERT OR REPLACE INTO record_field VALUES (?,?,?,?,?,?)',(rid,k,url,url,'qualified',None))
        for person,role,original in r['people']:
            pid=uid('person:'+person); oid=uid('observation:'+r['id']+':'+person+':'+role)
            cy,latin=d['people'][person]
            c.execute('INSERT OR IGNORE INTO person VALUES (?,?,?,?)',(pid,'2026-12-30T02:19:00Z','provisional',None))
            c.execute('INSERT OR IGNORE INTO observation VALUES (?,?,?,?,?,?,?,?)',(oid,rid,pid,role,original,'Latn',None,'Named in the document in this capacity; not an assertion of residence or kinship.'))
            c.execute('INSERT OR IGNORE INTO event_participation VALUES (?,?,?)',(eid,oid,role))
            for kind,name,script,language,verified in [('as_written',original,'Latn','la','observed'),('canonical_ukrainian',cy,'Cyrl','uk','proposed'),('latin_alias',latin,'Latn',None,'proposed')]:
                n=uid('name:'+person+':'+kind+':'+name)
                c.execute('INSERT OR IGNORE INTO name_form VALUES (?,?,?,?,?,?,?,?,?)',(n,pid,oid,name,script,language,kind,verified,'Historical name form; normalized names are search aliases, not claims about ethnicity.'))
        for subject,predicate,obj,note in r.get('relationships',[]):
            a,b=uid('person:'+subject),uid('person:'+obj)
            c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES (?,?,?,?,?,?,?,?)',(uid('relationship:'+r['id']+':'+subject+':'+predicate+':'+obj),a,predicate,b,eid,rid,'observed',note))
    assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    assert not c.execute('PRAGMA foreign_key_check').fetchall()

if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON')
        ingest(c)
