"""Sambor Jewish birth register 1882: individually verified Voloshcha-related entries."""
import sqlite3, uuid
from pathlib import Path

BASE = Path(__file__).resolve().parent
REF = 'AGAD PL 1/300/1087 — Sambor Jewish births, 1882'
URL = 'http://agadd2.home.net.pl/metrykalia/300_new/album/1087/'

def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'voloshcha-agad-300-1087:' + key))

def fld(raw, norm=None, quality='clear'):
    return raw, norm, quality

ROWS = [
    dict(no=19, blatt=7, scan='0007', sha='47e3b1cc295338750f437daa49e7d9ed4605958a51623e9d2b572b7dc9c724d6',
         name='Pessel', sex='female', birth_raw='13 Jänner 1882', birth='1882-01-13',
         naming_raw='14 Jänner 1882', naming='1882-01-14', locality='Woloszcza', normalized='Voloshcha',
         birth_house=fld('N° 3'), naming_house=fld('N° 3'),
         mother='Feige Diamantenstein', spouse='Israel Weinfeld', spouse_context='Gutspächter in Woloszcza; religious-rite spouse',
         gf='Josef Diamantenstein', gm='Lea Diamantenstein', grand_context='Maternal grandparents described as Gutsbesitzer in Łąka.',
         witness='Chaim Badian', witness_key='witness', witness_context='Schänker in Woloszcza; informant. Keep source-specific observation separate from same-name persons.',
         circumciser=None, attendant='Nacha Pawluch [qualified reading]', attendant_context='In Woloszcza, present at birth.',
         death_annotation='Margin appears 4 February 1887 [date/reference qualified; independent original not yet verified].',
         existing={'mother':'b9b58b6a-b553-57e0-941c-8994bd67b4c2','husband':'8d0151d0-a0bb-504e-adb5-5724ecd5d6e5','grandfather':'d7da88ff-9c4f-5d07-b509-e3fb2ce97624','grandmother':'f1dfb8d1-5be9-55c8-9322-822336b702bb'},
         extra='1879 original entry265 corroborates named mother, spouse, parental pair, occupation and locality (also independently reviewed 1877/1878/1879 family records). Distinct child; literal No. 3, no physical property equivalence or biological father. Death annotation not independently verified.'),
    dict(no=27, blatt=9, scan='0009', sha='8578ab522c267ad235416906e5df63ec367e1be15ed4bfc1c637c2aa4fc48451',
         name='Owadie Dawid [first name reading qualified]', sex='male', birth_raw='20 Jänner 1882', birth='1882-01-20',
         naming_raw='27 Jänner 1882', naming='1882-01-27', locality='Woloszcza', normalized='Voloshcha',
         birth_house=fld('N° 20'), naming_house=fld('N° 20'),
         mother='Chaje Greif', spouse='Jakob Herz', spouse_context='Schänker in Woloszcza; religious-rite spouse',
         gf='Hersch Greif', gm='Henie Greif', grand_context='Named maternal grandparents Schankwirthe in Kupnowice [occupation qualified]. Prior original 1878 entry300 confirms locality Kupnowice, earlier transcription uncertain.',
         witness='Isak Badian', witness_key='witness', witness_context='Pächter; Doroszow crossed out, Woloszcza added. Separate observation pending identity corroboration.',
         circumciser='Mendel Sussmann', circumciser_context='Geschäftsmann in Łąka; separate observation rather than name-only identification.',
         attendant='Nacha Pawluch [qualified reading]', attendant_context='Present at birth; in Doroszow [qualified].',
         death_annotation='Margin states 8 April 1882, page 66 post 70 [reference qualified; independent original not yet verified].',
         existing={'mother':'5888a63e-1632-5e1b-8ea8-4da0fd63503a','husband':'0fef1ed5-4143-5782-a2f1-420c826083cc','grandfather':'95f640a8-fdde-59ed-befd-49773759a77d','grandmother':'45d87100-77ab-5e49-bc8d-3585dbcda990'},
         extra='Independent original 1878 entry300 (Berl) names same mother, spouse, occupation, maternal grandparents and Kupnowice; both entries have literal N° 20, no physical building equivalence, distinct children, no paternity inference. Earlier occupation reading retained. Death annotation awaits original corroboration.'),

    dict(no=161, blatt=54, scan='0054', sha='4ea4b05aac7756410372fc740abddeaa30ad23a4c37283586f12a536836137bc',
         name='Sittle [qualified reading]', sex='female', sex_raw='female column marked', birth_status_raw='nieślubne', birth_raw='23 Maja 1882', birth='1882-05-23',
         naming_raw='24 Maja 1882', naming='1882-05-24', locality='Woloszcza [qualified inflected spelling]', normalized='Voloshcha',
         birth_house=fld('N° 41'), naming_house=fld('N° 41'),
         mother='Reisel Rohrberger [qualified spelling]', spouse='Hersch Meilech Schwalbendorfer [qualified spelling]', spouse_context='Religious-rite spouse; milk lessee in Woloszcza [occupation qualified]',
         gf='Chaim Jehle [qualified surname]', gm='Chaje Rohrberger [qualified spelling]', grand_context='Maternal grandparents described in Doroszow, occupation/residence phrasing qualified. Original 1880 entry63 confirms the same parental names and locality.',
         witness=None, witness_key='witness', witness_context='Witness column contains Hebrew signature and a Latin-script name not yet confidently deciphered; no identity assigned.',
         circumciser=None, attendant='Nacha Pawluch [qualified reading]', attendant_context='In Doroszow, present at birth.',
         existing={'mother':'753da910-3958-5eac-9186-05e37c7542d5','husband':'f3062b05-619c-5516-8477-05e1e80c0863','grandfather':'6728f3e8-19db-54db-b33d-d0a60aa817f0','grandmother':'f08a9479-cdc9-5750-bdaa-a253d9d00538'},
         extra='Independent original 1880 entry63 corroborates the rare mother/spouse/maternal grandparents combination, occupation and localities despite spelling variation; distinct children and literal house references No. 4 and No. 41; no building equivalence. No marginal death annotation.'),

    dict(no=275, blatt=92, scan='0096', sha='3fd535f62cbdc91aa9f50d10c38eafe3edc2ceb6570b613c97a3b26cd0894d54',
         name='Moses Salomon', sex='male', sex_raw='male column marked', birth_status_raw='nieślubne', birth_raw='2 Października 1882', birth='1882-10-02',
         naming_raw='9 Października 1882', naming='1882-10-09', locality='Woloszcza', normalized='Voloshcha',
         birth_house=fld('N° 8'), naming_house=fld('N° 8'),
         mother='Hidie Blumenkranz [qualified spelling]', spouse='Chaim Badian', spouse_context='Religious-rite spouse; estate lessee in Woloszcza',
         gf='Eizik Blumenkranz [qualified reading]', gm='Freide Blumenkranz [qualified reading]', grand_context='Maternal grandparents described as fishermen in Drohobycz [occupation qualified]. Independent 1879 entry 317 identifies the same mother, religious spouse, maternal grandparents by given names and locality, but records their surname as Badian [qualified]. Preserve surname and occupation discrepancy as separate source evidence.',
         witness='W. Gerstmann [qualified initial and spelling]', witness_key='witness', witness_context='Estate lessee in Woloszcza; source-specific observation, no identity with similarly named prior residents inferred.',
         circumciser='Mendel Lupman [qualified reading]', circumciser_context='Trader in Łąka [qualified locality spelling].', attendant='Naca Pawluk [qualified reading]', attendant_context='In Woloszcza, present at birth; source-specific identity.',
         existing={'mother':'80f1fce4-51ee-519a-bb7c-967deb6cd6f7','husband':'9341869f-c61d-5bf1-8531-24500b3ec0d7','grandfather':'93b2c9a6-5753-51d4-8b87-14c0db37ae6f','grandmother':'346dac48-29eb-5fc1-aab4-d71245035874'},
         death_annotation='Margin refers to Drohobycz Israelite death register 1885, page 19, entry 115; date appears 4 April 1885 [qualified pending independent original verification].',
         extra='Independent 1879 entry 317 corroborates four adult roles via the same mother, religious spouse, named maternal grandparents and locality. Both original surname/occupation readings remain separate claims (Badian versus Blumenkranz); no forced preferred surname. Distinct children and literal house 1 versus 8; no building equivalence. No death event inferred from unverified marginal reference.'),

    dict(no=298, blatt=99, scan='0103', sha='6a25ac028fb87a2e28c3474ed6327b7bf6d5d04e618e542e8726b4b460279998',
         name='Dawid', sex='male', sex_raw='male column marked', birth_status_raw='nieślubne', birth_raw='24 Października 1882', birth='1882-10-24',
         naming_raw='31 Października 1882', naming='1882-10-31', locality='Woloszcza', normalized='Voloshcha', birth_house=fld('N° 133'), naming_house=fld('N° 133'),
         mother='Liebe Rutenplan [qualified reading]', spouse='Chaim Ickiem Nussberger [qualified reading]', spouse_context='Religious-rite spouse; trader in Woloszcza',
         gf='Dawid Rutenplan [qualified reading]', gm='Scheindli Rutenplan [qualified reading]', grand_context='Maternal grandparents in Tuligłowy [qualified locality].',
         witness='W. Gerstmann [qualified initial and spelling]', witness_key='witness', witness_context='Estate lessee in Woloszcza; corroborated by original 1882 entry 275.',
         circumciser='Mendel Lupmann [qualified reading]', circumciser_context='Trader in Łąka; corroborated by original 1882 entry 275.', attendant='Nacha Pawluch [qualified reading]', attendant_context='In Woloszcza, assisted birth; corroborated by original 1882 entry 275.',
         existing={'witness':'8488a7ce-1d72-5921-9ce0-948f25196da1','circumciser':'cc9f8c10-8953-5f56-a85c-ea7de5dd0a3c','attendant':'31b1f3c6-bd59-5fd9-86ce-5fb461dabbc5'},
         extra='Three recurring event roles, names and occupations/localities match original 1882 entry 275 within one month. Separate source observations retain spelling; child and family distinct. No marginal death annotation.'),
    dict(no=349, blatt=116, scan='0120', sha='64d95f455f5c21800229affaf2ea58e8e27a34d65dd6e4dfb8efe26eb56dc461',
         name='Jakob', sex='male', sex_raw='male column marked', birth_status_raw='nieślubne', birth_raw='22 Grudnia 1882', birth='1882-12-22',
         naming_raw='29 Grudnia 1882', naming='1882-12-29', locality='Woloszcza', normalized='Voloshcha', birth_house=fld('N° 17'), naming_house=fld('N° 17'),
         mother='Liebe Schwalbendorf', spouse='Isak Badian', spouse_context='Religious-rite spouse; tavern keeper in Woloszcza',
         gf='Izrael Schwalbendorf [qualified reading]', gm='Mindli Schwalbendorf [qualified reading]', grand_context='Maternal grandparents tavern keepers in Tatary [qualified spelling]. 1880 entry 271 corroborates Israel/Mindel, Tatary and occupation; 1878 entry 287 gives Isak and deceased Mindel, preserve separately attributed conflicting prior evidence.',
         witness='Leib Badian', witness_key='witness', witness_context='Witness named, German annotation and witness/signature Mendel Lupmann [qualified reading]; role ambiguity preserved. Possible earlier same-name witness not merged.',
         circumciser='Mendel Lupmann [qualified reading]', circumciser_context='Trader in Łąka; corroborated by 1882 entries 275 and 298.', attendant='Nacha Pawluch [qualified reading]', attendant_context='In Woloszcza, assisted birth; corroborated by 1882 entries 275 and 298.',
         existing={'mother':'57726a7e-9c25-5108-be5a-19a4bd8bb6e2','husband':'6d790e0c-f28c-50ec-bfae-73fb105d17d3','grandfather':'4f1893da-1844-5634-9747-d377c93bc295','grandmother':'210fe86c-8d87-571c-ab20-f1b214b5fb7a','circumciser':'cc9f8c10-8953-5f56-a85c-ea7de5dd0a3c','attendant':'31b1f3c6-bd59-5fd9-86ce-5fb461dabbc5'},
         death_annotation='Margin records death 17 Stycznia 1883, str. 97 pos. 8 [qualified entry reading; independent source pending].',
         extra='Original 1878 entry 287 and 1880 entry 271 corroborate mother and religious spouse; 1880 corroborates maternal grandparents including locality and occupation. Three distinct children; literal nonnumeric household, N° 26, N° 17 do not imply building identity. No biological father or independent death event inferred.'),

]

