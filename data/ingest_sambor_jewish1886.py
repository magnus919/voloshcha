"""Sambor Jewish birth register 1886: individually verified Voloshcha-related entries."""
import sqlite3, uuid
from pathlib import Path

BASE = Path(__file__).resolve().parent
REF = 'AGAD PL 1/300/1090 — Sambor Jewish births, 1886'
URL = 'http://agadd2.home.net.pl/metrykalia/300_new/album/1090/'

def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'voloshcha-agad-300-1090:' + key))

def fld(raw, norm=None, quality='clear'):
    return raw, norm, quality

ROWS = [
    {'no': 30, 'blatt': 10, 'scan': '0010', 'sha': '57a9ff32a9edc437e035c17c16cd3099f243880a5fff153f5c20e1dc9deead0c', 'name': 'Liebe', 'sex': 'female', 'sex_raw': 'female column marked', 'birth_status_raw': 'nieślubne', 'birth_raw': '27 Stycznia 1886', 'birth': '1886-01-27', 'naming_raw': '30 Stycznia 1886', 'naming': '1886-01-30', 'locality': 'Woloszcza', 'normalized': 'Voloshcha', 'birth_house': ('N° 20', None, 'clear'), 'naming_house': ('N° 20', None, 'clear'), 'mother': 'Chaje Greif', 'spouse': 'Jakob Herz', 'spouse_context': 'Religious-rite spouse; tavern keeper in Woloszcza', 'gf': 'Hersz Greif', 'gm': 'Heni Greif', 'grand_context': 'Resident tavern keepers in Kupnowice [locality and occupation qualified]; retain original source variations.', 'witness': 'Jakob Meisinger [surname reading qualified]', 'witness_key': 'witness', 'witness_context': 'Labourer in Woloszcza; source-specific identity retained.', 'circumciser': None, 'attendant': 'Nacha Pawluch [qualified reading]', 'attendant_context': 'Present at birth in Woloszcza; recurring same role/locality corroborated by earlier records.', 'existing': {'mother': '5888a63e-1632-5e1b-8ea8-4da0fd63503a', 'husband': '0fef1ed5-4143-5782-a2f1-420c826083cc', 'grandfather': '95f640a8-fdde-59ed-befd-49773759a77d', 'grandmother': '45d87100-77ab-5e49-bc8d-3585dbcda990', 'attendant': '31b1f3c6-bd59-5fd9-86ce-5fb461dabbc5'}, 'extra': 'Native 1878 entry300, 1882 entry27 and 1883 entry98 independently corroborate mother, named spouse, grandparents, locality, occupation and literal N°20. Distinct child. No biological father, legal marriage, physical house equivalence or separately dated death inferred.'},
    {'no': 48, 'blatt': 16, 'scan': '0016', 'sha': '45c7ac638af07402c6da71424bf792d5764b1e68e8a521da7ce5af452aa95428', 'name': 'Nachim', 'sex': 'male', 'sex_raw': 'male column marked', 'birth_status_raw': 'nieślubne', 'birth_raw': '18 Lutego 1886', 'birth': '1886-02-18', 'naming_raw': '25 Lutego 1886', 'naming': '1886-02-25', 'locality': 'Woloszcza', 'normalized': 'Voloshcha', 'birth_house': ('N° 3', None, 'clear'), 'naming_house': ('N° 3', None, 'clear'), 'mother': 'Sara Rudörfer [surname reading qualified]', 'spouse': 'Alter Taub', 'spouse_context': 'Religious-rite spouse; trader in Woloszcza', 'gf': 'Uren/Uri? Hersz [first name unresolved]', 'gm': 'Mali Rudörfer [surname reading qualified]', 'grand_context': 'Recorded reputed spouses and deceased lessees in Rolowie [locality reading qualified]; maternal parentage reported, readings retained without inferred surname.', 'witness': 'Isak Diamantenstein', 'witness_key': 'witness', 'witness_context': 'Estate lessee in Woloszcza; source-specific identity; not equated with similarly named earlier trader.', 'circumciser': 'Izaje [given name qualified; surname unresolved]', 'circumciser_context': 'Estate lessee in Zadach [locality reading qualified].', 'attendant': 'Nacha Pawluch [qualified reading]', 'attendant_context': 'Present at birth in Woloszcza; recurring same role and locality corroborated by earlier records.', 'existing': {'attendant': '31b1f3c6-bd59-5fd9-86ce-5fb461dabbc5'}, 'extra': 'Distinct child. Mother’s surname/parents and circumciser readings qualified. No margin death annotation, biological father, physical house equivalence, or kinship from shared literal house number inferred.'},
    {'no': 160, 'blatt': 53, 'scan': '0053', 'sha': '6acf1c3b3b847ae2576b2e24780d1c8eb2fddd603439ec678ab4b4b0c72b5f1d', 'name': 'Freide [qualified reading]', 'sex': 'female', 'sex_raw': 'female column marked', 'birth_status_raw': 'nieślubne', 'birth_raw': '23 Czerwca 1886', 'birth': '1886-06-23', 'naming_raw': '26 Czerwca 1886', 'naming': '1886-06-26', 'locality': 'Woloszcza', 'normalized': 'Voloshcha', 'birth_house': ('N° 1', None, 'clear'), 'naming_house': ('N° 1', None, 'clear'), 'mother': 'Recha Badian', 'spouse': 'Hersz Gerstman [surname reading qualified]', 'spouse_context': 'Religious-rite spouse; trader in Woloszcza', 'gf': 'Chaim Badian', 'gm': 'Hindy Badian [given-name reading qualified; Hudie in corroborating records]', 'grand_context': 'Estate lessees in Woloszcza [occupation reading qualified]; same couple and daughter corroborated by prior originals.', 'witness': 'Chaim Badian', 'witness_key': 'witness', 'witness_context': 'Trader in Woloszcza; source-specific observation, not equated with maternal grandfather or earlier same-name witnesses.', 'circumciser': None, 'attendant': 'Marya [surname unresolved]', 'attendant_context': 'Present at birth in Woloszcza; source-specific identity.', 'existing': {'mother': '4c2177d9-b332-55d4-9d19-3c4f28c00c18', 'husband': '52a87475-c97c-59ac-a398-0db7b5d51ad3', 'grandfather': '1d7230e8-82b2-5f15-83ff-28429e62668f', 'grandmother': '03ee33a1-3ea2-54ce-93c4-5fab2d906e5c'}, 'extra': 'Native 1877 entry235, 1879 entry71, 1880 entry300, and 1881 entry319 corroborate the named mother, religious spouse, maternal grandparents and locality. Distinct child. Scan0054 is a second photograph of Blatt53, not another record. No biological father or physical house equivalence inferred.'},
]

