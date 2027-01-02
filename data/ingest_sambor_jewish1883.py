"""Sambor Jewish birth register 1883: individually verified Voloshcha-related entries."""
import sqlite3, uuid
from pathlib import Path

BASE = Path(__file__).resolve().parent
REF = 'AGAD PL 1/300/1088 — Sambor Jewish births, 1883'
URL = 'http://agadd2.home.net.pl/metrykalia/300_new/album/1088/'

def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'voloshcha-agad-300-1088:' + key))

def fld(raw, norm=None, quality='clear'):
    return raw, norm, quality

ROWS = [
 dict(no=16,blatt=6,scan='0006',sha='8e0685f099ac496ccfdfd8e6b0681744eae0b2a7d69e07fdd1311e1a4fec5080',name='Wolf Meyer',sex='male',sex_raw='male column marked',birth_status_raw='nieślubne',birth_raw='11 Stycznia 1883',birth='1883-01-11',naming_raw='18 Stycznia 1883',naming='1883-01-18',locality='Woloszcza',normalized='Voloshcha',birth_house=fld('N° 274',None,'qualified'),naming_house=fld('N° 274',None,'qualified'),mother='Ruchel Kölbel',spouse='Samson Herz',spouse_context='Tavern keeper in Woloszcza; religious-rite spouse',gf='Wolf Mayer',gm='Rifki Kölbel [qualified reading]',grand_context='Both described as deceased labourers in Komarno; names qualified. 1881 original corroborates parental pair; 1878 grandmother surname variant retained separately.',witness='W. Gerstmann',witness_key='witness',witness_context='Estate lessee in Woloszcza; witness',circumciser='Mendel Lupmann',circumciser_context='Trader in Łąka',attendant='Nacha Pawluch [qualified reading]',attendant_context='Present at birth in Woloszcza',death_annotation='Margin apparently reports death in Drohobycz 4/1 1903, page 6, position 16 [qualified; independent original pending].',existing={'mother':'343362d9-eb97-5e37-b204-59785753bd1d','husband':'ac856612-a1f6-5d33-8825-96906a44777e','grandfather':'2f7d4f75-d5ea-5505-8305-fec6fc49f7f4','grandmother':'11610435-d773-5c6a-9799-c44ea0b7487c','witness':'8488a7ce-1d72-5921-9ce0-948f25196da1','circumciser':'cc9f8c10-8953-5f56-a85c-ea7de5dd0a3c','attendant':'31b1f3c6-bd59-5fd9-86ce-5fb461dabbc5'},extra='1881 entry 30 and 1878 entry 357 independently corroborate mother, spouse, occupation, grandfather and literal house 274; 1881 corroborates grandmother, retain earlier qualified Karp separately. Child distinct from maternal grandfather. The three recurring officiant/witness identities are corroborated by names, roles and localities in 1882 entries 275 and 298. No separate death or physical house inferred.'),
 dict(no=43,blatt=15,scan='0015',sha='7f4546abe90a42480003e2f59105d22b376ef70df0d74e688764c94a6dc1e4d5',name='Dwore',sex='female',sex_raw='female column marked',birth_status_raw='nieślubne',birth_raw='2 Lutego 1883',birth='1883-02-02',naming_raw='8 Lutego 1883',naming='1883-02-08',locality='Woloszcza',normalized='Voloshcha',birth_house=fld('N° 1'),naming_house=fld('N° 1'),mother='Reche Diamantenstein',spouse='Wigdor Heller',spouse_context='Estate lessee in Woloszcza; religious-rite spouse',gf='Józef Diamantenstein',gm='Lei Diamantenstein [qualified reading]',grand_context='Estate owners in Łąka, exact rare pair corroborated in 1879 entry 265 and 1882 entry 19.',witness='Isak Badian',witness_key='witness',witness_context='Lessee in Woloszcza; keep source-specific identity pending corroboration.',circumciser=None,attendant='Nacha Niecypur [qualified surname reading]',attendant_context='Present at birth in Woloszcza; distinct from 1814 deceased same-name person and from Pawluch pending proof.',paternity='Wigdor Heller declared himself father of the child before witnesses and Reche Diamantenstein [qualified reading of added father-column statement; no date inferred].',marriage_annotation='Margin references marriage register 1907 page 21 position 2, apparently 2/I/1907, and legitimization [qualified; independent marriage record pending].',existing={'grandfather':'d7da88ff-9c4f-5d07-b509-e3fb2ce97624','grandmother':'f1dfb8d1-5be9-55c8-9322-822336b702bb'},extra='Exact maternal parental pair linked to prior 1879 and 1882 observations. Different mother Feige remains distinct. Original civil birth status preserved separately from later express paternity and reported legitimization; no new marriage event or physical property equivalence inferred. The earlier 1878 Wigdor signature alone does not establish identity.'),
 dict(no=98,blatt=33,scan='0033',sha='fa2ac408c803b1a621a6e25ec7196907dd368207fe013556d441b29a62ee3858',name='Malke',sex='female',sex_raw='female column marked',birth_status_raw='nieślubne',birth_raw='16 Kwietnia 1883',birth='1883-04-16',naming_raw='21 Kwietnia 1883',naming='1883-04-21',locality='Woloszcza',normalized='Voloshcha',birth_house=fld('N° 20'),naming_house=fld('N° 20'),mother='Chaje Greif',spouse='Jakob Herz',spouse_context='Tavern keeper in Woloszcza; religious-rite spouse',gf='Hersz Greif',gm='Heni Greif',grand_context='Maternal grandparents described as farmers in Kupnowice [occupation qualified]; earlier 1878 and 1882 sources report distinct occupational wording, preserved separately.',witness='Wigdor Heller',witness_key='witness',witness_context='Trader in Woloszcza; same name and locality as earlier religious spouse but not merged without further corroboration.',circumciser=None,attendant='Nacha Pawluch [qualified reading]',attendant_context='Present at birth in Woloszcza; recurring same role/locality corroborated in 1882 and 1883.',existing={'mother':'5888a63e-1632-5e1b-8ea8-4da0fd63503a','husband':'0fef1ed5-4143-5782-a2f1-420c826083cc','grandfather':'95f640a8-fdde-59ed-befd-49773759a77d','grandmother':'45d87100-77ab-5e49-bc8d-3585dbcda990','attendant':'31b1f3c6-bd59-5fd9-86ce-5fb461dabbc5'},extra='Native 1878 entry 300 and 1882 entry 27 corroborate mother, spouse, maternal grandparents, Kupnowice, spouse occupation and literal house N° 20; distinct child. Occupational variation retained as separate observations. No biological father or property equivalence inferred. No separate death event or other annotation.'),
]