def ingest(c):
    sid=uid('source')
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',
              (sid, REF, 'Jewish birth register of Sambor registration district, 1882; selected Voloshcha-associated entries',
               URL+'index.html', None, 'original','Latn',
               'AGAD inventory: https://www.agad.gov.pl/inwentarze/Mojz300x.xml. Original bilingual German/Polish register.'))
    for r in ROWS:
        key=f"record:{r['no']}"
        pg,rid=uid('page:'+r['scan']),uid(key)
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',
                  (pg,sid,f"Blatt {r['blatt']}, scan {r['scan']}",URL+f"PL_1_300_1087_{r['scan']}.jpg",r['sha'],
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
            'father_column':fld('[blank]'), 'mother':fld(r['mother']),
            'mother_religious_spouse':fld(r['spouse']+' — '+r['spouse_context'],None,'qualified'),
            'maternal_grandfather':fld(r['gf'],None,'qualified'), 'maternal_grandmother':fld(r['gm'],None,'qualified'),
            'maternal_grandparents_context':fld(r['grand_context'],None,'qualified'),
            'sandek_or_witness':fld((r['witness']+' — ' if r['witness'] else '')+r['witness_context'],None,'qualified'),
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
    assert not c.execute('pragma foreign_key_check').fetchall()

if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('pragma foreign_keys=on')
        ingest(c)
