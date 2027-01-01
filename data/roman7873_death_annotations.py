"""Dated death notes from original Roman Catholic births, with separate source evidence."""
import json
from datetime import date as calendar_date
from pathlib import Path
BASE=Path(__file__).resolve().parent
def load_annotations():
    p=BASE/'transcriptions/tsdial-201-4a-7873-death-annotations.json'
    return json.loads(p.read_text())
def ingest(c,d,uid,url):
    entries={(x['image'],x['row']):x for x in d['entries']}
    for a in load_annotations():
        img,row=a['image'],a['row'];r=entries[img,row];date=a['date'];literal=a['literal']
        precision={4:'year',7:'month',10:'day'}[len(date)]
        calendar_date.fromisoformat(date+{'year':'-01-01','month':'-01','day':''}[precision])
        assert r['birth_date'][:len(date)]<=date<='1906-12-31' and literal==r['death_annotation_literal']
        reading=a.get('reading',literal)
        rid=uid(str(img)+':'+row);pg=uid('page:'+str(img));aid=uid(rid+':death_annotation')
        target=r.get('parallel_original_record_id') or rid
        child=c.execute("SELECT DISTINCT person_id FROM observation WHERE source_record_id=? AND role='child'",(target,)).fetchall();assert len(child)==1,(img,row,child)
        note=a['notes'];kind='death_parallel' if a.get('matched_event') else 'death_annotation'
        reviewed='reading' in a
        if reviewed:
            # Correct the searchable birth-source field without treating the preliminary reading as evidence.
            c.execute("UPDATE record_field SET value_as_written=?,value_normalized=?,verification='qualified',notes=? WHERE record_id=? AND field_key='death_annotation_literal'",(reading,date,note,rid))
            c.execute("UPDATE record SET exact_transcription=replace(exact_transcription,?,?),notes=? WHERE id=?",('death_annotation_literal: '+literal,'death_annotation_literal: '+reading,r.get('notes','')+' '+note,rid))
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(aid,pg,row+' death annotation',kind,r['child']+'; '+reading,'Latn','qualified' if a.get('matched_event') or reviewed else 'clear',note))
        for k,v,n in [('date_literal',reading,date),('child',r['child'],None),('birth_record_reference',row,rid)]:
            c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(aid,k,v,n,'qualified' if reviewed and k=='date_literal' else 'clear',note if k=='date_literal' else None))
        if reviewed and reading!=literal:
            c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(aid,'earlier_qualified_transcription',literal,None,'uncertain','Older reading, superseded by original-image reinspection.'))
        if a.get('matched_event'):
            eid=a['matched_event'];existing=c.execute("SELECT source_record_id,date_normalized FROM event WHERE id=? AND event_type='death'",(eid,)).fetchone()
            # An independently reviewed full death register can supersede the
            # date/source of the matched event while retaining this marginal
            # reading and its original comparison relationship. On replay
            # verify the exact documented re-point, rather than creating a
            # redundant field on the new primary or reverting its date.
            if eid=='9c62a0b6-6e79-57e1-ba82-74b55ce25477' and existing==('39053004-eb82-5930-8a98-dd6b2f6b16b1','1888-11-08'):
                assert (img,row,aid)==(145,'rotated loose leaf row 1','b42340b4-be10-5bc9-94ab-cdcc83b14a6f')
                assert c.execute('SELECT original_record_id,relationship FROM record_equivalence WHERE comparison_record_id=?',(aid,)).fetchone()==(existing[0],'parallel_register_entry')
                assert c.execute("SELECT value_normalized FROM record_field WHERE record_id='0fbd19bd-0b1c-5734-ad82-bb50884cd8ec' AND field_key='roman_birth_death_annotation_145_rotated_loose_leaf_row_1'").fetchone()==(date,)
            else:
                assert existing and existing[1]==a['matched_date'],existing
                c.execute('INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)',(aid,existing[0],'parallel_register_entry',note))
                c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(existing[0],f'roman_birth_death_annotation_{img}_{row.replace(" ","_")}',literal,date,'qualified',note+' '+url+'#file-'+d['pages'][str(img)]['anchor']))
        else:
            eid=uid(aid+':death');oid=uid(aid+':deceased')
            c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'death',reading,date,precision,'Gregorian (assumed)',None,None,None,aid))
            c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,aid,child[0][0],'deceased',r['child'],'Latn',None,note))
            c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,'deceased'))

    # The 1903 date initially proposed for this child was a misreading of a post-cutoff annotation.
    # A replay starts with the previous published SQL, so explicitly remove the obsolete public field.
    rid=uid('166:left row 3')
    c.execute("DELETE FROM record_field WHERE record_id=? AND field_key='death_annotation_literal'",(rid,))
    c.execute("UPDATE record SET exact_transcription=replace(exact_transcription,' | death_annotation_literal: + 9/3 1903 [qualified]',''),notes=? WHERE id=?",(entries[(166,'left row 3')]['notes'],rid))
    # Preserve unresolved readings and annotate the actual limitation, not a fabricated date.
    for img,row,note in [
        (120,'right row 4','Year remains uncertain on reinspection, no normalized death date.'),
        (121,'left row 1','Day and year visible but month uncertain; no normalized full date.'),
        (144,'left row 1','Annotation names Stryj, outside Voloshcha; retained as an original birth-source field only.'),
        (149,'right row 6','Reinspection suggests +5/5 891, but baptism is recorded on May 6. Earlier qualified +6/5 reading retained; chronology conflict prevents a normalized death event.'),
        (169,'right row 6','Last year digit is uncertain, potentially after publication cutoff; no normalized death date.'),
        (171,'left row 5','Reinspection confirms 10 April 1905, before recorded May birth. Conflicting annotation retained without normalized death event.'),
    ]:
        c.execute("UPDATE record_field SET notes=?,verification='uncertain' WHERE record_id=? AND field_key='death_annotation_literal'",(note,uid(str(img)+':'+row)))
