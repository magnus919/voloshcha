"""Correct two exact mistaken identity targets while preserving historic IDs and decisions."""
import sqlite3,json
from pathlib import Path
BASE=Path(__file__).resolve().parent
D=json.loads((BASE/'reviewed-h86-restorations.json').read_text())
def apply(c):
 c.execute('PRAGMA foreign_keys=ON')
 rid=D['record'];child=D['child']
 for p in D['pairs']:
  oid,old,new,role,lit,relation,prior,predicate=[p[k] for k in ('oid','old','restore','role','literal','relation','prior','predicate')]
  obs=c.execute('SELECT person_id,source_record_id,role,name_as_written FROM observation WHERE id=?',(oid,)).fetchone()
  assert obs and obs[0] in (old,new) and obs[1:]==(rid,role,lit),(oid,obs)
  status=c.execute('SELECT status,redirected_to FROM person WHERE id=?',(new,)).fetchone()
  assert status in (('redirected',old),('provisional',None)),(new,status)
  assert not c.execute('SELECT 1 FROM person WHERE redirected_to=?',(new,)).fetchall(),new
  assert c.execute('SELECT subject_person_id,predicate,object_person_id,record_id FROM relationship_assertion WHERE id=?',(relation,)).fetchone() in ((old,predicate,child,rid),(new,predicate,child,rid))
  assert c.execute('SELECT source_observation_id,candidate_person_id,disposition FROM identity_decision WHERE id=?',(prior,)).fetchone() in ((oid,old,'accepted'),(oid,old,'superseded'))
  assert c.execute('SELECT id FROM observation WHERE person_id=?',(new,)).fetchall() in ([],[(oid,)])
  c.execute("UPDATE person SET status='provisional',redirected_to=NULL WHERE id=?",(new,))
  c.execute('UPDATE observation SET person_id=? WHERE id=?',(new,oid))
  assert not c.execute('SELECT 1 FROM name_form WHERE observation_id=? AND person_id NOT IN (?,?)',(oid,old,new)).fetchall()
  c.execute('UPDATE name_form SET person_id=? WHERE observation_id=?',(new,oid))
  c.execute('UPDATE relationship_assertion SET subject_person_id=? WHERE id=?',(new,relation))
  c.execute("UPDATE identity_decision SET disposition='superseded' WHERE id=?",(prior,))
  assert c.execute('SELECT id FROM observation WHERE person_id=?',(new,)).fetchall()==[(oid,)]
  assert not c.execute('SELECT 1 FROM relationship_assertion WHERE record_id=? AND (subject_person_id=? OR object_person_id=?)',(rid,old,old)).fetchall()
  assert c.execute('SELECT count(*) FROM observation WHERE person_id=?',(old,)).fetchone()==(2,),old
 assert not c.execute('PRAGMA foreign_key_check').fetchall()
 print('Restored two original distinct h86 parent IDs; preserved all citations and prior decisions.')
if __name__=='__main__':
 with sqlite3.connect(BASE/'voloshcha.sqlite') as c:apply(c)