def ingest(c):
    sid=uid('source')
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',
              (sid, REF, 'Jewish birth register of Sambor registration district, 1883; selected Voloshcha-associated entries',
               URL+'index.html', None, 'original','Latn',
               'AGAD inventory: https://www.agad.gov.pl/inwentarze/Mojz300x.xml. Original bilingual German/Polish register.'))
    for r in ROWS:
        key=f"record:{r['no']}"
        pg,rid=uid('page:'+r['scan']),uid(key)
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',
                  (pg,sid,f"Blatt {r['blatt']}, scan {r['scan']}",URL+f"PL_1_300_1088_{r['scan']}.jpg",r['sha'],
                   'verified',1,'Original full spread and native-resolution row/column crops inspected.'))
        cp='circumcision' if r['sex']=='male' else 'naming'
        ceremony='jewish_'+cp
        fields={
            'child':fld(r['name'],None,'qualified' if r['no']==161 else 'clear'), 'sex':fld(r.get('sex_raw','männlich' if r['sex']=='male' else 'weiblich'),r['sex']),
            'birth_status':fld(r.get('birth_status_raw','unehelich'),'nonmarital birth as recorded'),
            'birth_date':fld(r['birth_raw'],r['birth'],'qualified' if '[day reading qualified]' in r['birth_raw'] else 'clear'), 'birth_locality':fld(r['locality'],r['normalized']),
            'birth_house_column':r['birth_house'],
            cp+'_date':fld(r['naming_raw'],r['naming']), cp+'_locality':fld(r.get('naming_locality',r['locality']),r.get('naming_normalized',r['normalized'])),
            cp+'_house_column':r['naming_house'],
            'father_column':fld(r.get('paternity','[blank]'),None,'qualified' if r.get('paternity') else 'clear'), 'mother':fld(r['mother']),
            'mother_religious_spouse':fld(r['spouse']+' — '+r['spouse_context'],None,'qualified'),
            'maternal_grandfather':fld(r['gf'],None,'qualified'), 'maternal_grandmother':fld(r['gm'],None,'qualified'),
            'maternal_grandparents_context':fld(r['grand_context'],None,'qualified'),
            'sandek_or_witness':fld((r['witness']+' — ' if r['witness'] else '')+r['witness_context'],None,'qualified'),
            'attendant_column':fld(r['attendant']+' — '+r['attendant_context'],None,'qualified'),
        }
        if r['circumciser']:fields['circumciser']=fld(r['circumciser']+(' — '+r['circumciser_context'] if 'circumciser_context' in r else ' in Łąka'),None,'qualified')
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
