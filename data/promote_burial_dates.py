"""Promote reviewed literal burial columns to events for explicit Voloshcha entries.
No inferred burial place, date, house, or identity. Original source record remains canonical.
"""
import csv,sqlite3,uuid,datetime,re
from pathlib import Path
BASE=Path(__file__).parent
MANIFEST=BASE/'burial_event_review.tsv'
MONTHS=dict(zip(('Januarii','Februarii','Martii','Aprilis','Maii','Junii','Julii','Augusti','Septembris','Octobris','Novembris','Decembris'),range(1,13)))
MONTHS.update(Maji=5,**{'7bris':9,'8bris':10,'9bris':11,'10bris':12})
def full_date(literal, normalized,death):
    m=re.fullmatch(r'(\d+) (\w+)(?: (\d{4}))?',literal)
    assert m,literal
    day,month,year=m.groups()
    date=datetime.date.fromisoformat(normalized)
    assert int(day)==date.day and MONTHS[month]==date.month
    if year: assert int(year)==date.year
    else: assert date.year==death.year or (death.month==12 and date.month==1 and date.year==death.year+1)
    assert 0<=(date-death).days<=7
def event_id(rid):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-burial:'+rid))
def apply(c):
    c.execute('PRAGMA foreign_keys=ON')
    rows=list(csv.DictReader(MANIFEST.open(),delimiter='\t'))
    assert len(rows)==349 and len({r['record_id'] for r in rows})==349
    files={}
    for r in rows:
        rid=r['record_id'];loc=r['page_locator'];vol=r['volume']
        assert vol in ('955','956') and re.fullmatch(r'Image \d+',loc)
        query=c.execute("""SELECT f.value_as_written,f.value_normalized,f.verification,e.date_normalized,e.calendar,e.locality_normalized,o.id,o.person_id,s.archive_ref,p.locator,r.row_locator
            FROM record_field f JOIN record r ON r.id=f.record_id JOIN page p ON p.id=r.page_id JOIN source s ON s.id=p.source_id
            JOIN event e ON e.source_record_id=r.id AND e.event_type='death'
            JOIN observation o ON o.source_record_id=r.id AND o.role='deceased'
            WHERE r.id=? AND f.field_key='burial_literal'""",(rid,)).fetchall()
        assert len(query)==1,(rid,query)
        literal,date,verification,death,calendar,locality,oid,pid,ref,page,row=query[0]
        assert (literal,date,death,ref,page,row)==(r['burial_literal'],r['burial_date'],r['death_date'],r['archive_ref'],loc,r['row_locator'])
        assert verification=='clear' and locality=='Voloshcha' and calendar=='Gregorian (assumed)'
        full_date(literal,date,datetime.date.fromisoformat(death))
        filename=BASE/'transcriptions'/f"tsdial-201-4a-{vol}-deaths-img{loc.split()[1]}.tsv"
        if filename not in files: files[filename]={x['row']:x for x in csv.DictReader(filename.open(),delimiter='\t')}
        raw=files[filename][row];assert (raw['burial_literal'],raw['burial_normalized'],raw['date_normalized'])==(literal,date,death)
        eid=event_id(rid)
        existing=c.execute("""SELECT e.id,e.date_normalized,e.source_record_id FROM event e
            JOIN event_participation ep ON ep.event_id=e.id JOIN observation o ON o.id=ep.observation_id
            WHERE e.event_type='burial' AND o.person_id=? AND ep.role='deceased'""",(pid,)).fetchall()
        assert not existing or existing==[(eid,date,rid)],(pid,existing)
        c.execute('INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,?,?,?,?,?)',(eid,'burial',literal,date,'day',calendar,None,None,None,rid))
        assert c.execute('SELECT event_type,date_original,date_normalized,source_record_id,locality_normalized,house_number_original FROM event WHERE id=?',(eid,)).fetchone()==('burial',literal,date,rid,None,None)
        c.execute('INSERT OR IGNORE INTO event_participation VALUES(?,?,?)',(eid,oid,'deceased'))
    assert not c.execute('PRAGMA foreign_key_check').fetchall()
    print('Verified 349 explicit burial events; no new people or source records, no burial place/house inferred.')
if __name__=='__main__':
    with sqlite3.connect(BASE/'voloshcha.sqlite') as c:apply(c)
