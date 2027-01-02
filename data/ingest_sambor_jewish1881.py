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
            cp+'_date':fld(r['naming_raw'],r['naming']), cp+'_locality':fld(r.get('naming_locality',r['locality']),r['normalized']),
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
                      (eid,typ,raw,date,'day','Gregorian (assumed)',r['locality'] if typ=='birth' else r.get('naming_locality',r['locality']),r['normalized'],None,rid))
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
