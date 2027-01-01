"""Source-bounded identity review of the resident priest Joannes Sozański, 1904–1906."""
import csv
import sqlite3
import uuid
from pathlib import Path

BASE=Path(__file__).resolve().parent
CANON='c752c9da-b291-52c4-b203-be65b135e640'
FAMILY='6ec9f786-f7d5-57ca-81db-812f1c445176'
BOOK='TsDIAL 201/4a/7709 — Voloshcha original births'
ARCHIVE='Przemyśl Greek Catholic directory 1906 — Voloshcha entry'
URL='https://jbc.bj.uj.edu.pl/Content/1009208/NDIGCZAS103480_1906_001.pdf'
NAME='Joannes Sozański parochus'
REASON=('Exact same full name, office and locality in the original Voloshcha birth register, 1904-10-09–1906-12-30; original 1906 daughter Joanna entry expressly identifies her father as local Greek Catholic parish priest, and the independent 1906 diocesan directory names Joannes Sozański in that office. The first, final and family pages were rechecked against original scans; all 191 bounded officiant observations and their unique baptism edges were verified. Not a surname-only match; the explicit contrary officiant in his daughter’s row is preserved.')
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-sozanski1906:'+k))
def ingest(c):
    sid,pg,rid,eid=map(uid,['source','p100','parish','event'])
    title='Schematismus Universi Venerabilis Cleri Ruthenorum Catholicorum Dioeceseos Premisliensis, Samboriensis et Sanocensis pro Anno Domini 1906'
    row='Entry 23 — WOŁOSZCZA'
    note=('Directory year 1906, printed in 1905; not an appointment date. The directory reports church construction in 1777, without proving physical building continuity through later fires. The mother church and Zady are counted jointly (1600 Greek Catholics); filial Majnicz is counted separately (405), total 2005. This is not an all-faith civil census or village-only count. Patronage rights were reported dormant, not evidence of any land transfer. The priest’s birth and ordination years and married status are directory statements.')
    raw='23. WOŁOSZCZA, Eccl. ad Syn. Joannis. aedif. a. 1777. | Jus patronatus quiescit. | Parochus Joannes Sozański, n. 1858, o. 1882. ux. | In Matre et Local. Zady n. a. 1600. In Fil. Majnicz 405. | Summa 2005 | Distr. Sambor, Off. trib. et Off. post. Łąka.'
    assert c.execute('select status,redirected_to from person where id=?',(CANON,)).fetchone() in [('provisional',None),('reconciled',None)]
    assert c.execute("select 1 from observation where source_record_id=? and person_id=? and role='father' and name_as_written like 'R.D. Joannes Sozański r.g. parochus loci%'",(FAMILY,CANON)).fetchone()
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ARCHIVE,title,URL,'60deec40eca48ed9a60602f9eb9b004c874cf788484a6156b659bfdd04a810d2','original','Latn','Public-domain original Jagiellonian Library scan. SHA-256 identifies complete PDF, title and local row visually verified; no scan published.'))
    c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,'Printed p. 100, Decanatus Mokrzanensis entry 23 (PDF p. 102)',URL+'#page=102','3834278df3c2bdc297e7d13eee86800a1452c4a464f037ea8708c7ebb8acc7b0','verified',1,'Local entry before the next deanery heading; person and locality indices both point to printed p. 100.'))
    c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,row,'parish_directory',raw,'Latn','clear',note))
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'parish_directory','1906','1906','year','Gregorian (assumed)','WOŁOSZCZA','Voloshcha',None,rid))
    fields={'directory_year':'1906','publication_year':'1905','church_dedication_as_written':'Eccl. ad Syn. Joannis.','church_construction_year_reported':'1777','patronage_as_written':'Jus patronatus quiescit.','parish_priest_as_written':'Joannes Sozański','priest_birth_year':'1858','priest_ordination_year':'1882','priest_marital_status_as_written':'ux.','combined_mother_parish_Zady_population':'1600','daughter_church_as_written':'Majnicz','Majnycz_greek_catholic_population':'405','total_parish_greek_catholic_population':'2005','district_as_written':'Sambor','tax_office_as_written':'Łąka','postal_office_as_written':'Łąka','population_scope':'Greek Catholic mother parish and Zady combined, filial Majnicz separate','priest_index_reference':'Printed p. 204, Sozański Joannes 100 (PDF p. 206)','priest_index_url':URL+'#page=206','locality_index_reference':'Printed p. 218, Wołoszcza 100 (PDF p. 220)','locality_index_url':URL+'#page=220'}
    for k,v in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,v,v,'clear',None))
    dir_obs=uid('priest:obs')
    c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(dir_obs,rid,CANON,'parish_priest','Joannes Sozański','Latn',None,'Independently reported priest in the contemporaneous directory; original daughter baptism names the same local priest and family.'))
    for k,n,script,language,ver in [('as_written','Joannes Sozański','Latn','la','observed'),('latin_alias','Joannes Sozański','Latn',None,'proposed'),('canonical_ukrainian','Іван Созанський','Cyrl','uk','proposed')]:
        c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid('priest:'+k),CANON,dir_obs,n,script,language,k,ver,'Exact original Latin form; Ukrainian form proposed, not original script.'))
    c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,dir_obs,'parish_priest'))
    cohort=list(csv.DictReader((BASE/'review_sozanski1906.tsv').open(),delimiter='\t'))
    assert len(cohort)==191 and len({r['previous_person_id'] for r in cohort})==191 and len({r['record_id'] for r in cohort})==191
    for r in cohort:
        old,oid,own,ev,date,loc,sha,rel,child=(r[k] for k in ['previous_person_id','observation_id','record_id','event_id','date','page_locator','page_sha256','relationship_id','child_person_id'])
        assert '1904-10-09'<=date<='1906-12-30' and old!=CANON and child!=CANON
        source_row=c.execute('''SELECT s.archive_ref,s.edition_kind,pg.locator,pg.artifact_sha256 FROM record r JOIN page pg ON pg.id=r.page_id JOIN source s ON s.id=pg.source_id WHERE r.id=?''',(own,)).fetchone()
        assert source_row==(BOOK,'original',loc,sha),source_row
        assert c.execute('select event_type,date_normalized,locality_normalized,source_record_id from event where id=?',(ev,)).fetchone()==('baptism',date,'Voloshcha',own)
        assert c.execute('select role from event_participation where event_id=? and observation_id=?',(ev,oid)).fetchone()==('baptizing_priest',)
        assert c.execute("select count(*) from observation where person_id=? and source_record_id=? and role='child'",(child,own)).fetchone()==(1,)
        status=c.execute('select status,redirected_to from person where id=?',(old,)).fetchone()
        assert status in [('provisional',None),('redirected',CANON)],(old,status)
        current=CANON if status[0]=='redirected' else old
        assert c.execute('select person_id,source_record_id,role,name_as_written from observation where id=?',(oid,)).fetchone()==(current,own,'baptizing_priest',NAME)
        assert c.execute('select subject_person_id,object_person_id,predicate,event_id,record_id,status from relationship_assertion where id=?',(rel,)).fetchone()==(current,child,'baptized_child',ev,own,'observed')
        decision=uid('decision:'+oid)
        if status[0]!='redirected':
            assert c.execute('select count(*) from observation where person_id=?',(old,)).fetchone()==(1,)
            assert c.execute('select count(*) from relationship_assertion where subject_person_id=? or object_person_id=?',(old,old)).fetchone()==(1,)
            assert c.execute('select count(*) from person where redirected_to=?',(old,)).fetchone()==(0,)
            assert c.execute('select count(*) from identity_decision where source_observation_id=? or candidate_person_id=?',(oid,old)).fetchone()==(0,)
            c.execute('INSERT INTO identity_decision VALUES(?,?,?,?,?,?,NULL)',(decision,oid,CANON,'accepted',REASON,'2027-01-01T14:52:00Z'))
            for evidence in (own,FAMILY,rid):c.execute('INSERT INTO decision_evidence VALUES(?,?,?)',(decision,evidence,'supports'))
            c.execute('UPDATE observation SET person_id=? WHERE id=? AND person_id=?',(CANON,oid,old))
            c.execute('UPDATE name_form SET person_id=? WHERE person_id=?',(CANON,old))
            c.execute('UPDATE relationship_assertion SET subject_person_id=? WHERE id=? AND subject_person_id=?',(CANON,rel,old))
            c.execute("UPDATE person SET status='redirected',redirected_to=? WHERE id=?",(CANON,old))
        else:
            assert c.execute('select candidate_person_id,disposition from identity_decision where id=?',(decision,)).fetchone()==(CANON,'accepted')
            assert set(c.execute('select record_id,stance from decision_evidence where decision_id=?',(decision,)))=={(x,'supports') for x in (own,FAMILY,rid)}
        assert not c.execute('select 1 from observation where person_id=?',(old,)).fetchone()
        assert not c.execute('select 1 from name_form where person_id=?',(old,)).fetchone()
        assert not c.execute('select 1 from relationship_assertion where subject_person_id=? or object_person_id=?',(old,old)).fetchone()
    c.execute("UPDATE person SET status='reconciled' WHERE id=? AND redirected_to IS NULL",(CANON,))
    assert not c.execute('select 1 from relationship_assertion where subject_person_id=object_person_id').fetchone()
    assert not c.execute('pragma foreign_key_check').fetchall()
    print('Verified 1906 original directory; 191 bounded local priest observations reconciled with individual original and corroborating evidence.')
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON')
        ingest(c)
