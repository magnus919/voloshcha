"""Sambor registration district Jewish births, 1878: individually verified Voloshcha associations."""
import sqlite3, uuid
from pathlib import Path

BASE = Path(__file__).resolve().parent
REF = 'AGAD PL 1/300/1083 — Sambor Jewish births, 1878'
URL = 'http://agadd2.home.net.pl/metrykalia/300_new/album/1083/'
def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'voloshcha-agad-300-1083:' + key))

def ingest(c):
    sid, pg, rid = uid('source'), uid('page:0024'), uid('record:90')
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',
              (sid, REF, 'Jewish birth register of Sambor registration district, 1878; selected Voloshcha-associated entries',
               URL+'index.html', None, 'original', 'Latn',
               'AGAD inventory: https://www.agad.gov.pl/inwentarze/Mojz300x.xml. Original bilingual German/Polish register.'))
    c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',
              (pg, sid, 'Blatt 23, scan 0024', URL+'PL_1_300_1083_0024.jpg',
               '3fa78dcf428398433932cf8c48245fb261e463ee862be6e88f903264e2055db5',
               'verified', 1, 'Original full spread and enlarged row reviewed.'))
    def fld(raw, norm=None, quality='clear'):
        return raw, norm, quality
    fields = {
        'child': fld('Itzig'), 'sex': fld('männlich','male'),
        'birth_status': fld('unehelich','nonmarital birth as recorded'),
        'birth_date': fld('2 April 1878','1878-04-02'),
        'birth_locality': fld('Zade obok Woloszcza','Zady (hamlet of Voloshcha)'),
        'birth_house_column': fld('228',None,'qualified'),
        'circumcision_date': fld('9 April 1878','1878-04-09'),
        'circumcision_locality': fld('Woloszcza','Voloshcha'),
        'circumcision_house_column': fld('228',None,'qualified'),
        'father_column': fld('[blank]'), 'mother': fld('Baile Zimer-man','Baile Zimerman'),
        'mother_religious_spouse': fld('Marcus Bakenroth Schänker in Zade bei Woloszcza',None,'qualified'),
        'maternal_grandfather': fld('Moses Mailech',None,'qualified'),
        'maternal_grandmother': fld('Chane Zimerman',None,'qualified'),
        'maternal_grandparents_occupation': fld('Schankwirthe','tavernkeepers','qualified'),
        'maternal_grandparents_residence': fld('Łąka'),
        'maternal_grandparents_status': fld('beide verstorben','both described as deceased'),
        'sandek_or_witness': fld('Israel Weinfeld Gutspächter in Woloszcza'),
        'circumciser': fld('Mendel Sussmann in Łąka',None,'qualified'),
        'attendant_column': fld('Maria Sakieluk [qualified reading] in Woloszcza; Namensfertiger und Zeuge',None,'qualified'),
        'additional_witness': fld('Marcus Bakenroth'),
    }
    note = ('Birth and circumcision occurred in distinct recorded localities; the literal house reading 228 appears in both, '
            'without asserting either is the same physical property as a numbered Voloshcha house. Child given name only. '
            'Father column blank; maternal religious-rite husband is not recorded as biological father. '
            'Maternal grandparents named and described as deceased; no dates given. Israel Weinfeld is a potential match '
            'to the local estate lessee in 1877 entry 235, but no identity merge is asserted. Attendant name qualified; no medical role inferred.')
    c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',
              (rid,pg,'Consecutive entry 90, Blatt 23','birth',' | '.join(k+': '+v[0] for k,v in fields.items()),'Latn','qualified',note))
    for k,(raw,norm,quality) in fields.items():
        c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,raw,norm,quality,None))
    b,n = uid('record:90:birth'),uid('record:90:circumcision')
    for eid,typ,raw,date,locality,norm in [
        (b,'birth','2 April 1878','1878-04-02','Zade obok Woloszcza','Zady (hamlet of Voloshcha)'),
        (n,'jewish_circumcision','9 April 1878','1878-04-09','Woloszcza','Voloshcha')]:
        c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',
                  (eid,typ,raw,date,'day','Gregorian (assumed)',locality,norm,None,rid))
    rows = [
        ('child','child','child','Itzig','Іциг',[b,n],'Only the given name is recorded.'),
        ('mother','mother','mother','Baile Zimerman','Байле Цімерман',[b],'Explicit mother; surname split across lines in source.'),
        ('husband','husband','mother_religious_spouse_reference','Marcus Bakenroth','Маркус Бакенрот',[b],'Named religious-rite husband, tavernkeeper in Zade near Voloshcha; no paternity asserted.'),
        ('grandfather','grandfather','maternal_grandfather_reference','Moses Mailech','',[b],'Maternal grandfather; described as deceased; name reading qualified.'),
        ('grandmother','grandmother','maternal_grandmother_reference','Chane Zimerman','',[b],'Maternal grandmother; described as deceased; name reading qualified.'),
        ('sandek','weinfeld','sandek_or_witness','Israel Weinfeld','Ізраель Вайнфельд',[n],'Local estate lessee; possible match to 1877 entry 235; not merged.'),
        ('circumciser','circumciser','circumciser','Mendel Sussmann','',[n],'Circumciser column, Łąka; reading qualified.'),
        ('attendant','attendant','naming_attendant_reference','Maria Sakieluk [qualified reading]','',[n],'Local attendant column; Namensfertiger und Zeuge; no medical role asserted.'),
        ('witness','husband','witness','Marcus Bakenroth','Маркус Бакенрот',[n],'Name repeats named religious husband in same row; witness signature.'),
    ]
    people={}
    for key,pkey,role,name,cyrl,events,context in rows:
        pid,oid=uid('record:90:person:'+pkey),uid('record:90:observation:'+key)
        c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2027-01-01','provisional'))
        c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,name,'Latn',None,context))
        actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
        people[key]=actual
        for nm,sc,kind,status in [(name,'Latn','as_written','observed'),(name,'Latn','latin_alias','proposed')]+([(cyrl,'Cyrl','canonical_ukrainian','proposed')] if cyrl else []):
            c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,nm,sc,'uk' if sc=='Cyrl' else None,kind,status,context))
        for event in events:
            c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(event,oid,role))
    for a,p,bkey,context in [
        ('mother','mother_of','child','Explicit mother.'),
        ('grandfather','father_of','mother','Explicit maternal parentage.'),
        ('grandmother','mother_of','mother','Explicit maternal parentage.'),
        ('husband','spouse_of','mother','Religious-rite marriage reported; no civil marriage, date or paternity asserted.')]:
        c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',
                  (uid('record:90:rel:'+a+':'+bkey),people[a],p,people[bkey],b,rid,'observed',context))
    ingest_remaining(c, sid)
    assert not c.execute('pragma foreign_key_check').fetchall()

