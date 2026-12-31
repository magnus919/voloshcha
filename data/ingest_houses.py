"""Create stable UUIDs for recorded house-number designations and observations.

Historical conscription/renumbering is not proof of a physical property.
Every new event creates a separate observation; provisional designation
groups are search buckets, not confirmed household or building identities.
"""
from pathlib import Path
import sqlite3, uuid, re
BASE=Path(__file__).resolve().parent
def uid(s): return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha:historical-house:'+s))
def ingest(c):
    # Schema update is idempotent. Never regenerate a stored designation ID.
    c.executescript((BASE.parent/'schema.sql').read_text())
    for eid,rid,raw,locality,original,date,event_type in c.execute("""SELECT id,source_record_id,house_number_original,locality_normalized,locality_original,date_normalized,event_type FROM event WHERE house_number_original IS NOT NULL ORDER BY id""").fetchall():
        scope=locality or original or 'Parish; locality not stated'
        # Keep numbering era explicitly unresolved until records prove its boundaries.
        # Decade buckets do not pretend to be actual historical numbering eras.
        era='Numbering era unresolved'
        for number in (v.strip() for v in re.split(';',raw) if v.strip()):
            if not number: continue
            fields=dict(c.execute("SELECT field_key,value_as_written FROM record_field WHERE record_id=? AND field_key IN ('groom_house','bride_house','groom_house_scope','bride_house_scope')",(rid,)))
            roles=[role for role in ('groom','bride') if fields.get(role+'_house')==number]
            role='_and_'.join(roles) if roles else 'unspecified'
            number_scope=scope
            if event_type=='marriage_banns' or (event_type=='marriage' and any(fields.get(r+'_house_scope') for r in roles)):
                scopes={fields.get(r+'_house_scope') for r in roles}
                scopes.discard(None);scopes.discard('')
                # A duplicated number in different villages is not a single house.
                # Retain the exact role-specific record fields rather than create
                # a misleading shared observation under the current schema.
                if len(scopes)>1:continue
                if scopes:number_scope=next(iter(scopes))
                if event_type=='marriage_banns':role='_and_'.join('prospective_'+r for r in roles) if roles else 'unspecified'
            existing=c.execute('SELECT designation_id FROM house_number_observation WHERE event_id=? AND number_literal=?',(eid,number)).fetchone()
            if existing:
                if role!='unspecified':c.execute('UPDATE house_number_observation SET role=? WHERE event_id=? AND number_literal=?',(role,eid,number))
                continue
            did=uid('designation:'+number_scope+'|'+era+'|'+number)
            c.execute('INSERT OR IGNORE INTO house_designation VALUES(?,?,?,?,?)',(did,number,number_scope,era,'provisional'))
            did=c.execute('SELECT id FROM house_designation WHERE number_literal=? AND locality_scope=? AND numbering_era=?',(number,number_scope,era)).fetchone()[0]
            oid=uid('observation:'+eid+'|'+number)
            c.execute('INSERT INTO house_number_observation VALUES(?,?,?,?,?,?,?)',(oid,did,eid,rid,number,original,role))
    # A parallel source can supply a distinct original house number for a
    # single event. Preserve the alternative as a source-specific observation.
    # Never overwrite the primary event number or imply buildings are identical.
    parallel=c.execute("""SELECT e.id, r.id, f.value_as_written,e.locality_normalized,e.locality_original
      FROM record_equivalence q JOIN record r ON r.id=q.comparison_record_id
      JOIN page p ON p.id=r.page_id JOIN source s ON s.id=p.source_id
      JOIN record_field f ON f.record_id=r.id AND f.field_key='house'
      JOIN event e ON e.source_record_id=q.original_record_id AND e.event_type='birth'
      WHERE q.relationship='parallel_register_entry' AND s.archive_ref='TsDIAL 201/4a/7873 — Voloshcha Roman Catholic births' AND f.value_as_written IS NOT NULL AND f.value_as_written<>'' AND f.value_as_written<>coalesce(e.house_number_original,'')""").fetchall()
    for eid,rid,number,locality,original in parallel:
        if not re.fullmatch(r'\d+',number):continue
        scope=locality or original or 'Parish; locality not stated';era='Numbering era unresolved'
        if c.execute('SELECT 1 FROM house_number_observation WHERE event_id=? AND number_literal=?',(eid,number)).fetchone():continue
        did=uid('designation:'+scope+'|'+era+'|'+number)
        c.execute('INSERT OR IGNORE INTO house_designation VALUES(?,?,?,?,?)',(did,number,scope,era,'provisional'))
        did=c.execute('SELECT id FROM house_designation WHERE number_literal=? AND locality_scope=? AND numbering_era=?',(number,scope,era)).fetchone()[0]
        oid=uid('observation:'+eid+'|'+number)
        c.execute('INSERT INTO house_number_observation VALUES(?,?,?,?,?,?,?)',(oid,did,eid,rid,number,original,'parallel_register_house'))
    assert not c.execute('PRAGMA foreign_key_check').fetchall()
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON')
        ingest(c)
        print('House-number designations:',c.execute('SELECT count(*) FROM house_designation').fetchone()[0])
        print('Number observations:',c.execute('SELECT count(*) FROM house_number_observation').fetchone()[0])
