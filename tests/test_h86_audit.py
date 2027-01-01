import unittest,json,sqlite3
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]/'data'
class H86Audit(unittest.TestCase):
 def test_withdrawal_audit(self):
  manifest=json.loads((BASE/'reviewed-h86-restorations.json').read_text())
  with sqlite3.connect(BASE/'voloshcha.sqlite') as c:
   for p in manifest['pairs']:
    old=c.execute('SELECT disposition FROM identity_decision WHERE id=?',(p['prior'],)).fetchone()
    self.assertEqual(old,('superseded',))
    rows=c.execute('SELECT id,disposition FROM identity_decision WHERE supersedes_id=?',(p['prior'],)).fetchall()
    self.assertEqual(len(rows),1);self.assertEqual(rows[0][1],'rejected')
    self.assertEqual(c.execute("SELECT count(*) FROM decision_evidence WHERE decision_id=? AND stance='contradicts'",(rows[0][0],)).fetchone(),(3,))
    self.assertEqual(c.execute('SELECT status,redirected_to FROM person WHERE id=?',(p['restore'],)).fetchone(),('provisional',None))
    self.assertEqual(c.execute('SELECT person_id FROM observation WHERE id=?',(p['oid'],)).fetchone(),(p['restore'],))
    self.assertEqual(c.execute('SELECT count(*) FROM name_form WHERE observation_id=? AND person_id<>?',(p['oid'],p['restore'])).fetchone(),(0,))
if __name__=='__main__':unittest.main()