# Individually inspected full-spread scans and native-resolution row crops.
# Literal house columns are observations of the register, not building identities.
REMAINING = [
    (287,72,'0075','0692f3decdf0e739936355c49e1c237ea7dd4c5f87c55d5c42636821263c8fed',
     'Sosie','female','29 September 1878','1878-09-29','30 September 1878','1878-09-30','na podgard [qualified reading]',
     'Liebe Schwalbendorf','Isak Badian','Pächter in Woloszcza',
     'Isak Schwalbendorf','Mindel Schwalbendorf','Schänker in Tatary [qualified]; grandmother described as deceased',
     'Isak Badian',None,'Maćka Pawloch','religious husband also signs as naming witness; mother surname and nonnumeric house descriptor qualified'),
    (292,73,'0076','4fd509e5b2deaf318ae1d5bf3b829024a613398d6470c2ba02e104336bfc9611',
     'Dwore Rifka','female','4 October 1878','1878-10-04','5 October 1878','1878-10-05','in der M…dirie [uncertain nonnumeric reading]',
     'Feige Diamantstein','Ekul Weinfeld','Gutspächter in Woloszcza; given name qualified',
     'Josef Diamantenstein','Lea Diamantenstein','Gutsbesitzer in Łąka',
     'Israel Weinfeld',None,'Maćka Pawloch','Wigdor Heller signature at foot of father column is not paternity; Mendel Sussmann signs attendant column; possible prior mother and estate family match not merged'),
    (300,75,'0078','175e7153874be747e95268b3a5273823b29863e1210b33eec139cdda6fa0d091',
     'Berl','male','16 October 1878','1878-10-16','20 October 1878','1878-10-20','20',
     'Chaje Greif','Jacob Herz','Schänker in Woloszcza [qualified]',
     'Hersch Greif','Henie Greif','Grundwirth [qualified]; locality Wyszn… [uncertain]',
     'Chaim Badian','Mendel Sussmann','Maćka Pawloch','Mendel Sussmann signs as witness in attendant column; no inferred identity with other records'),
    (309,78,'0081','0530ccae2f0bb0686a3b59e8fd77c914fcfaa90100b1e713dfb79e328cb030b5',
     'Mendel','male','29 October 1878','1878-10-29','6 November 1878','1878-11-06','233',
     'Feige Kölbel','Mayer Breitbart','Taglöhner in Woloszcza',
     'Wolf Mayer','Rifke Kölbel','both described as deceased in Komarno',
     'Szaje Bohrer','Mendel Sussmann','Maćka Pawloch','witness name qualified; Zade residence; Mendel Sussmann signs attendant column'),
    (357,90,'0093','4532a25d0c6c622fb33d1f1ebb9489efd0fdc502eb1c797bee339054a5fe6f2d',
     'Sure','female','12 December 1878','1878-12-12','14 December 1878','1878-12-14','274',
     'Ruchel Kölbel','Samson Herz','Schänker in Woloszcza',
     'Wolf Mayer','Rifka Karp','grandfather described as deceased in Komarno, Taglöhner; grandmother surname qualified',
     'Samson Herz',None,'Nacha Pawloch','child name qualified (possibly Suwe); religious husband signs as naming witness; no inferred relation to entry 309')
]

