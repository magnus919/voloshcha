"""Visually corrected four source-specific parent columns, preserving each source and prior reading."""
import sqlite3,json
from pathlib import Path
BASE=Path(__file__).resolve().parent
D=json.loads((BASE/'reviewed-house104-name-updates.json').read_text())
def apply(c):
 c.execute('PRAGMA foreign_keys=ON')
 for a in D:
  rid=a['record_id'];note=f"TsDIAL 201/4a/{a['book']}, image {a['image']}, {a['row']}: visually reread parents against original and certified family entries at house 104. Historical spelling held separate from proposed normalized alias."
  for ch in a['changes']:
   field,old,new,oid,verification=[ch[k] for k in ('field','old','new','observation_id','verification')]
   row=c.execute('SELECT value_as_written FROM record_field WHERE record_id=? AND field_key=?',(rid,field)).fetchone();assert row and row[0] in (old,new),(rid,field,row)
   c.execute('UPDATE record_field SET value_as_written=?,verification=?,notes=? WHERE record_id=? AND field_key=?',(new,verification,note,rid,field))
   c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'earlier_transcription_'+field,old,None,'uncertain',note+' Earlier transcription superseded, not an alternate name.'))
   t=c.execute('SELECT exact_transcription FROM record WHERE id=?',(rid,)).fetchone()[0];parts=t.split(' | ');found=0
   for i,v in enumerate(parts):
    if v.startswith(field+': '):
     assert v in (field+': '+old,field+': '+new),(rid,field,v)
     parts[i]=field+': '+new;found+=1
   assert found==1,(rid,field,t)
   c.execute('UPDATE record SET exact_transcription=? WHERE id=?',(' | '.join(parts),rid))
   obs=c.execute('SELECT name_as_written,source_record_id,role FROM observation WHERE id=?',(oid,)).fetchone();assert obs and obs[0] in (old,new) and obs[1:]==(rid,ch['role']),(oid,obs)
   c.execute('UPDATE observation SET name_as_written=? WHERE id=?',(new,oid))
   ids=c.execute("SELECT id,name FROM name_form WHERE observation_id=? AND kind='as_written'",(oid,)).fetchall();assert len(ids)==1 and ids[0][1] in (old,new),(oid,ids)
   c.execute('UPDATE name_form SET name=?,notes=? WHERE id=?',(new,note,ids[0][0]))
   for kind,(previous,replacement) in ch['aliases'].items():
    ids=c.execute('SELECT id,name FROM name_form WHERE observation_id=? AND kind=?',(oid,kind)).fetchall();assert len(ids)==1 and ids[0][1] in (previous,replacement,*(['Ahafiia Żywczyn'] if oid=='5b1b64ea-110b-54c1-a66a-3eb1b5db674e' and kind=='latin_alias' else [])),(oid,kind,ids)
    c.execute('UPDATE name_form SET name=?,notes=?,verification=? WHERE id=?',(replacement,note+' Proposed search alias, not original spelling.','proposed',ids[0][0]))
 assert not c.execute('PRAGMA foreign_key_check').fetchall()
 print('Corrected four bounded house 104 parent columns; all original IDs preserved.')
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:apply(c)
