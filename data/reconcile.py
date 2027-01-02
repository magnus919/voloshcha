"""Apply explicit, evidence-reviewed identity decisions without deleting IDs or observations."""
import csv, json, sqlite3, uuid
from pathlib import Path
BASE=Path(__file__).parent
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-identity:'+key))
def apply(c, canonical, merged, reason, decided_at='2026-12-28T19:08:00Z'):
    a=c.execute('SELECT status,redirected_to FROM person WHERE id=?',(canonical,)).fetchone()
    b=c.execute('SELECT status,redirected_to FROM person WHERE id=?',(merged,)).fetchone()
    assert a and b and canonical!=merged
    if b==('redirected',canonical):return
    assert a[1] is None and b[1] is None, 'Resolve canonical chain before deciding'
    left=c.execute('SELECT id,source_record_id,role FROM observation WHERE person_id=?',(canonical,)).fetchall()
    right=c.execute('SELECT id,source_record_id,role FROM observation WHERE person_id=?',(merged,)).fetchall()
    assert left and right
    shared={x[1] for x in left}&{x[1] for x in right}
    if shared:
        # The 1847 Podluski entry explicitly states that the maternal
        # grandfather officiated and his wife was a godparent. These three
        # reviewed observation pairs are narrowly scoped to this exact row.
        # No general same-record or same-name merge is authorized.
        clergy_record='28c8a300-9929-5ab0-bec5-4037da224c3d'
        reviewed={
            ('139dd548-f6b9-5db1-b0fc-d9cfa4fe7cf8','d12bbd1d-7f39-5c7e-8820-098db211dea7'):({'maternal_grandfather_reference'},{'baptizing_priest'}),
            ('139dd548-f6b9-5db1-b0fc-d9cfa4fe7cf8','c5a96a7f-bfad-5e5b-bfff-66e9aa59c3e0'):({'maternal_grandfather_reference','baptizing_priest'},{'sponsor_spouse_reference'}),
            ('00e09447-aba5-53e0-a92a-1ad3ea94a89c','09a029c8-6667-58fc-b515-bd941f402016'):({'maternal_grandmother_reference'},{'godmother'}),
        }
        roles=({x[2] for x in left if x[1]==clergy_record},{x[2] for x in right if x[1]==clergy_record})
        julianus_record='5f671bc9-8b7c-5e1c-8db7-d35366fe064e'
        julianus_roles=({x[2] for x in left if x[1]==julianus_record},{x[2] for x in right if x[1]==julianus_record})
        julianus_review=shared=={julianus_record} and (canonical,merged)==('44b59f11-2912-5698-a60f-12c32c3b14d0','26815e18-4905-5b9e-958e-96ceb00ec49e') and julianus_roles==({'maternal_grandfather_reference'},{'baptizing_priest'})
        paulina_record='4341bf58-8fa3-5be0-8615-4e2cbeba572a'
        paulina_roles=({x[2] for x in left if x[1]==paulina_record},{x[2] for x in right if x[1]==paulina_record})
        # The signed June18 note identifies the same named grandfather/priest,
        # separate from the March baptism. Only this exact observation pair.
        paulina_review=shared=={paulina_record} and (canonical,merged)==('05e8d0ad-903f-539a-a621-9d212fe8c473','60f26312-341b-5627-a45c-8321f0de854b') and paulina_roles==({'paternal_grandfather_reference'},{'supplemental_ceremony_officiant'})
        # 6360 has two explicit same-name dual-role attestations: sponsor also
        # witnesses the named father's acknowledgment. Only these exact pairs.
        ack_reviews={
            ('41e06b5a-4473-5b70-aaaa-7bc4b7122adc','d349808d-ad1b-5147-a9a7-329a968a4ed3'):{'a36f1ffd-dc22-5c4e-ac8a-d804a35e7eb6'},
            ('eff2b03c-2448-5755-8590-648dc5ab346b','17ec63b7-5708-5d9f-957f-050c3b794241'):{'dfaefe45-afc7-5bba-b072-d2f9f80184e7','03705518-fa8c-5bc8-9572-f1a8b3a58aa8'}
        }
        ack_roles=({x[2] for x in left if x[1] in shared},{x[2] for x in right if x[1] in shared})
        ack_review=ack_reviews.get((canonical,merged))==shared and ack_roles==({'godfather'},{'paternity_acknowledgment_witness'})
        assert (shared=={clergy_record} and reviewed.get((canonical,merged))==roles) or julianus_review or paulina_review or ack_review, 'Same-record distinct roles need explicit review'
    assert sum(x[2]=='deceased' for x in left+right)<=1, 'Conflicting deaths'
    births={x[1] for x in left+right if x[2]=='child'}
    if len(births)>1:
        # Only duplicate readings of a single physical entry may share a child
        # UUID. Distinct original birth entries remain protected.
        prior={a:b for a,b in c.execute("SELECT comparison_record_id,original_record_id FROM record_equivalence WHERE relationship='earlier_transcription_of'")}
        assert len({prior.get(r,r) for r in births})==1, 'Conflicting birth observations'
    for oid,rid,_ in right:
        decision=uid(oid+':'+canonical)
        c.execute('INSERT INTO identity_decision VALUES(?,?,?,?,?,?,NULL)',(decision,oid,canonical,'accepted',reason,decided_at))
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
