"""Apply explicit, evidence-reviewed identity decisions without deleting IDs or observations."""
import csv, sqlite3, uuid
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
    assert sum(x[2]=='child' for x in left+right)<=1, 'Conflicting birth observations'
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
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON')
        with (BASE/'reconciliations.tsv').open() as f:
            for r in csv.DictReader(f,delimiter='\t'):apply(c,r['canonical_uuid'],r['merged_uuid'],r['reason'])
        assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        assert not c.execute('PRAGMA foreign_key_check').fetchall()
        print('Reconciled redirects:',c.execute("SELECT count(*) FROM person WHERE status='redirected'").fetchone()[0])
