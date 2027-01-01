"""Selected directly attested Voloshcha births from AGAD PL 1/300/1081."""
import sqlite3
import uuid
from pathlib import Path

BASE = Path(__file__).resolve().parent
REF = 'AGAD PL 1/300/1081 — Sambor Jewish births, 1862–1876'
URL = 'http://agadd2.home.net.pl/metrykalia/300_new/album/1081/'

def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'voloshcha-agad-300-1081:' + key))

def ingest(c):
    sid, pg, rid, birth = [uid(k) for k in ('source', 'page:0067', 'record:483-1866', 'record:483-1866:birth')]
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)', (
        sid, REF, 'Sambor Jewish birth register, including retrospective entries; selected Voloshcha records',
        URL+'index.html', None, 'original', 'Latn',
        'AGAD PL 1/300, unit 1081. Original German register with later Polish entries; source images remain at the archive.'))
    c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)', (
        pg, sid, 'Scan 0067, renumbered p. 124 (crossed-out p. 149)',
        URL+'PL_1_300_1081_0067.jpg', '1f9987a3041ed17d7f1b2d8eb1a6415526075f0825e5eda4fb19bebea72aecb2',
        'partial', 1, 'Full original page and enlarged entry and rotated marginal correction examined. Selected local entry only.'))
    fields = {
        'entry_number': ('483 ex 866', None, 'clear'),
        'birth_year': ('1866', '1866', 'clear'),
        'birth_locality': ('w Wołoszczy', 'Voloshcha', 'clear'),
        'child_given_name': ('Dwora', None, 'clear'),
        'sex': ('córkę', 'female', 'clear'),
        'birth_status': ('nieślubną córkę', 'daughter born outside civil marriage as recorded', 'clear'),
        'mother': ('Leja Altbach', None, 'qualified'),
        'father': ('Józef Diamantenstein', None, 'clear'),
        'naming': ('przy błogosławieństwie nadano imię „Dwora”', 'given name at blessing; date not stated', 'clear'),
        'parent_marriage_context': ('w Samborze z 31 Sierpnia 1892 l. 184', '1892-08-31 (date of marriage certificate; see entry 830 for wedding date)', 'qualified'),
        'registration_authority': ('30 czerwca 1893; 25 lipca 1893', '1893 retrospective registration authority references; not birth date', 'qualified'),
        'surname_correction': ('Nazwisko tego dziecka jest Diamantstein, a nie Diamantenstein.',
                               'Child’s surname corrected to Diamantstein; later marginal note, 1912', 'clear'),
    }
    note = ('Retrospective Polish registration cites Lwów and Sambor authorities in 1893 for an explicitly local 1866 birth. '
            'It names the mother and father and reports their later civil marriage in Sambor in 1892. '
            'No birth month/day, house number or blessing date is stated. The later margin corrects the child’s surname only; '
            'the father’s spelling is preserved; entry 830 separately corrects it. The maternal surname is a qualified handwriting reading. '
            'Possible connection to the local estate-holder couple in the 1877 register remains unconfirmed; no identity merge or sibling assertion.')
    c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)', (
        rid, pg, 'Retrospective entry 483 ex 866, renumbered p. 124', 'birth',
        ' | '.join(k + ': ' + v[0] for k,v in fields.items()), 'Latn', 'qualified', note))
    for k,(raw,norm,quality) in fields.items():
        c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)', (rid,k,raw,norm,quality,None))
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)', (
        birth,'birth','1866','1866','year','Gregorian (assumed)','Wołoszczy','Voloshcha',None,rid))
    people={}
    for key,role,literal,latin,cyrl,context in [
        ('child','child','Dwora','Dwora Diamantstein','Двора Діамантштайн',
         'Given name in main entry; surname explicitly corrected in the marginal note.'),
        ('mother','mother','Leja Altbach','Leja Altbach','Лея Альтбах',
         'Named mother; surname handwriting qualified.'),
        ('father','father','Józef Diamantenstein','Józef Diamantenstein','Йозеф Діамантенштайн',
         'Explicitly named father; literal main-entry spelling. Child’s later surname correction does not independently correct father’s name.'),
    ]:
        pid, oid = uid('record:483:person:'+key), uid('record:483:observation:'+key)
        c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)', (pid,'2027-01-01','provisional'))
        c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)', (oid,rid,pid,role,literal,'Latn',None,context))
        actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
        people[key]=actual
        for name,script,kind,status in [(literal,'Latn','as_written','observed'),(latin,'Latn','latin_alias','proposed'),(cyrl,'Cyrl','canonical_ukrainian','proposed')]:
            c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)', (
                uid(oid+':'+kind),actual,oid,name,script,'uk' if script=='Cyrl' else None,kind,status,context))
        c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(birth,oid,role))
    for key, pred in [('mother','mother_of'),('father','father_of')]:
        c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)', (
            uid('record:483:rel:'+key),people[key],pred,people['child'],birth,rid,'observed','Explicit parent in retrospective registration.'))
    c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)', (
        uid('record:483:rel:parents'),people['father'],'spouse_of',people['mother'],None,rid,'observed',
        'Parents’ subsequent civil marriage in Sambor is reported by certificate dated 31 August 1892; entry 830 states the marriage was 7 January 1892. No separate village event.'))
    # The cross-reference in entry 830 clarifies certificate date versus wedding date.
    # The main record still preserves its own wording; this migration only changes
    # the exact draft field/context from the earlier single-entry extraction.
    c.execute("UPDATE record_field SET value_normalized=? WHERE record_id=? AND field_key='parent_marriage_context' AND value_normalized=?",
              (fields['parent_marriage_context'][1],rid,'1892-08-31 (Sambor, outside village)'))
    c.execute('UPDATE record SET notes=? WHERE id=? AND notes=?',(note,rid,note.replace('the father’s spelling is preserved; entry 830 separately corrects it.','the father’s spelling is preserved.')))
    c.execute('UPDATE relationship_assertion SET notes=? WHERE id=? AND notes=?',
              ('Parents’ subsequent civil marriage in Sambor is reported by certificate dated 31 August 1892; entry 830 states the marriage was 7 January 1892. No separate village event.',
               uid('record:483:rel:parents'),
               'Parents’ subsequent civil marriage in Sambor on 31 August 1892 reported in the local birth entry; not the date or locality of birth, and not a separate village event.'))
    pg2,rid2,birth2 = [uid(k) for k in ('page:0072','record:830-1869','record:830-1869:birth')]
    c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)', (
        pg2,sid,'Scan 0072, renumbered p. 130 (crossed-out p. 165)',URL+'PL_1_300_1081_0072.jpg',
        '33deb331f69252e79747803dd62bd05010f9bcd912032018018f62c3e1cce95a','partial',1,
        'Original page and enlarged entry inspected; selected local record.'))
    fields2={
        'entry_number':('830',None,'clear'),
        'birth_year':('1869','1869','clear'),
        'birth_locality':('w Wołoszczy','Voloshcha','clear'),
        'child_given_names':('Dawid Leib',None,'clear'),
        'sex':('syna','male','clear'),
        'birth_status':('nieślubnego syna','son born outside civil marriage as recorded','clear'),
        'mother':('Lea Altbach',None,'qualified'),
        'father':('Józef Diamantenstein',None,'clear'),
        'paternity':('Do ojcowstwa tego dziecka przyznał się Józef Diamantenstein','explicit acknowledgment of paternity','clear'),
        'naming':('przy obrzezaniu nadano imiona Dawid Leib','circumcision names; date unstated','clear'),
        'parent_marriage_certificate':('31 Sierpnia 1892, l. 184','1892-08-31 (certificate date)','clear'),
        'parent_marriage_context':('w Samborze dnia 7-go Stycznia 892','1892-01-07 (reported external marriage; volume 1892 p.1 entry 3)','qualified'),
        'registration_authority':('27 grudnia 1894; 6 stycznia 1895','retrospective administrative references; not birth date','qualified'),
        'father_surname_correction':('Pisownia nazwiska ojca tego dziecka jest Diamantstein, a nie Diamantenstein.',
            'Father’s surname corrected, margin dated 1912','clear'),
    }
    note2=('Retrospective Polish birth entry explicitly places the 1869 birth in Wołoszcza. The father acknowledged paternity. '
           'Distinct date of parents’ subsequent civil marriage in Sambor and marriage certificate confirm the same parents as entry 483: '
           'matching uncommon parent pair, locality, certificate number and date, and marriage register volume 1892 p.1 no.3. '
           'The 1912 margin specifically corrects the father’s surname; child’s exact surname is not independently asserted in this entry. '
           'No exact birth or circumcision date or house number. No separate external marriage or later correction event, '
           'and no unconfirmed merge to the estate-holder couple in the 1877 register.')
    c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid2,pg2,'Retrospective entry 830, renumbered p. 130','birth',
        ' | '.join(k+': '+v[0] for k,v in fields2.items()),'Latn','qualified',note2))
    for k,(raw,norm,quality) in fields2.items():
        c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid2,k,raw,norm,quality,None))
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(birth2,'birth','1869','1869','year',
        'Gregorian (assumed)','Wołoszczy','Voloshcha',None,rid2))
    child2=uid('record:830:person:child')
    c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(child2,'2027-01-01','provisional'))
    persons2={}
    for key,role,pid,literal,latin,cyrl,context in [
        ('child','child',child2,'Dawid Leib','Dawid Leib','Давид Лейб','Given names only; no inferred surname.'),
        ('mother','mother',people['mother'],'Lea Altbach','Lea Altbach','Лея Альтбах',
         'Same named parent pair, locality and exact cited marriage certificate and entry as no483; qualified surname handwriting.'),
        ('father','father',people['father'],'Józef Diamantenstein','Józef Diamantstein','Йозеф Діамантштайн',
         'Explicit acknowledgment of paternity; same parent pair and marriage certificate as no483. Later margin corrects father’s surname.'),
    ]:
        oid=uid('record:830:observation:'+key)
        c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid2,pid,role,literal,'Latn',None,context))
        actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
        persons2[key]=actual
        for name,script,kind,status in [(literal,'Latn','as_written','observed'),(latin,'Latn','latin_alias','proposed'),(cyrl,'Cyrl','canonical_ukrainian','proposed')]:
            c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,name,script,
                'uk' if script=='Cyrl' else None,kind,status,context))
        c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(birth2,oid,role))
    for key,pred in [('mother','mother_of'),('father','father_of')]:
        c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(
            uid('record:830:rel:'+key),persons2[key],pred,persons2['child'],birth2,rid2,'observed','Explicit parent in retrospective registration.'))
    c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(
        uid('record:830:rel:parents'),persons2['father'],'spouse_of',persons2['mother'],None,rid2,'observed',
        'Reported subsequent civil marriage in Sambor on 7 January 1892; certificate dated 31 August 1892. Independent record, not a separate village event.'))
    # Third explicitly local retrospective birth; exact later marriage certificate
    # independently identifies both parents already attested by entries 483 and 830.
    pg3,rid3,birth3=[uid(k) for k in ('page:0084','record:130-1875','record:130-1875:birth')]
    c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(
        pg3,sid,'Scan 0084, renumbered p. 144 (crossed-out p. 207)',URL+'PL_1_300_1081_0084.jpg',
        '8a5221777c746bb762d47a2a3ad4f4eb58753dac546fb0a8527c644df2a1a33c','partial',1,
        'Original page and enlarged annotation reviewed; selected local retrospective entry.'))
    fields3={
        'entry_number':('130',None,'clear'),
        'birth_year':('1875','1875','clear'),
        'birth_locality':('w Wołoszczy','Voloshcha','clear'),
        'child_given_name':('Scheindel',None,'clear'),
        'sex':('córkę','female','clear'),
        'birth_status':('nieślubną córkę','daughter born outside civil marriage as recorded','clear'),
        'mother':('Leja Altbach',None,'qualified'),
        'father':('Józef Diamantenstein',None,'clear'),
        'naming':('przy błogosławieństwie nadano imię „Scheindel”','given name at blessing; date unstated','clear'),
        'parent_marriage_certificate':('w Samborze z dnia 31/8 892 l. 184','1892-08-31 (certificate date)','clear'),
        'parent_marriage_context':('z roku 892 str. 1 poz. 3','Marriage register 1892 p.1 entry 3; entry 830 reports wedding 1892-01-07, outside village','qualified'),
        'registration_authority':('30 Czerwca 893; 25 lipca 893','1893 retrospective administrative references; not birth date','qualified'),
        'father_surname_correction':('Nazwisko ojca tego dziecka jest Diamantstein, a nie Diamantenstein.',
            'Father’s surname corrected; margin refers to 1912 authority','clear'),
    }
    note3=('Retrospective Polish entry states the mother gave birth in Wołoszcza in 1875; the locality is interlineated. '
           'She was given the name Scheindel at blessing. Both parents are explicitly named; the exact same '
           'later civil marriage certificate, dated 31 August 1892 no. 184, and the same marriage register entry '
           'identify the parents in entries 483 and 830. The margin corrects the father’s surname only. '
           'No exact day/month, blessing date, house number or independently recorded child surname; no external marriage event '
           'or unconfirmed link to the estate-holder couple in the 1877 register.')
    c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(
        rid3,pg3,'Retrospective entry 130, renumbered p. 144','birth',
        ' | '.join(k+': '+v[0] for k,v in fields3.items()),'Latn','qualified',note3))
    for k,(raw,norm,quality) in fields3.items():
        c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid3,k,raw,norm,quality,None))
    c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(birth3,'birth','1875','1875','year',
        'Gregorian (assumed)','Wołoszczy','Voloshcha',None,rid3))
    child3=uid('record:130-1875:person:child')
    c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(child3,'2027-01-01','provisional'))
    persons3={}
    for key,role,pid,literal,latin,cyrl,context in [
        ('child','child',child3,'Scheindel','Scheindel','Шейндель','Given name only; no inferred surname.'),
        ('mother','mother',people['mother'],'Leja Altbach','Leja Altbach','Лея Альтбах',
         'Same named parent pair, locality, exact cited marriage certificate and entry as nos483 and830; qualified surname handwriting.'),
        ('father','father',people['father'],'Józef Diamantenstein','Józef Diamantstein','Йозеф Діамантштайн',
         'Explicit father; same parents and marriage certificate as nos483 and830. Later margin corrects father’s surname.'),
    ]:
        oid=uid('record:130-1875:observation:'+key)
        c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid3,pid,role,literal,'Latn',None,context))
        actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
        persons3[key]=actual
        for name,script,kind,status in [(literal,'Latn','as_written','observed'),(latin,'Latn','latin_alias','proposed'),(cyrl,'Cyrl','canonical_ukrainian','proposed')]:
            c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,name,script,
                'uk' if script=='Cyrl' else None,kind,status,context))
        c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(birth3,oid,role))
    for key,pred in [('mother','mother_of'),('father','father_of')]:
        c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(
            uid('record:130-1875:rel:'+key),persons3[key],pred,persons3['child'],birth3,rid3,'observed','Explicit parent in retrospective registration.'))
    c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(
        uid('record:130-1875:rel:parents'),persons3['father'],'spouse_of',persons3['mother'],None,rid3,'observed',
        'Reported subsequent civil marriage documented by exact certificate dated 31 August 1892, no. 184; no separate village event.'))
    assert not c.execute('PRAGMA foreign_key_check').fetchall()

if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON')
        ingest(c)
