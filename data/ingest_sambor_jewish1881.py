"""Sambor Jewish birth register 1881: individually verified Voloshcha-related entries."""
import sqlite3, uuid
from pathlib import Path

BASE = Path(__file__).resolve().parent
REF = 'AGAD PL 1/300/1086 — Sambor Jewish births, 1881'
URL = 'http://agadd2.home.net.pl/metrykalia/300_new/album/1086/'

def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'voloshcha-agad-300-1086:' + key))

def fld(raw, norm=None, quality='clear'):
    return raw, norm, quality

ROWS = [
    dict(no=30, blatt=10, scan='0010', sha='14a5ebd435497b3a047803a88de74a59254fefa4c5f615b227c7a6d38ab1b5bc',
         name='Malke', sex='female', birth_raw='14 Feber 1881', birth='1881-02-14',
         naming_raw='14 Feber 1881', naming='1881-02-14', locality='Woloszcza', normalized='Voloshcha',
         birth_house=fld('N° 274'), naming_house=fld('N° 274'),
         mother='Ruchel Kölbel', spouse='Samson Herz', spouse_context='Schänker in Woloszcza; religious-rite spouse',
         gf='Wolf Mayer', gm='Rifka Kölbel [qualified surname reading]', grand_context='Maternal grandfather described as deceased in Komarno, day laborer. 1878 entry357 corroborates grandfather, but maternal grandmother surname there reads Karp [qualified]; retain independently attributed observations.',
         witness='Isaja [surname reading qualified]', witness_key='witness', witness_context='Butcher in Łąka [occupation and locality qualified]; naming witness.',
         circumciser=None, attendant='Nacha Pawloch [qualified reading]', attendant_context='Present at birth in Woloszcza; spelling qualified.',
         existing={'mother':'343362d9-eb97-5e37-b204-59785753bd1d','husband':'ac856612-a1f6-5d33-8825-96906a44777e','grandfather':'2f7d4f75-d5ea-5505-8305-fec6fc49f7f4'},
         extra='1878 original entry357 corroborates exact rare couple, spouse occupation, maternal grandfather name and deceased locality; both sources give literal N° 274, without physical house equivalence. Separate child and source-specific maternal grandmother and attendant. No biological paternity inferred.'),
    dict(no=319, blatt=106, scan='0106', sha='35105bfe3a28b2fae921fb0b48995537428dbe23a46e9eaf5c2d2395473aa72e',
         name='Osias', sex='male', birth_raw='17 December 1881', birth='1881-12-17',
         naming_raw='24 December 1881', naming='1881-12-24', locality='Woloszcza', normalized='Voloshcha',
         birth_house=fld('N° 1'), naming_house=fld('N° 1'),
         mother='Reche Badian', spouse='Hersch Gerstman [qualified spelling]', spouse_context='Geschäftsmann in Woloszcza; religious-rite spouse',
         gf='Chaim Badian', gm='Hudie Badian', grand_context='Mother explicitly described as daughter of Chaim and Hudie Badian, Guts-Pächter in Woloszcza [occupation reading qualified].',
         witness='Leib Badian', witness_key='witness', witness_context='Sandek; apparently Schankwirth in Majnicz [occupation and locality qualified]. Keep distinct from similarly named 1880 witness pending stronger identity evidence.',
         circumciser='Chaim Badian', circumciser_context='Schänker in Woloszcza. Name/locality alone does not establish identity with maternal grandfather; separate source-specific observation.',
         attendant='Nacha Pawluch [qualified reading]', attendant_context='Present at birth; corrected locality Woloszcza, earlier locality crossed out.',
         existing={'mother':'4c2177d9-b332-55d4-9d19-3c4f28c00c18','husband':'52a87475-c97c-59ac-a398-0db7b5d51ad3','grandfather':'1d7230e8-82b2-5f15-83ff-28429e62668f','grandmother':'03ee33a1-3ea2-54ce-93c4-5fab2d906e5c'},
         extra='1877 entry235, 1879 entry71, and 1880 entry300 corroborate the same named mother, religious-rite spouse and her two parents. Osias is a distinct child. Literal N° 1 in both birth and circumcision columns; not linked to a physical house. No inferred biological paternity or name-only merge of witnesses.'),

    dict(no=339, blatt=113, scan='0113', sha='39f35d912ec4ab4acb4844ca33f813f9e01f0ff4b2b3cb8b28cf997f93b18831',
         name='Taube', sex='female', birth_raw='31 December 1881', birth='1881-12-31',
         naming_raw='1 Jänner 1882', naming='1882-01-01', locality='Zade bei Woloszcza', normalized='Zady (hamlet of Voloshcha)',
         naming_locality='Woloszcza', naming_normalized='Voloshcha',
         birth_house=fld('N° 1'), naming_house=fld('N° 1'),
         mother='Feige Flieser', spouse='Szaja Bohrer', spouse_context='Gutspächter in Zade; religious-rite spouse',
         gf='Abisch Flieser', gm='Rifka Flieser',
         grand_context='Explicit maternal grandparents described as Kleinhändler resident in Jaworow, not asserted resident in Voloshcha.',
         witness='Chaim Badian', witness_key='witness', witness_context='Naming witness; occupation Schänker, locality incomplete in this column. Name alone does not establish identity with other Badian observations.',
         circumciser=None, attendant='Nacha Pawluch [qualified reading]', attendant_context='Present at birth, locality Woloszcza [qualified spelling].',
         death_annotation='Margin states death 22 May 1883, Buch 117 post 110 [qualified reference; independent original not yet verified].',
         existing={'mother':'d3ddd21d-8fbd-5211-931c-431507513c43','husband':'ab46ae73-ff79-5016-bae9-7b8c38a13c1c','grandfather':'3542efb5-16b1-5c36-b1c4-0f0ba3e2f112','grandmother':'6f174784-71ff-545a-b244-edba78a50cbe'},
         extra='1879 entry152 corroborates rare mother, religious spouse, his occupation, residence and maternal grandparents. Taube and Ruchel are distinct children. Birth in Zade bei Woloszcza and naming in Woloszcza recorded separately, both literal N° 1; no mapped property or biological father. Death annotation retained as a source claim pending original verification.'),

]

