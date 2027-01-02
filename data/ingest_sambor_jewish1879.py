"""Sambor Jewish birth register 1879: individually verified Voloshcha-related entries."""
import sqlite3, uuid
from pathlib import Path

BASE = Path(__file__).resolve().parent
REF = 'AGAD PL 1/300/1084 — Sambor Jewish births, 1879'
URL = 'http://agadd2.home.net.pl/metrykalia/300_new/album/1084/'

def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'voloshcha-agad-300-1084:' + key))

def fld(raw, norm=None, quality='clear'):
    return raw, norm, quality

ROWS = [
    dict(no=71, blatt=24, scan='0025',
         sha='a96b080accff7c248ff344b339ef4d96bce883560901f6aad3e596f208f8054b',
         name='Lipe Dawid', sex='male', birth_raw='9 März 1879', birth='1879-03-09',
         naming_raw='16 März 1879', naming='1879-03-16',
         locality='Woloszcza', normalized='Voloshcha',
         birth_house=fld('N° ½ [qualified fraction-like reading]',None,'qualified'),
         naming_house=fld('N° ½ [qualified fraction-like reading]',None,'qualified'),
         mother='Reche Badian', spouse='Hersch Gers[l/t]man', spouse_context='Private individual in Woloszcza; surname reading qualified',
         gf='Chaim Badian', gm='Hudie Badian',
         grand_context='Maternal grandparents described as estate lessees in Woloszcza; occupation qualified.',
         witness='Chaim Badian', witness_key='grandfather', witness_context='Witness/sandek; Gutspächter in Woloszcza; repeated same name and occupation within row.',
         circumciser='Mendel Sussmann', attendant='Nacha Pacoluk [qualified reading]',
         attendant_context='Local birth attendant in Woloszcza; surname reading qualified.',
         extra='Scans 0024 and 0025 are two photographs of Blatt 24; clearer scan 0025 used once. Fraction-like house column preserved without mapping to a numbered physical building.'),
    dict(no=152, blatt=51, scan='0052',
         sha='58003e85d470e0a3daaccc7a4e02c2cfc1cf326527e7c482f4ae868885e49f31',
         name='Ruchel', sex='female', birth_raw='10 Juni 1879', birth='1879-06-10',
         naming_raw='14 Juni 1879', naming='1879-06-14',
         locality='Zade bei Woloszcza', normalized='Zady (hamlet of Voloshcha)',
         birth_house=fld('[no numeric house recorded]'), naming_house=fld('im Wohnorte [qualified, nonnumeric reading]',None,'qualified'),
         mother='Feige Flieser', spouse='Szaja Bohrer', spouse_context='Gutspächter in Zade, religious-rite spouse',
         gf='Abisch Flieser', gm='Rifka Flieser',
         grand_context='Maternal grandparents described as Kleinhändler (small traders) resident in Jaworow; not asserted resident in Voloshcha.',
         witness='Szaje Bohrer', witness_key='husband', witness_context='Signed Szaje Bohrer, identified in witness column as local estate lessee and informant; same name and role as religious spouse.',
         circumciser=None, attendant='Maryska Kulajło [qualified reading]',
         attendant_context='Birth attendant identified as resident in Woloszcza; surname reading qualified.',
         extra='Birth and naming explicitly in Zade bei Woloszcza, not assigned to an integer house. Maternal grandparents were outside the village; no biological father inferred.'),
    dict(no=265, blatt=88, scan='0089',
         sha='58b71667f8be3825e1ba7fdf3ba8f853ab07e0dcd965dca4763875088509f2b2',
         name='Ettel', sex='female', birth_raw='15 October 1879', birth='1879-10-15',
         naming_raw='18 October 1879', naming='1879-10-18',
         locality='Woloszcza', normalized='Voloshcha',
         birth_house=fld('N° 1'), naming_house=fld('N° 1'),
         mother='Feige Diamantenstein', spouse='Israel Weinfeld', spouse_context='Gutspächter in Woloszcza; religious-rite spouse',
         gf='Josef Diamantenstein', gm='Lea Diamantenstein',
         grand_context='Maternal grandparents described as Gutsbesitzer (estate owners) in Łąka.',
         witness='H. Gerstenman[n] [qualified reading]', witness_key='witness', witness_context='Geschäftsmann in Woloszcza, informant; signature reading qualified.',
         circumciser=None, attendant='Nacha Pawluch [qualified reading]',
         attendant_context='Local attendant explicitly present at birth in Woloszcza; surname reading qualified.',
         extra='Literal house number 1 in both columns; no physical building continuity asserted. Other original Feige family entries require separate contextual review. Father column blank.'),
    dict(no=317, blatt=105, scan='0106',
         sha='cffaa89684291b040704a8eb2d4ec6ae621d8722083e075aa352535612e83985',
         name='Eisig Hersch', sex='male', birth_raw='2 December 1879', birth='1879-12-02',
         naming_raw='9 December 1879', naming='1879-12-09',
         locality='Woloszcza', normalized='Voloshcha',
         birth_house=fld('N° 1'), naming_house=fld('N° 1'),
         mother='Hudie Blumenkranz', spouse='Chaim Badian', spouse_context='Pächter in Woloszcza; religious-rite spouse',
         gf='Eisig Badian [qualified reading]', gm='Freide Badian [qualified reading]',
         grand_context='Maternal grandparents named in Drohobycz; names and occupation qualified.',
         witness='Chaim Badian', witness_key='husband', witness_context='Sandek, Pächter in Woloszcza; identical name, place, occupation and role context as religious spouse in same row.',
         circumciser='Elias Kramer [qualified reading]', circumciser_context='Circumciser; locality unresolved.', attendant='Nacha Pawluch [qualified reading]',
         attendant_context='Local attendant explicitly present at birth in Woloszcza; surname reading qualified.',
         death_annotation='Later note reports death and appears to refer to Drohobycz Jewish death register 1881, page 57, entry 303. Exact death date unresolved pending direct review of that register.',
         extra='Literal house number 1 in birth and circumcision columns; no physical building continuity. Father column blank; possible kinship with other Badian entries requires separate review.')
]