def ingest(c):
    sid=uid('source')
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',
              (sid, REF, 'Jewish birth register of Sambor registration district, 1886; selected Voloshcha-associated entries',
               URL+'index.html', None, 'original','Latn',
               'AGAD inventory: https://www.agad.gov.pl/inwentarze/Mojz300x.xml. Original bilingual German/Polish register.'))
    for r in ROWS:
        key=f"record:{r['no']}"
        pg,rid=uid('page:'+r['scan']),uid(key)
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',
                  (pg,sid,f"Blatt {r['blatt']}, scan {r['scan']}",URL+f"PL_1_300_1090_{r['scan']}.jpg",r['sha'],
                   'verified',1,'Original full spread and native-resolution row/column crops inspected.'))
        cp='circumcision' if r['sex']=='male' else 'naming'
        ceremony='jewish_'+cp
        fields={
            'child':fld(r['name'],None,'qualified' if '[qualified' in r['name'] or 'reading qualified' in r['name'] else 'clear'), 'sex':fld(r.get('sex_raw','männlich' if r['sex']=='male' else 'weiblich'),r['sex']),
            'birth_status':fld(r.get('birth_status_raw','unehelich'),'nonmarital birth as recorded'),
            'birth_date':fld(r['birth_raw'],r['birth'],'qualified' if '[day reading qualified]' in r['birth_raw'] else 'clear'), 'birth_locality':fld(r['locality'],r['normalized']),
            'birth_house_column':r['birth_house'],
            cp+'_date':fld(r['naming_raw'],r['naming']), cp+'_locality':fld(r.get('naming_locality',r['locality']),r.get('naming_normalized',r['normalized'])),
            cp+'_house_column':r['naming_house'],
            'father_column':fld(r.get('paternity','[blank]'),None,'qualified' if r.get('paternity') else 'clear'), 'mother':fld(r['mother'],None,'qualified' if 'qualified' in r['mother'] else 'clear'),
            'mother_religious_spouse':fld(r['spouse']+' — '+r['spouse_context'],None,'qualified'),
            'maternal_grandfather':fld(r['gf'],None,'qualified'), 'maternal_grandmother':fld(r['gm'],None,'qualified'),
            'maternal_grandparents_context':fld(r['grand_context'],None,'qualified'),
            'sandek_or_witness':fld((r['witness']+' — ' if r['witness'] else '')+r['witness_context'],None,'qualified'),
            'attendant_column':fld(r['attendant']+' — '+r['attendant_context'],None,'qualified'),
        }
        if r['circumciser']:fields['circumciser']=fld(r['circumciser']+(' — '+r['circumciser_context'] if 'circumciser_context' in r else ' in Łąka'),None,'qualified')
        if r.get('additional_witness'):fields['additional_witness']=fld(r['additional_witness']+' — '+r['additional_witness_context'],None,'qualified')
        if r.get('death_annotation'):fields['death_annotation']=fld(r['death_annotation'],None,'qualified')
        if r.get('marriage_annotation'):fields['marriage_annotation']=fld(r['marriage_annotation'],None,'qualified')
        if r.get('paternity'):fields['paternity_acknowledgment']=fld(r['paternity'],None,'qualified')
        note=('Father column contains an express later acknowledgment; the date and underlying marriage record remain unverified. ' if r.get('paternity') else 'Father column blank; the mother’s named religious-rite spouse is not asserted to be the biological father. ')+r['extra']
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',
                  (rid,pg,f"Consecutive entry {r['no']}, Blatt {r['blatt']}",'birth',
                   ' | '.join(k+': '+v[0] for k,v in fields.items()),'Latn','qualified',note))
        for k,(raw,norm,quality) in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,raw,norm,quality,None))
        b,n=uid(key+':birth'),uid(key+':'+cp)
        for eid,typ,raw,date in [(b,'birth',r['birth_raw'],r['birth']),(n,ceremony,r['naming_raw'],r['naming'])]:
            c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',
                      (eid,typ,raw,date,'day','Gregorian (assumed)',r['locality'] if typ=='birth' else r.get('naming_locality',r['locality']),r['normalized'] if typ=='birth' else r.get('naming_normalized',r['normalized']),None,rid))
        people={}
        entries=[
            ('child','child','child',r['name'],[b,n],'Given name only; source does not record surname.'),
            ('mother','mother','mother',r['mother'],[b],'Explicit mother.'),
            ('husband','husband','mother_religious_spouse_reference',r['spouse'],[b],r['spouse_context']+('; separate explicit acknowledgment below.' if r.get('paternity') else '; no asserted biological parentage.')),
            ('grandfather','grandfather','maternal_grandfather_reference',r['gf'],[b],r['grand_context']),
            ('grandmother','grandmother','maternal_grandmother_reference',r['gm'],[b],r['grand_context']),
            ('witness',r['witness_key'],'sandek_or_witness',r['witness'],[n],r['witness_context']),
            ('attendant','attendant','naming_attendant_reference',r['attendant'],[n],r['attendant_context']),
        ]
        if r.get('additional_witness'):entries.append(('additional_witness','additional_witness','sandek_or_witness',r['additional_witness'],[n],r['additional_witness_context']))
        if r.get('paternity'):entries.append(('father','husband','father',r['spouse'],[b],r['paternity']))
        if not r['witness']:entries=[e for e in entries if e[0]!='witness']
        if r['circumciser']:entries.append(('circumciser','circumciser','circumciser',r['circumciser'],[n],r.get('circumciser_context','Circumciser in Łąka; reading qualified.')))
        for rolekey,pkey,role,name,events,context in entries:
            pid,oid=r.get('existing',{}).get(pkey,uid(key+':person:'+pkey)),uid(key+':observation:'+rolekey)
            if pkey in r.get('existing',{}):
                assert c.execute('SELECT id FROM person WHERE id=?',(pid,)).fetchone(), f'Corroborated person missing: {pid}'
            else:
                c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2027-01-01','provisional'))
            c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,name,'Latn',None,context))
            actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0];people[rolekey]=actual
            for kind,status in [('as_written','observed'),('latin_alias','proposed')]:
                c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,name,'Latn',None,kind,status,context))
            for event in events:c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(event,oid,role))
        for a,p,target,context in [
            ('mother','mother_of','child','Explicit mother.'),
            ('grandfather','father_of','mother','Explicit maternal parentage.'),
            ('grandmother','mother_of','mother','Explicit maternal parentage.'),
            ('husband','spouse_of','mother','Religious rite reported; no civil marriage, date or biological paternity asserted.')
        ]:
            c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',
                      (uid(key+':rel:'+a+':'+target),people[a],p,people[target],b,rid,'observed',context))
        if r.get('paternity'):
            assert people['father']==people['husband']
            c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',(uid(key+':rel:father:child'),people['father'],'father_of',people['child'],b,rid,'observed',r['paternity']))
    assert not c.execute('pragma foreign_key_check').fetchall()

if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('pragma foreign_keys=on')
        ingest(c)
