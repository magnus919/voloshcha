"""Index the two local agricultural circles in the 1921 aggregate organization list."""
import sqlite3,uuid
from pathlib import Path
BASE=Path(__file__).resolve().parent
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-agricultural-circles:'+k))
def ingest(c):
    sid=uid('source');pg=uid('page');url='https://bc.wbp.lublin.pl/Content/29245/5940c-1919-1921.pdf'
    citation=url+'#page=123';ref='Małopolskie Towarzystwo Rolnicze 1922 — aggregate agricultural circles'
    title='Małopolskie Towarzystwo Rolnicze (15 VII 1919–31 XII 1921), Kraków, 1922, organizational status as of 31 December 1921, p. 121, Sambor district'
    c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(sid,ref,title,url,'3d385bd591d4eee2aa50ab72aeabd2e5975bf7d6f83f34ecc20eba43bf5c2bf0','original','Latn','Original published organization directory; cover, section date (PDF p.85), and local rows visually checked.'))
    c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,sid,'Printed p.121, Sambor district, entries 40–41',citation,'942281b1c7d93ca352b0708204011b30edee70671cc9c4bbd01b996ce1e7fb1e','verified',1,'Only the two local entries; no member names or other localities are indexed.'))
    for n,local,norm in [(40,'Wołoszcza','Voloshcha'),(41,'Zady','Zady')]:
        rid=uid(f'record:{n}');eid=uid(f'event:{n}');row=f'Okręg Sambor, Kółko rolnicze, entry {n}'
        raw=f'Okręg Sambor. Kółko rolnicze: {n}. {local}'
        note='Listed agricultural circle in the organization directory as of 31 December 1921 (section heading PDF p.85). No member names, membership counts, founding date, land or building ownership, or numbered house are stated. Entry number is a list position, not a house number.'
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,row,'agricultural_association_directory',raw,'Latn','clear',note))
        c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'agricultural_association_directory','1921-12-31','1921-12-31','day','Gregorian',local,norm,None,rid))
        fields={'organization_as_written':'Małopolskie Towarzystwo Rolnicze','unit_type_as_written':'Kółko rolnicze','district_as_written':'Okręg Sambor','list_position':n,'locality_as_written':local,'directory_as_of':'1921-12-31','publication_year':'1922','section_date_citation':url+'#page=85','scope':'aggregate directory listing; no individuals or houses'}
        for k,v in fields.items():c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,str(v),str(v),'clear',None))
    assert not c.execute('pragma foreign_key_check').fetchall()
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('PRAGMA foreign_keys=ON');ingest(c)
