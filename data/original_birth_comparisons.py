"""Original register rows independently corroborate existing certified birth events.
The canonical (already published) event UUID is retained. Literal discrepancies
are evidence, not a reason to invent a second child. No scans are redistributed.
"""
import csv,sqlite3
from pathlib import Path
BASE=Path(__file__).parent
REF='TsDIAL 201/4a/956 — Voloshcha births 1888–1899'

def load_mapping(path=None):
    path=path or BASE/'original_birth_comparison_map.tsv'
    if not path.exists(): return {}
    with path.open() as f:
        return {(int(r['image']),r['row']):r for r in csv.DictReader(f,delimiter='\t')}

def compare(c,r,img,pg,rid,link,uid,person_name,mapping,*,copy_uid=None,source_archive="TsDIAL 201/4a/7709"):
    copy_uid=copy_uid or uid
    m=mapping[(img,r['row'])]
    assert (r['birth_normalized'][:4],r['serial_number'],r['child'])==(m['year'],m['serial'],m['child'])
    target=copy_uid(f'956:{m["copy_image"]}:{m["copy_row"]}')
    old=c.execute('''SELECT r.id FROM record r JOIN page p ON p.id=r.page_id JOIN source s ON s.id=p.source_id WHERE r.id=? AND s.archive_ref=?''',(target,REF)).fetchone();assert old,(img,r['row'],target)
    fields=dict(c.execute('SELECT field_key,value_as_written FROM record_field WHERE record_id=?',(target,)))
    sex_exception=(source_archive=='TsDIAL 201/4a/6360' and (img,r['row'],r['serial_number'],r['child'],fields['sex'],r['sex'])==(8968,'right row 4','59','Pelagia','M','F'))
    assert fields['serial_number']==r['serial_number'] and fields['child']==m.get('copy_child',r['child']) and (source_archive!='TsDIAL 201/4a/6360' or fields['sex']==r['sex'] or sex_exception)
    event=c.execute("SELECT id,date_normalized,house_number_original FROM event WHERE source_record_id=? AND event_type='birth'",(target,)).fetchone();assert event
    eid,copydate,copyhouse=event
    assert copydate[:4]==m['year']
    # Independently reviewed archival row mapping, including explicit date/house variation.
    assert (copydate!=r['birth_normalized'])==(m['allow_date_difference']=='yes'),(img,r['row'],copydate,r['birth_normalized'])
    assert ((copyhouse or '')!=r['house'])==(m['allow_house_difference']=='yes'),(img,r['row'],copyhouse,r['house'])
    keys=[k for k in r if k not in {'image','row','notes','birth_normalized','baptism_normalized'}]
    tr=' | '.join(f'{k}: {r[k] or "[blank]"}' for k in keys)
    note='Original register row matched to previously indexed certified copy; annual serial and child independently reviewed. '+r['notes']
    c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,r['row'],'birth_parallel',tr,'Latn','qualified',note))
    for k in keys:
        norm=r['birth_normalized'] if k=='birth_literal' else r['baptism_normalized'] if k=='baptism_literal' else None
        v=r[k] or None
        c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,norm,'blank' if not v else 'qualified' if '[?' in v else 'clear',None))
    c.execute('INSERT OR IGNORE INTO record_equivalence VALUES(?,?,?,?)',(rid,target,'parallel_register_entry',note))
    # Original evidence is discoverable from the earlier stable event's sources.
    k='original_register_'+str(img)+'_'+r['row'].replace(' ','_')
    c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(target,k,f'{source_archive}; Image {img}; {r["row"]}',link,'qualified',note+' | '+tr))
    for field,original,copy in [('birth_date',r['birth_normalized'],copydate),('house',r['house'],copyhouse or '')]:
        if original!=copy:
            c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(target,'original_'+field,original,original,'qualified',f'Original register records {original}; certified copy records {copy}. Both source claims retained. {link}'))
    if sex_exception:
        msg='Original p285 serial 59 marks puella (F), certified copy p285 marks puer (M). Same name, dates, house 31 and named parents; original preferred but both literal claims retained.'
        c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(target,'original_sex','F','F','qualified',msg+' '+link))
        c.execute('UPDATE record_field SET verification=?,notes=? WHERE record_id=? AND field_key=?',('qualified',msg,target,'sex'))
    if r['house'] and r['house']!=copyhouse:
        # Preserve independent house-number claim without overwriting copy/event or pretending building continuity.
        from ingest_houses import uid as huid
        number=r['house'];scope='Voloshcha';era='Numbering era unresolved';did=huid('designation:'+scope+'|'+era+'|'+number)
        c.execute('INSERT OR IGNORE INTO house_designation VALUES(?,?,?,?,?)',(did,number,scope,era,'provisional'))
        did=c.execute('SELECT id FROM house_designation WHERE number_literal=? AND locality_scope=? AND numbering_era=?',(number,scope,era)).fetchone()[0]
        c.execute('INSERT OR IGNORE INTO house_number_observation VALUES(?,?,?,?,?,?,?)',(huid('observation:'+eid+'|'+number),did,eid,rid,number,r['locality_literal'],'original_register_house'))
    if source_archive=='TsDIAL 201/4a/6360':
        # Preserve later conscription-number annotations without asserting a move or building identity.
        c.execute('UPDATE record SET notes=? WHERE id=?',(note,rid))
        c.execute('UPDATE record_field SET notes=? WHERE record_id=? AND field_key=?',(note+' | '+tr,target,k))
        alternate={(8949,'right row 5'):'10',(8950,'left row 1'):'380',(8951,'right row 4'):'315',(8968,'left row 3'):'163'}.get((img,r['row']))
        if alternate:
            from ingest_houses import uid as huid
            scope='Voloshcha';era='Numbering era unresolved';did=huid('designation:'+scope+'|'+era+'|'+alternate)
            c.execute('INSERT OR IGNORE INTO house_designation VALUES(?,?,?,?,?)',(did,alternate,scope,era,'provisional'))
            did=c.execute('SELECT id FROM house_designation WHERE number_literal=? AND locality_scope=? AND numbering_era=?',(alternate,scope,era)).fetchone()[0]
            c.execute('INSERT OR IGNORE INTO house_number_observation VALUES(?,?,?,?,?,?,?)',(huid('observation:'+eid+'|'+alternate),did,eid,rid,alternate,scope,'later_source_house_annotation'))
            c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'later_house_annotation',alternate,alternate,'qualified','Later pencil/strikeout annotation; no inferred move or building continuity.'))
    # Only add an explicitly named midwife where the certified copy omits that role.
    # Existing differing names remain as literal competing source evidence rather
    # than being silently treated as the same person or two actual midwives.
    raw=r.get('midwife')
    if raw and r.get('midwife_role_evidence')=='explicit' and not fields.get('midwife'):
        role='midwife';pid=uid(rid+':comparison-midwife');oid=uid(rid+':comparison-midwife-observation')
        c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-30T00:00:00Z','provisional'))
        c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,raw,'Latn',None,'Original register explicitly names a midwife omitted in the certified copy.'))
        actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
        c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
        c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+'as_written'),actual,oid,raw,'Latn',None,'as_written','observed',None))
        parts=raw.split();norm=person_name(raw,parts[-1]) if len(parts)>1 else None
        if norm:
            for value,script,kind in [(norm[0],'Cyrl','canonical_ukrainian'),(norm[1],'Latn','latin_alias')]:
                c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+kind),actual,oid,value,script,'uk',kind,'proposed','Normalized form; original wording retained.'))
        child=c.execute("SELECT DISTINCT o.person_id FROM observation o JOIN event_participation ep ON ep.observation_id=o.id WHERE ep.event_id=? AND ep.role='child'",(eid,)).fetchall();assert len(child)==1
        c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':comparison-midwife-of'),actual,'midwife_of',child[0][0],eid,rid,'observed','Explicit original register, omitted in the certified copy.'))
    if (img,r['row'])==(24,'right row 1'):
        # The certified copy misstates "uxor"; the original explicitly says
        # "filia" and independently agrees with the 1893 sibling's pedigree.
        prior=uid('7709:10:left row 3')
        mom=c.execute("SELECT person_id FROM observation WHERE source_record_id=? AND role='mother'",(target,)).fetchone()[0]
        for field,role,predicate in [('maternal_grandfather','maternal_grandfather_reference','father_of'),('maternal_grandmother','maternal_grandmother_reference','mother_of')]:
            raw=r[field]
            pid,prior_raw=c.execute('SELECT person_id,name_as_written FROM observation WHERE source_record_id=? AND role=?',(prior,role)).fetchone()
            assert raw==prior_raw,(raw,prior_raw)
            oid=uid(rid+':'+role)
            msg='Original explicitly names mother as daughter of these parents; same family and parental pair independently recorded in 1893 at house 216. Certified copy wording retained.'
            c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,raw,'Latn',None,msg))
            actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
            c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
            c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+'as_written'),actual,oid,raw,'Latn',None,'as_written','observed',None))
            c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':'+predicate+':'+role),actual,predicate,mom,eid,rid,'observed',msg))
    if (img,r['row'])==(43,'right row 3'):
        # The original corrects Joannis to Michaelis. The 1894 mother-only
        # birth and the February 1899 wedding independently corroborate it.
        # Keep the certified claim as separate evidence, not a merged father.
        prior=uid('7709:16:left row 5')
        mom=c.execute("SELECT person_id FROM observation WHERE source_record_id=? AND role='mother'",(target,)).fetchone()[0]
        for field,role,predicate in [('maternal_grandfather','maternal_grandfather_reference','father_of'),('maternal_grandmother','maternal_grandmother_reference','mother_of')]:
            raw=r[field]
            pid,prior_raw=c.execute('SELECT person_id,name_as_written FROM observation WHERE source_record_id=? AND role=?',(prior,role)).fetchone()
            assert raw.replace(' [Joannis crossed out]','')==prior_raw,(raw,prior_raw)
            oid=uid(rid+':'+role)
            msg='Original handwritten correction to Michaelis agrees with 1894 Barnaba birth h85 and 1899 marriage of Benedictus and Maria h85; certified copy Joannis retained as conflicting independent source evidence.'
            c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,raw,'Latn',None,msg))
            actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
            c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
            c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+'as_written'),actual,oid,raw,'Latn',None,'as_written','observed',None))
            c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':'+predicate+':'+role),actual,predicate,mom,eid,rid,'observed',msg))
    if source_archive=='TsDIAL 201/4a/6360' and (img,r['row'])==(8965,'left row 2'):
        assert r['child']=='Cosma' and not r['father'] and r['birth_normalized']=='1891-02-20'
        kid=c.execute("SELECT id,person_id FROM observation WHERE source_record_id=? AND role='child'",(target,)).fetchall();assert len(kid)==1
        childobs,child=kid[0]
        assert not c.execute("SELECT 1 FROM observation WHERE source_record_id=? AND role='father'",(target,)).fetchone()
        date_lit='legitimatus per subsequens matrimonium d. 31 Maji 1892';ack_lit='Федь Маликъ заявивъ при свѣдкахъ, що єсть отцемъ сеи дѣтини [qualified reading]'
        assert date_lit in r['paternity_note'] and ack_lit in r['paternity_note']
        annotation=uid(rid+':later-legitimation-annotation')
        leg=uid(rid+':legitimation');ack=uid(rid+':paternity_acknowledgment')
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(annotation,pg,r['row']+' later legitimation and paternity annotation','legitimation_annotation',date_lit+' | '+ack_lit,'Zyyy','qualified','Distinct later marginal annotations; father field in original birth remains blank.'))
        c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(leg,'legitimation',date_lit,'1892-05-31','day','Gregorian (assumed)',None,None,None,annotation))
        c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(ack,'paternity_acknowledgment',ack_lit,None,'unknown',None,None,None,None,annotation))
        msg='Undated declaration of paternity in a marginal note; the separate legitimation reports a subsequent marriage dated 31 May 1892, without an independently verified marriage entry or location. Birth father field remains blank.'
        pid=uid(rid+':acknowledging-father');oid=uid(rid+':acknowledging-father-observation');raw='Федь Маликъ'
        c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-31T00:00:00Z','provisional'))
        c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,annotation,pid,'father',raw,'Cyrl',None,msg))
        actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
        for value,script,kind,verification in [(raw,'Cyrl','as_written','observed'),('Федір Малик','Cyrl','canonical_ukrainian','proposed'),('Fedir Malyk','Latn','latin_alias','proposed')]:
            c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,value,script,'uk' if kind!='as_written' else None,kind,verification,msg))
        for e,o,role in [(leg,childobs,'child'),(ack,childobs,'child'),(ack,oid,'father')]:c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(e,o,role))
        c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(rid+':acknowledged-father-of'),actual,'father_of',child,ack,annotation,'observed',msg))
        for k,v,n in [('legitimation_date',date_lit,'1892-05-31'),('paternity_acknowledgment_literal',ack_lit,None)]:c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(annotation,k,v,n,'qualified',msg))
        c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(annotation,'birth_record_reference',r['row'],rid,'clear','Same original physical birth entry, distinct later evidence.'))
    return target
