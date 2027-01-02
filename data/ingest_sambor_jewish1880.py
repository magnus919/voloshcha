"""Sambor Jewish birth register 1880: individually verified Voloshcha-related entries."""
import sqlite3, uuid
from pathlib import Path

BASE = Path(__file__).resolve().parent
REF = 'AGAD PL 1/300/1085 — Sambor Jewish births, 1880'
URL = 'http://agadd2.home.net.pl/metrykalia/300_new/album/1085/'

def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'voloshcha-agad-300-1085:' + key))

def fld(raw, norm=None, quality='clear'):
    return raw, norm, quality

ROWS = [
    dict(no=52, blatt=18, scan='0018', sha='1ffdb47467dc5bb068cc05b2c88cb1ee9a2d1d36a5d34e51f27441970bdeb557',
         name='Sojne', sex='male', birth_raw='2 Feber 1880 [day reading qualified]', birth='1880-02-02',
         naming_raw='9 Feber 1880', naming='1880-02-09', locality='Woloszcza', normalized='Voloshcha',
         birth_house=fld('N° 3'), naming_house=fld('N° 3'),
         mother='Chane Scheffler [qualified spelling]', spouse='Juda Hoflinger [qualified spelling]', spouse_context='Propinationspächter in Woloszcza; religious-rite spouse',
         gf='Eisig Scheffler [qualified reading]', gm='Beul Scheffler [qualified reading]', grand_context='Maternal grandparents described as traders in Drohobycz, names/occupation qualified.',
         witness='Israel Weinfeld', witness_key='witness', witness_context='Signed Isr Weinfeld, local lessee in Woloszcza, as sandek; prior local same-name references retained separately.',
         circumciser='Mendel Sussmann [qualified reading]', circumciser_context='Businessman in Łąka; same signature form in entry 61, corroborative but prior identity not merged.',
         attendant='Nacha Pawluch [qualified reading]', attendant_context='Birth attendant explicitly present in Woloszcza; name qualified.',
         extra='Literal house number 3 in both columns; no physical house equivalence inferred. Day numeral qualified. Earlier local Weinfeld and Pawluch observations retained independently.'),
    dict(no=63, blatt=21, scan='0021', sha='f02515d3c9780785a27905c28688c695510801a5d1edd2a35541bdaefc89e69a',
         name='Ettie', sex='female', birth_raw='15 Feber 1880', birth='1880-02-15', naming_raw='16 Feber 1880', naming='1880-02-16',
         locality='Woloszcza', normalized='Voloshcha', birth_house=fld('N° 4'), naming_house=fld('N° 4'),
         mother='Reisel Rohrberg [qualified spelling]', spouse='Hersch Schwalbendorf [qualified spelling]', spouse_context='Milchpächter in Woloszcza; religious-rite spouse',
         gf='Chaim [surname qualified]', gm='Chaje Rohrberg [qualified spelling]', grand_context='Maternal grandparents described as private residents in Doroszow [qualified locality].',
         witness='Chajm Badian', witness_key='witness', witness_context='Geschäftsmann in Woloszcza, as eyewitness; identity with prior estate-lessee namesake not asserted.',
         circumciser=None, attendant='Nacha Pawluch [qualified reading]', attendant_context='Birth attendant explicitly present in Woloszcza; name qualified.',
         extra='Literal house number 4 in both columns; no physical house equivalence inferred. Separate from earlier Ettel and other local namesakes.'),

    dict(no=148, blatt=50, scan='0051', sha='31783e281d0548246c1c1a24cc9fb4be6547c7ded1766abc794ae8c04d5f0fca',
         name='Pinches Moses [first given name qualified]', sex='male', birth_raw='9 Mai 1880', birth='1880-05-09',
         naming_raw='16 Mai 1880', naming='1880-05-16', locality='Woloszcza', normalized='Voloshcha',
         birth_house=fld('N° 15'), naming_house=fld('N° 15'),
         mother='Feige Kölbel', spouse='Mayer Breitbart', spouse_context='Taglöhner in Woloszcza; religious-rite spouse',
         gf='Wolf Mayer', gm='Rifka Breitbart [qualified reading]',
         grand_context='Maternal grandparents named as Wolf Mayer and Rifka Breitbart, associated with Koniuszek [qualified locality and occupation]. Earlier entry 309 of the 1878 register gives different grandmother surname and deceased status in Komarno; identities remain unresolved.',
         witness='Samson Herz', witness_key='witness', witness_context='Taglöhner in Woloszcza, sandek; prior namesake not merged.',
         circumciser='Elias Zimmermann [qualified signature]', circumciser_context='Locality reads Ozimina [qualified].',
         attendant='Hene Beyer [qualified reading]', attendant_context='Midwife in Sambor.',
         existing={'mother':'d80655fa-8924-58ba-9376-6c42f3d0c023','husband':'adc7059e-6b55-50dd-9b73-3d11ce9de9a8'},
         extra='Mother and religious-rite spouse linked to 1878 entry 309 based on matching rare couple names, locality, spouse occupation and maternal grandfather name. Conflicting maternal grandparent evidence retained separately; no biological paternity or equivalence of house numbers 233 and 15 inferred. Contemporary entry 185 corroborates the given-name spelling only.'),


    dict(no=271, blatt=91, scan='0094', sha='32a2a31185d0ba44a8cf4f8f326be44592c94a158c1771921f895865adab9207',
         name='Ruchel', sex='female', birth_raw='18 October 1880', birth='1880-10-18', naming_raw='18 October 1880', naming='1880-10-18',
         locality='Woloszcza', normalized='Voloshcha', birth_house=fld('N° 26'), naming_house=fld('N° 26'),
         mother='Liebe Schwalbendorf', spouse='Itzig Badian [qualified reading]', spouse_context='Taglöhner in Woloszcza; religious-rite spouse',
         gf='Israel Schwalbendorf [qualified reading]', gm='Mindel Schwalbendorf', grand_context='Maternal grandparents associated with Tatary, occupation reading qualified. Prior 1878 entry287 gives Isak and Mindel, with Mindel described as deceased; retain independently attributed observations.',
         witness='Leib Badian', witness_key='witness', witness_context='Farmer in Majnicz [locality and occupation qualified]; declarant signature Jacob Büchler [qualified].',
         circumciser=None, attendant='Nacha Paczybajluk [qualified reading]', attendant_context='Present at birth in Woloszcza; spelling qualified.',
         death_annotation='Appears to record death on 8 December 1883, death book page 172, entry 231 [reference qualified]; independent original not yet verified.',
         existing={'mother':'57726a7e-9c25-5108-be5a-19a4bd8bb6e2','husband':'6d790e0c-f28c-50ec-bfae-73fb105d17d3'},
         extra='Same unusual mother and religious spouse with matching locality and grandmother name/parental locality as 1878 entry287. Spouse variant name and differing occupation retained, grandparents unresolved individually. Distinct child; no inferred biological father or house equivalence.'),
    dict(no=300, blatt=100, scan='0105', sha='14b1af2d7ab0df4738e1461dfae5ad2b2b8fa14224853ed031f0844c746c9695',
         name='Rifka', sex='female', birth_raw='19 November 1880', birth='1880-11-19', naming_raw='20 November 1880', naming='1880-11-20',
         locality='Zade bei Woloszcza', naming_locality='Zade', normalized='Zady (hamlet of Voloshcha)', birth_house=fld('N° 1/2'), naming_house=fld('N° 1/2'),
         mother='Reche Badian', spouse='Hersch Gerstman', spouse_context='Privatier in Woloszcza [occupation reading qualified]; religious-rite spouse',
         gf='Chaim Badian', gm='Hudie Badian', grand_context='Maternal grandparents, estate lessees in Woloszcza; corroborated by 1877 entry235 and 1879 entry71.',
         witness='Hersch Gerstman', witness_key='husband', witness_context='Signed as eyewitness in Zade; separately observed role of same religious-rite spouse.',
         circumciser=None, attendant='Nacha Pawluch [qualified reading]', attendant_context='Present at birth in Woloszcza; name qualified.',
         death_annotation='Appears to record death on 27 January 1881, death book 1881 page 4, possible entry 17 [reference qualified]; independent original not yet verified.',
         existing={'mother':'4c2177d9-b332-55d4-9d19-3c4f28c00c18','husband':'52a87475-c97c-59ac-a398-0db7b5d51ad3','grandfather':'1d7230e8-82b2-5f15-83ff-28429e62668f','grandmother':'03ee33a1-3ea2-54ce-93c4-5fab2d906e5c'},
         extra='Four adults corroborated by two independent earlier original records; distinct child of the same mother, no paternity inferred. Retain exact birth and naming locality forms and literal fractional house designation without cross-register equivalence.'),

]

def ingest(c):
    sid=uid('source')
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',
              (sid, REF, 'Jewish birth register of Sambor registration district, 1880; selected Voloshcha-associated entries',
               URL+'index.html', None, 'original','Latn',
               'AGAD inventory: https://www.agad.gov.pl/inwentarze/Mojz300x.xml. Original bilingual German/Polish register.'))
    for r in ROWS:
        key=f"record:{r['no']}"
        pg,rid=uid('page:'+r['scan']),uid(key)
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',
                  (pg,sid,f"Blatt {r['blatt']}, scan {r['scan']}",URL+f"PL_1_300_1085_{r['scan']}.jpg",r['sha'],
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