def ingest(c):
    sid=uid('source')
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',
              (sid, REF, 'Jewish birth register of Sambor registration district, 1879; selected Voloshcha-associated entries',
               URL+'index.html', None, 'original','Latn',
               'AGAD inventory: https://www.agad.gov.pl/inwentarze/Mojz300x.xml. Original bilingual German/Polish register.'))
    for r in ROWS:
        key=f"record:{r['no']}"
        pg,rid=uid('page:'+r['scan']),uid(key)
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',
                  (pg,sid,f"Blatt {r['blatt']}, scan {r['scan']}",URL+f"PL_1_300_1084_{r['scan']}.jpg",r['sha'],
                   'verified',1,'Original full spread and native-resolution row/column crops inspected.'))
        cp='circumcision' if r['sex']=='male' else 'naming'
        ceremony='jewish_'+cp
        fields={
            'child':fld(r['name']), 'sex':fld('männlich' if r['sex']=='male' else 'weiblich',r['sex']),
            'birth_status':fld('unehelich','nonmarital birth as recorded'),
            'birth_date':fld(r['birth_raw'],r['birth']), 'birth_locality':fld(r['locality'],r['normalized']),
            'birth_house_column':r['birth_house'],
            cp+'_date':fld(r['naming_raw'],r['naming']), cp+'_locality':fld(r['locality'],r['normalized']),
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
                      (eid,typ,raw,date,'day','Gregorian (assumed)',r['locality'],r['normalized'],None,rid))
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
            pid,oid=uid(key+':person:'+pkey),uid(key+':observation:'+rolekey)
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
