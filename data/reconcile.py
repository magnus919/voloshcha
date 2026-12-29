"""Apply explicit, evidence-reviewed identity decisions without deleting IDs or observations."""
import csv, json, sqlite3, uuid
from pathlib import Path
BASE=Path(__file__).parent
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-identity:'+key))
def apply(c, canonical, merged, reason):
    a=c.execute('SELECT status,redirected_to FROM person WHERE id=?',(canonical,)).fetchone()
    b=c.execute('SELECT status,redirected_to FROM person WHERE id=?',(merged,)).fetchone()
    assert a and b and canonical!=merged
    if b==('redirected',canonical):return
    assert a[1] is None and b[1] is None, 'Resolve canonical chain before deciding'
    left=c.execute('SELECT id,source_record_id,role FROM observation WHERE person_id=?',(canonical,)).fetchall()
    right=c.execute('SELECT id,source_record_id,role FROM observation WHERE person_id=?',(merged,)).fetchall()
    assert left and right
    assert not ({x[1] for x in left}&{x[1] for x in right}), 'Same-record distinct roles need explicit review'
    assert sum(x[2]=='deceased' for x in left+right)<=1, 'Conflicting deaths'
    births={x[1] for x in left+right if x[2]=='child'}
    if len(births)>1:
        # Only duplicate readings of a single physical entry may share a child
        # UUID. Distinct original birth entries remain protected.
        prior={a:b for a,b in c.execute("SELECT comparison_record_id,original_record_id FROM record_equivalence WHERE relationship='earlier_transcription_of'")}
        assert len({prior.get(r,r) for r in births})==1, 'Conflicting birth observations'
    for oid,rid,_ in right:
        decision=uid(oid+':'+canonical)
        c.execute('INSERT INTO identity_decision VALUES(?,?,?,?,?,?,NULL)',(decision,oid,canonical,'accepted',reason,'2026-12-28T19:08:00Z'))
        for _,evidence,_ in left+right:
            c.execute('INSERT OR IGNORE INTO decision_evidence VALUES(?,?,?)',(decision,evidence,'supports'))
    c.execute('UPDATE observation SET person_id=? WHERE person_id=?',(canonical,merged))
    c.execute('UPDATE name_form SET person_id=? WHERE person_id=?',(canonical,merged))
    for col in ('subject_person_id','object_person_id'):
        c.execute(f'UPDATE relationship_assertion SET {col}=? WHERE {col}=?',(canonical,merged))
    c.execute("UPDATE person SET status='reconciled' WHERE id=?",(canonical,))
    c.execute("UPDATE person SET status='redirected',redirected_to=? WHERE id=?",(canonical,merged))
    assert not c.execute('SELECT 1 FROM relationship_assertion WHERE subject_person_id=object_person_id').fetchone(), 'Self relationship'
def attach_context(c):
    path=BASE/'reconciliation_context.tsv'
    if not path.exists():return
    for r in csv.DictReader(path.open(),delimiter='\t'):
        records=c.execute("""SELECT r.id FROM record r JOIN page p ON p.id=r.page_id JOIN source s ON s.id=p.source_id
            WHERE s.archive_ref=? AND p.locator=? AND r.row_locator=?""",(r['archive_ref'],r['page'],r['row'])).fetchall()
        assert len(records)==1, ("Unknown/ambiguous contextual source",r)
        decisions=c.execute("SELECT id FROM identity_decision WHERE reason=? AND disposition='accepted'",(r['reason'],)).fetchall()
        assert decisions, ("Contextual evidence without matching accepted decision",r)
        for (decision,) in decisions:
            c.execute("INSERT OR IGNORE INTO decision_evidence VALUES(?,?,?)",(decision,records[0][0],r['stance']))
def attach_superseded(c):
    """Retain withdrawn claims and evidence without redirecting their observations."""
    path=BASE/'superseded_identity_decisions.json'
    if not path.exists():return
    for batch in json.loads(path.read_text()):
        evidence=[]
        for ref in batch['new_evidence']:
            records=c.execute("""SELECT r.id FROM record r JOIN page p ON p.id=r.page_id JOIN source s ON s.id=p.source_id
                WHERE s.archive_ref=? AND p.locator=? AND r.row_locator=?""",(ref['archive_ref'],ref['page'],ref['row'])).fetchall()
            assert len(records)==1
            evidence.append((records[0][0],ref['stance']))
        for item in batch['decisions']:
            d=item['prior'];old=d['id'];new=uid(old+':withdrawal:'+batch['decided_at'])
            c.execute('INSERT OR IGNORE INTO identity_decision VALUES(?,?,?,?,?,?,?)',(old,d['source_observation_id'],d['candidate_person_id'],'superseded',d['reason'],d['decided_at'],d['supersedes_id']))
            c.execute("UPDATE identity_decision SET disposition='superseded' WHERE id=?",(old,))
            c.execute('INSERT OR IGNORE INTO identity_decision VALUES(?,?,?,?,?,?,?)',(new,d['source_observation_id'],d['candidate_person_id'],'rejected',batch['reason'],batch['decided_at'],old))
            for e in item['evidence']:
                c.execute('INSERT OR IGNORE INTO decision_evidence VALUES(?,?,?)',(old,e['record_id'],e['stance']))
            for record,stance in evidence:
                c.execute('INSERT OR IGNORE INTO decision_evidence VALUES(?,?,?)',(new,record,stance))
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON')
        with (BASE/'reconciliations.tsv').open() as f:
            for r in csv.DictReader(f,delimiter='\t'):apply(c,r['canonical_uuid'],r['merged_uuid'],r['reason'])
        attach_context(c)
        attach_superseded(c)
        assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        assert not c.execute('PRAGMA foreign_key_check').fetchall()
        print('Reconciled redirects:',c.execute("SELECT count(*) FROM person WHERE status='redirected'").fetchone()[0])
