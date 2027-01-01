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
    assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('pragma foreign_keys=on')
        ingest(c)
