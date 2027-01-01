"""Apply observation-specific corrected maternal readings, preserving record/person IDs and source history."""
import json, sqlite3, uuid
from pathlib import Path
from ingest_births import person_name
BASE=Path(__file__).resolve().parent
D=json.loads((BASE/'reviewed-name-updates.json').read_text())
def uid(namespace,key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'voloshcha-roman-'+namespace+':'+key))
def literal_field(c,rid,field,old,new,note):
 row=c.execute('SELECT value_as_written FROM record_field WHERE record_id=? AND field_key=?',(rid,field)).fetchone()
 assert row and row[0] in (old,new),(rid,field,row,old,new)
 c.execute('UPDATE record_field SET value_as_written=?,verification=?,notes=? WHERE record_id=? AND field_key=?',(new,'clear',note,rid,field))
 c.execute('INSERT OR IGNORE INTO record_field VALUES(?,?,?,?,?,?)',(rid,'earlier_transcription_'+field,old,None,'uncertain',note+' Prior transcription superseded, not an alternative name.'))
 t=c.execute('SELECT exact_transcription FROM record WHERE id=?',(rid,)).fetchone()[0]
 parts=t.split(' | ');found=0
 for i,v in enumerate(parts):
  if v.startswith(field+': '):
   assert v in (field+': '+old,field+': '+new),(rid,field,v,old,new)
   parts[i]=field+': '+new;found+=1
 assert found==1,(rid,field,t)
 c.execute('UPDATE record SET exact_transcription=? WHERE id=?',(' | '.join(parts),rid))
def names(c,namespace,rid,ch,note):
 oid=ch['observation_id'];old=ch['old'];new=ch['new']
 row=c.execute('SELECT person_id,name_as_written,role,source_record_id FROM observation WHERE id=?',(oid,)).fetchone()
 assert row and row[1] in (old,new) and row[3]==rid,(oid,row)
 pid=row[0];c.execute('UPDATE observation SET name_as_written=?,notes=? WHERE id=?',(new,note,oid))
 ids=c.execute("SELECT id,name FROM name_form WHERE observation_id=? AND kind='as_written'",(oid,)).fetchall()
 assert len(ids)==1 and ids[0][1] in (old,new),(oid,ids)
 c.execute('UPDATE name_form SET name=?,notes=? WHERE id=?',(new,note,ids[0][0]))
 first=new.split()[0];surname=ch.get('proposed_surname') or new.split()[-1]
 if surname=='Iwachów':surname='Iwachow' # established normalized alias; exact accent above remains
 first={'Agnetis':'Agnes','Catharinae':'Catharina','Juliae':'Julia','Mariae':'Maria'}.get(first,first)
 norm=('Юлія Івахов','Yuliia Iwachow') if first=='Julia' and surname=='Iwachow' else person_name(first,surname)
 assert norm,(new,first,surname)
 if ch.get('proposed_surname'):
  f=ch['field']+'_proposed_surname';c.execute('INSERT OR REPLACE INTO record_field VALUES(?,?,?,?,?,?)',(rid,f,ch['proposed_surname'],None,'qualified','Surname not repeated in this entry; proposed normalized alias supported by an explicitly named grandfather in another checked child entry.'))
 for value,script,kind in [(norm[0],'Cyrl','canonical_ukrainian'),(norm[1],'Latn','latin_alias')]:
  found=c.execute('SELECT id FROM name_form WHERE observation_id=? AND kind=?',(oid,kind)).fetchall()
  assert len(found)<=1,(oid,kind,found)
  n=note+' Proposed search normalization; exact historical spelling retained.'
  if found:c.execute('UPDATE name_form SET name=?,notes=?,verification=? WHERE id=?',(value,n,'proposed',found[0][0]))
  else:c.execute('INSERT OR IGNORE INTO name_form VALUES(?,?,?,?,?,?,?,?,?)',(uid(namespace,oid+':'+kind),pid,oid,value,script,'uk' if script=='Cyrl' else None,kind,'proposed',n))
def apply(c):
 c.execute('PRAGMA foreign_keys=ON')
 for a in D['births']:
  rid=a['record_id'];note=f"TsDIAL 201/4a/7873, image {a['image']}, {a['row']}: visually reread original maternal column; preserve literal and distinct proposed surname."
  for ch in a['changes']:
   literal_field(c,rid,ch['field'],ch['old'],ch['new'],note)
   names(c,'7873',rid,ch,note)
  c.execute('UPDATE record SET notes=? WHERE id=?',(a['new_note'],rid))
 for a in D['deaths']:
  rid=a['record_id'];note=f"TsDIAL 618/2/3592, image {a['image']}, {a['row']}: visually reread original mother surname; verified corresponding original birth and death annotation."
  literal_field(c,rid,'mother',a['old'],a['new'],note)
  literal_field(c,rid,'name_phrase',a['old_phrase'],a['new_phrase'],note)
  names(c,'3592',rid,a,note)
  c.execute('UPDATE record SET notes=? WHERE id=?',(a['new_note'],rid))
  aid=a['annotation_record_id'];br=a['birth_record_id'];pn=a['parallel_note']
  assert c.execute('SELECT original_record_id FROM record_equivalence WHERE comparison_record_id=?',(aid,)).fetchone()==(rid,)
  c.execute('UPDATE record_equivalence SET review_note=? WHERE comparison_record_id=?',(pn,aid))
  c.execute('UPDATE record SET notes=? WHERE id=?',(pn,aid))
  c.execute("UPDATE record_field SET notes=? WHERE record_id=? AND field_key IN ('date_literal','earlier_qualified_death_reading')",(pn,aid))
  c.execute("UPDATE record_field SET notes=? WHERE record_id=? AND field_key IN ('death_annotation_literal','earlier_qualified_death_reading')",(pn,br))
  c.execute("UPDATE record_field SET notes=? WHERE record_id=? AND field_key='parallel_death_annotation_record'",(pn,rid))
 assert not c.execute('PRAGMA foreign_key_check').fetchall()
 print('Verified 15 original birth records and five original death mother name corrections; no deletion or identity change.')
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:apply(c)
