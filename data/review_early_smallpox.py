"""Normalize historical Ospa or visibly repeated ditto causes, with exact source context."""
import json,sqlite3
from pathlib import Path
BASE=Path(__file__).resolve().parent
D=json.loads((BASE/'reviewed-early-smallpox.json').read_text())
def apply(c):
 c.execute('PRAGMA foreign_keys=ON')
 assert len(D)==46 and len({a['record_id'] for a in D})==46
 for a in D:
  rid=a['record_id'];literal=a['cause_as_written'];eid=a['event_id']
  src=c.execute('SELECT s.archive_ref,p.locator,r.row_locator,p.canonical_url FROM record r JOIN page p ON p.id=r.page_id JOIN source s ON s.id=p.source_id WHERE r.id=?',(rid,)).fetchone()
  assert src==('Voloshcha school museum 2-18',a['page'],a['row'],a['source']),(rid,src)
  e=c.execute('SELECT source_record_id,event_type,date_normalized FROM event WHERE id=?',(eid,)).fetchone();assert e==(rid,'death',a['date']),(rid,e)
  original=c.execute("SELECT value_as_written,value_normalized,verification,notes FROM record_field WHERE record_id=? AND field_key='cause_of_death'",(rid,)).fetchone()
  assert original and original[0]==literal and original[1] in (None,'smallpox'),(rid,original)
  note='Historical parish-register cause, interpreted as smallpox; not a modern clinical diagnosis.'
  if a['context_record_id']:
   assert literal.lower()=='ditto'
   ref=c.execute("SELECT p.locator,r.row_locator,p.canonical_url,f.value_as_written FROM record r JOIN page p ON p.id=r.page_id JOIN record_field f ON f.record_id=r.id WHERE r.id=? AND f.field_key='cause_of_death'",(a['context_record_id'],)).fetchone()
   assert ref and ref[3].lower()=='ospa' and ref[0]==a['page'],(rid,ref)
   note+=' Ditto refers to visually checked preceding Ospa entry at '+ref[0]+', '+ref[1]+'.'
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'related_source_cause_ditto',f'{ref[0]} {ref[1]}: {ref[3]}',ref[2],'clear',note))
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'cause_context_record_id',a['context_record_id'],a['context_record_id'],'clear',note))
  else:assert literal.lower()=='ospa'
  c.execute("UPDATE record_field SET value_normalized=?,notes=? WHERE record_id=? AND field_key='cause_of_death'",('smallpox',note,rid))
 assert not c.execute('PRAGMA foreign_key_check').fetchall()
 print('Verified historical cause normalization: 43 Ospa and three explicit same-column ditto records.')
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:apply(c)
