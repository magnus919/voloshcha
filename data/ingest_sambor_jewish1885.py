"""Sambor Jewish birth register 1885: individually verified Voloshcha-related entries."""
import sqlite3, uuid
from pathlib import Path

BASE = Path(__file__).resolve().parent
REF = 'AGAD PL 1/300/1089 — Sambor Jewish births, 1885'
URL = 'http://agadd2.home.net.pl/metrykalia/300_new/album/1089/'

def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'voloshcha-agad-300-1089:' + key))

def fld(raw, norm=None, quality='clear'):
    return raw, norm, quality

ROWS = [
    {'no': 213, 'blatt': 71, 'scan': '0072', 'sha': 'fd3f4fd6000a586bc492a9a0c0d7a9b8c0d1c12df5f963765caa675a2ea4ea6b', 'name': 'Chaim Mojzesz [second name reading qualified]', 'sex': 'male', 'sex_raw': 'male column marked', 'birth_status_raw': 'nieślubne', 'birth_raw': '7 Września 1885', 'birth': '1885-09-07', 'naming_raw': '15 Września 1885', 'naming': '1885-09-15', 'locality': 'Woloszcza', 'normalized': 'Voloshcha', 'birth_house': ('N° 274', None, 'clear'), 'naming_house': ('N° 274', None, 'clear'), 'mother': 'Ruchel Kelbel [surname reading qualified]', 'spouse': 'Samson Herz', 'spouse_context': 'Day labourer in Woloszcza; religious-rite spouse', 'gf': 'Mayer', 'gm': 'Rifki Kelbel [qualified surname reading]', 'grand_context': 'Labourers in Wydrach near Komarno [locality qualified]; 1883 entry16 reports deceased Wolf Mayer and Rifki Kölbel in Komarno. Neither the 1885 wording nor occupational variation establishes they were alive.', 'witness': 'Isr. Weinfeld', 'witness_key': 'witness', 'witness_context': 'Estate lessee in Woloszcza; 1882 entry19 corroborates Israel Weinfeld name, role and locality.', 'circumciser': 'Elias Kamerman [qualified spelling]', 'circumciser_context': 'Private circumciser in Ożiminie [locality qualified]', 'attendant': 'Maria Łoponiewicz [qualified surname reading]', 'attendant_context': 'Present at birth in Woloszcza', 'death_annotation': 'Margin reports death apparently 30 November 1885, page 90 entry 219 [qualified; independent original pending].', 'existing': {'mother': '343362d9-eb97-5e37-b204-59785753bd1d', 'husband': 'ac856612-a1f6-5d33-8825-96906a44777e', 'grandfather': '2f7d4f75-d5ea-5505-8305-fec6fc49f7f4', 'grandmother': '11610435-d773-5c6a-9799-c44ea0b7487c', 'witness': '8d0151d0-a0bb-504e-adb5-5724ecd5d6e5'}, 'extra': '1883 original entry16 and 1881 entry30 corroborate rare household, mother, spouse, grandparents and literal house N°274. Keep differing names, occupations and locations as separate source observations. Distinct child. Scan0073 repeats Blatt71 and is not a second record. No physical property equivalence inferred.'},
    {'no': 220, 'blatt': 74, 'scan': '0076', 'sha': '343293a6f8337580df244fc74593189e021d0040134d2837f1c0c6c7d5789665', 'name': 'Ruchel', 'sex': 'female', 'sex_raw': 'female column marked', 'birth_status_raw': 'nieślubne', 'birth_raw': '20 Września 1885', 'birth': '1885-09-20', 'naming_raw': '24 Września 1885', 'naming': '1885-09-24', 'locality': 'Woloszcza', 'normalized': 'Voloshcha', 'birth_house': ('N° 1', None, 'clear'), 'naming_house': ('N° 1', None, 'clear'), 'mother': 'Ruwa Sternbach [given name reading qualified]', 'spouse': 'Icek Diamantenstein', 'spouse_context': 'Trader in Woloszcza; religious-rite spouse', 'gf': 'Hersch Sternbach', 'gm': 'Sara Sternbach', 'grand_context': 'Traders in Modlnicach [locality reading qualified].', 'witness': 'Chaim Badian', 'witness_key': 'witness', 'witness_context': 'Named witness; source-specific identity retained pending corroboration.', 'additional_witness': 'Isr. Weinfeld', 'additional_witness_context': 'Named witness; same abbreviated name and village association as entry213 and 1882 entry19.', 'circumciser': None, 'attendant': 'Maria Terlecka [surname reading qualified]', 'attendant_context': 'Present at birth in Woloszcza.', 'paternity': 'Icek Diamantenstein personally appeared, declared himself father of Ruchel Sternbach, and requested inscription in the birth register [qualified reading; no acknowledgment date inferred].', 'marriage_annotation': 'Margin references Sambor marriage register 1889 page239 entry28 and legitimation [qualified; independent marriage record pending].', 'existing': {'additional_witness': '8d0151d0-a0bb-504e-adb5-5724ecd5d6e5'}, 'extra': 'Original nonmarital birth status and explicit father acknowledgment recorded separately. Neither a civil marriage nor legitimation date inferred. No physical house equivalence or kinship to other Diamantenstein persons on the basis of surname.'},
    {'no': 254, 'blatt': 85, 'scan': '0087', 'sha': 'be89ea6e1ceccefa4da16fa4f1cd0faa0c7760218c0845984770fb1622f772c1', 'name': 'Isak', 'sex': 'male', 'sex_raw': 'male column marked', 'birth_status_raw': 'nieślubne', 'birth_raw': '2 Listopada 1885', 'birth': '1885-11-02', 'naming_raw': '9 Listopada 1885', 'naming': '1885-11-09', 'locality': 'Woloszcza', 'normalized': 'Voloshcha', 'birth_house': ('N° 3', None, 'clear'), 'naming_house': ('N° 3', None, 'clear'), 'mother': 'Feige Diamantenstein', 'spouse': 'Israel Weinfeld', 'spouse_context': 'Estate lessee in Woloszcza; religious-rite spouse', 'gf': 'Josef Diamantenstein', 'gm': 'Lei Diamantenstein', 'grand_context': 'Estate owners in Łąka; native 1882 entry19 corroborates parental pair, locality and occupation.', 'witness': 'Mottke Badian [given name qualified]', 'witness_key': 'witness', 'witness_context': 'Trader in Woloszcza; retain separate source-specific identity pending corroboration.', 'circumciser': 'Abraham Weinfeld', 'circumciser_context': 'Trader in Drohobycz; no inferred relationship to Israel Weinfeld.', 'attendant': 'Maria Terlecka', 'attendant_context': 'Present at birth in Woloszcza; same name, role and locality corroborated by 1885 entry220.', 'existing': {'mother': 'b9b58b6a-b553-57e0-941c-8994bd67b4c2', 'husband': '8d0151d0-a0bb-504e-adb5-5724ecd5d6e5', 'grandfather': 'd7da88ff-9c4f-5d07-b509-e3fb2ce97624', 'grandmother': 'f1dfb8d1-5be9-55c8-9322-822336b702bb', 'attendant': '65cb0bca-a9c3-5fac-af97-b8a55931afb5'}, 'extra': '1882 entry19 original corroborates rare couple, parental pair, occupation, locality and literal house N°3. Distinct child; no inferred father or physical property. No death annotation.'},
]

def ingest(c):
    sid=uid('source')
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',
              (sid, REF, 'Jewish birth register of Sambor registration district, 1885; selected Voloshcha-associated entries',
               URL+'index.html', None, 'original','Latn',
               'AGAD inventory: https://www.agad.gov.pl/inwentarze/Mojz300x.xml. Original bilingual German/Polish register.'))
    for r in ROWS:
        key=f"record:{r['no']}"
        pg,rid=uid('page:'+r['scan']),uid(key)
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',
                  (pg,sid,f"Blatt {r['blatt']}, scan {r['scan']}",URL+f"PL_1_300_1089_{r['scan']}.jpg",r['sha'],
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
            'father_column':fld(r.get('paternity','[blank]'),None,'qualified' if r.get('paternity') else 'clear'), 'mother':fld(r['mother']),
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