def ingest_remaining(c, sid):
    for no,blatt,scan,sha,child,sex,braw,bdate,nraw,ndate,house,mother,husband,hcontext,gf,gm,gcontext,witness,circ,attendant,extra in REMAINING:
        key=f'record:{no}'
        pg,rid=uid('page:'+scan),uid(key)
        row=f'Consecutive entry {no}, Blatt {blatt}'
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',
                  (pg,sid,f'Blatt {blatt}, scan {scan}',URL+f'PL_1_300_1083_{scan}.jpg',sha,'verified',1,'Original full spread and enlarged row inspected.'))
        ceremony='jewish_circumcision' if sex=='male' else 'jewish_naming'
        cp='circumcision' if sex=='male' else 'naming'
        fields={
            'child':(child,None,'qualified' if no in (292,357) else 'clear'),
            'sex':('männlich' if sex=='male' else 'weiblich',sex,'clear'),
            'birth_status':('unehelich','nonmarital birth as recorded','clear'),
            'birth_date':(braw,bdate,'clear'),'birth_locality':('Woloszcza','Voloshcha','clear'),
            'birth_house_column':(house,None,'clear' if house.isdecimal() else 'qualified'),
            cp+'_date':(nraw,ndate,'clear'),cp+'_locality':('Woloszcza','Voloshcha','clear'),
            cp+'_house_column':(house,None,'clear' if house.isdecimal() else 'qualified'),
            'father_column':('[blank; Wigdor Heller signature without paternity statement]' if no==292 else '[blank]',None,'qualified' if no==292 else 'clear'),
            'mother':(mother,None,'qualified' if no==287 else 'clear'),
            'mother_religious_spouse':(husband+' '+hcontext,None,'qualified'),
            'maternal_grandfather':(gf,None,'qualified'),
            'maternal_grandmother':(gm,None,'qualified'),
            'maternal_grandparents_context':(gcontext,None,'qualified'),
            'sandek_or_witness':(witness,None,'qualified'),
            'attendant_column':(attendant+' in Woloszcza [qualified reading]',None,'qualified'),
            'other_context':(extra,None,'qualified'),
        }
        if circ: fields['circumciser']=(circ+' in Łąka',None,'qualified')
        note=('Original register names religious-rite spouse, not biological father; no inferred paternity. '
              'House-column reading retained without asserting same physical building. '+extra)
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',
                  (rid,pg,row,'birth',' | '.join(k+': '+v[0] for k,v in fields.items()),'Latn','qualified',note))
        for k,(raw,norm,quality) in fields.items():
            c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,raw,norm,quality,None))
        b,n=uid(key+':birth'),uid(key+':'+cp)
        for eid,typ,raw,date in [(b,'birth',braw,bdate),(n,ceremony,nraw,ndate)]:
            c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',
                      (eid,typ,raw,date,'day','Gregorian (assumed)','Woloszcza','Voloshcha',None,rid))
        rows=[
            ('child','child','child',child,[b,n],'Given name only; see qualified source reading.'),
            ('mother','mother','mother',mother,[b],'Explicit mother.'),
            ('husband','husband','mother_religious_spouse_reference',husband,[b],hcontext+'; religious rite, not biological father.'),
            ('grandfather','grandfather','maternal_grandfather_reference',gf,[b],gcontext),
            ('grandmother','grandmother','maternal_grandmother_reference',gm,[b],gcontext),
            ('witness','husband' if witness==husband else 'witness','sandek_or_witness',witness,[n],'Witness column; '+extra),
            ('attendant','attendant','naming_attendant_reference',attendant,[n],'Attendant column; name reading qualified.'),
        ]
        if circ: rows.append(('circumciser','circumciser','circumciser',circ,[n],'Circumciser column, Łąka.'))
        if no==292:
            rows.extend([('signature','signature','witness_reference','Wigdor Heller',[b],'Signature only; no paternity asserted.'),
                         ('additional_witness','additional_witness','witness_reference','Mendel Sussmann',[n],'Signature in attendant column.')])
        people={}
        for obs,pkey,role,name,events,context in rows:
            pid,oid=uid(key+':person:'+pkey),uid(key+':observation:'+obs)
            c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2027-01-01','provisional'))
            c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,name,'Latn',None,context))
            actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
            people[obs]=actual
            for kind,status in [('as_written','observed'),('latin_alias','proposed')]:
                c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+kind),actual,oid,name,'Latn',None,kind,status,context))
            for event in events:
                c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(event,oid,role))
        for a,p,target,context in [
            ('mother','mother_of','child','Explicit mother.'),
            ('grandfather','father_of','mother','Explicit maternal parentage.'),
            ('grandmother','mother_of','mother','Explicit maternal parentage.'),
            ('husband','spouse_of','mother','Religious-rite marriage reported; no civil marriage, date or paternity asserted.')
        ]:
            c.execute('INSERT OR IGNORE INTO relationship_assertion VALUES(?,?,?,?,?,?,?,?)',
                      (uid(key+':rel:'+a+':'+target),people[a],p,people[target],b,rid,'observed',context))

if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('pragma foreign_keys=on')
        ingest(c)
