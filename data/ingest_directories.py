"""Index visually verified local entries from dated Greek Catholic and Galician provincial directories, 1830–48."""
from pathlib import Path
import json,sqlite3,uuid
BASE=Path(__file__).resolve().parent
PREFIX='voloshcha-annual-directory-1830-1843:'
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,PREFIX+k))
JANOWSKI='44b59f11-2912-5698-a60f-12c32c3b14d0'
CANTOR='a609298f-6626-582d-bb6e-39d1364e9585'

def ingest(c):
    rows=json.loads((BASE/'transcriptions'/'directory-1830-1848.json').read_text())
    assert len(rows)==18
    # Janowski is directly documented as this parish's priest in contemporary registers.
    assert c.execute("SELECT count(*) FROM observation WHERE person_id=? AND name_as_written LIKE '%Janowski%Paroch%'",(JANOWSKI,)).fetchone()[0]>0
    for r in rows:
        y=r['year'];series=r['series'];kind=r['kind'];key=f'{series}:{y}';source=uid(key);pg=uid(key+':'+r['pdf_page']);rid=uid(key+':'+kind);eid=uid(key+':'+kind+':event')
        title=r['title']
        ref=f'{title} — Voloshcha entry';repository='Jagiellonian Digital Library' if series=='greek' else 'Małopolskie Towarzystwo Genealogiczne'
        url=r['url'];pdfpage=r['pdf_page'].split('–')[0];locator=f'Printed p. {r["printed_page"]}; PDF page {r["pdf_page"]}'
        c.execute('INSERT OR IGNORE INTO source VALUES(?,?,?,?,?,?,?,?)',(source,ref,title,url,r['artifact_sha256'],'original','Latn',f'{repository}; historical printed source; link only, no scan published.'))
        c.execute('INSERT OR IGNORE INTO page VALUES(?,?,?,?,?,?,?,?)',(pg,source,locator,url+'#page='+pdfpage,r['page_sha256'],'verified',1,'Voloshcha entry visually checked against original printed scan; other villages outside scope. Page hash is local rendered image; where two-page entry, link begins on first page.'))
        note=(r.get('interpretation') or r.get('note'))+' The date is the directory year, not a precise event or date of taking office.'
        c.execute('INSERT OR IGNORE INTO record VALUES(?,?,?,?,?,?,?,?)',(rid,pg,'Voloshcha entry',kind,r['exact_text'],'Latn','clear',note))
        c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,kind,y,y,'year','Gregorian (assumed)','Wołoszcza','Voloshcha',None,rid))
        for k,v in r['fields'].items():
            verification='qualified' if k=='conflicting_priest_name' else 'clear'
            c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,k,str(v),str(v),verification,note))
        for m in r['people']:
            identity=m['key'];role=m['role'];oid=uid(key+':'+kind+':'+role+':'+identity)
            if identity=='Michael Janowski':
                pid=JANOWSKI;context='Existing parish priest identity confirmed by explicit parish role and original vital-register references.'
            else:
                pid=uid('person:'+identity)
                context='Same named office-holder in consecutive directory editions at Voloshcha; linked across parish patron and estate holder only where exact corresponding personal name, title, locality and overlapping years support it. No kinship, ownership transfer or residence inferred.'
                if identity=='Michael Iwanowski':context='Printed Iwanowski; prior and later original sources give Janowski, with matching reported birth/ordination years. Separate provisional observation pending reconciliation, not a proven distinct person.'
                if identity=='Onuphrius Czajka':context='Same named school adjunct in 1833, 1835, 1837. Possible identity with contemporaneous church cantor Onufrius Czayka at house 96, but kept provisional pending explicit corroboration.'
                c.execute('INSERT OR IGNORE INTO person VALUES(?,?,?,NULL)',(pid,'2026-12-31T00:00:00Z','provisional'))
            c.execute('INSERT OR IGNORE INTO observation VALUES(?,?,?,?,?,?,?,?)',(oid,rid,pid,role,m['raw'],'Latn',None,context))
            actual=c.execute('SELECT person_id FROM observation WHERE id=?',(oid,)).fetchone()[0]
            for name,script,form,language,verification in ((m['raw'],'Latn','as_written',None,'observed'),(m['latin'],'Latn','latin_alias',None,'proposed'),(m['ukrainian'],'Cyrl','canonical_ukrainian','uk','proposed')):
                c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(oid+':'+form),actual,oid,name,script,language,form,verification,context))
            c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,role))
    assert not c.execute('pragma foreign_key_check').fetchall()

if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
        c.execute('pragma foreign_keys=ON');ingest(c)