def ingest(c):
    sid=uid('source')
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',
              (sid, REF, 'Jewish birth register of Sambor registration district, 1881; selected Voloshcha-associated entries',
               URL+'index.html', None, 'original','Latn',
               'AGAD inventory: https://www.agad.gov.pl/inwentarze/Mojz300x.xml. Original bilingual German/Polish register.'))
    for r in ROWS:
        key=f"record:{r['no']}"
        pg,rid=uid('page:'+r['scan']),uid(key)
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',
                  (pg,sid,f"Blatt {r['blatt']}, scan {r['scan']}",URL+f"PL_1_300_1086_{r['scan']}.jpg",r['sha'],
                   'verified',1,'Original full spread and native-resolution row/column crops inspected.'))
        cp='circumcision' if r['sex']=='male' else 'naming'
        ceremony='jewish_'+cp
        fields={
            'child':fld(r['name']), 'sex':fld('männlich' if r['sex']=='male' else 'weiblich',r['sex']),
            'birth_status':fld('unehelich','nonmarital birth as recorded'),
            'birth_date':fld(r['birth_raw'],r['birth'],'qualified' if '[day reading qualified]' in r['birth_raw'] else 'clear'), 'birth_locality':fld(r['locality'],r['normalized']),
            'birth_house_column':r['birth_house'],
            cp+'_date':fld(r['naming_raw'],r['naming']), cp+'_locality':fld(r.get('naming_locality',r['locality']),r.get('naming_normalized',r['normalized'])),
            cp+'_house_column':r['naming_house'],
            'father_column':fld('[blank]'), 'mother':fld(r['mother']),
            'mother_religious_spouse':fld(r['spouse']+' — '+r['spouse_context'],None,'qualified'),
            'maternal_grandfather':fld(r['gf'],None,'qualified'), 'maternal_grandmother':fld(r['gm'],None,'qualified'),
            'maternal_grandparents_context':fld(r['grand_context'],None,'qualified'),
            'sandek_or_witness':fld(r['witness']+' — '+r['witness_context'],None,'qualified'),
            'attendant_column':fld(r['attendant']+' — '+r['attendant_context'],None,'qualified'),
        }
        if r['circumciser']:fields['circumciser']=fld(r['circumciser']+(' — '+r['circumciser_context'] if 'circumciser_context' in r else ' in Łąka'),None,'qualified')
        if r.get('death_annotation'):fields['death_annotation']=fld(r['death_annotation'],None,'qualified')
        note='Father column blank; the mother’s named religious-rite spouse is not asserted to be the biological father. '+r['extra']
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
            ('husband','husband','mother_religious_spouse_reference',r['spouse'],[b],r['spouse_context']+'; no asserted biological parentage.'),
            ('grandfather','grandfather','maternal_grandfather_reference',r['gf'],[b],r['grand_context']),
            ('grandmother','grandmother','maternal_grandmother_reference',r['gm'],[b],r['grand_context']),
            ('witness',r['witness_key'],'sandek_or_witness',r['witness'],[n],r['witness_context']),
            ('attendant','attendant','naming_attendant_reference',r['attendant'],[n],r['attendant_context']),
        ]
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
    assert not c.execute('pragma foreign_key_check').fetchall()

if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('pragma foreign_keys=on')
        ingest(c)
