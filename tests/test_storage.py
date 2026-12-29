"""The version-controlled SQL stream must recover the same graph and UUIDs."""
import hashlib
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from dump import dump, LIMIT
from restore import restore

class StorageTest(unittest.TestCase):
    def test_roundtrip(self):
        expected=ROOT/"data/sql"
        parts=sorted(expected.glob("*.sql"))
        self.assertTrue(parts)
        self.assertTrue(all(p.stat().st_size<=LIMIT for p in parts))
        with tempfile.TemporaryDirectory() as directory:
            base=Path(directory)
            db=base/"fresh.sqlite"
            restore(db)
            with sqlite3.connect(db) as c:
                self.assertEqual(c.execute("PRAGMA integrity_check").fetchone(),("ok",))
                self.assertIsNone(c.execute("PRAGMA foreign_key_check").fetchone())
                self.assertGreater(c.execute("SELECT count(*) FROM person").fetchone()[0],0)
            # Entire stream equality proves preservation of UUIDs, observations,
            # citations, identity decisions, all schema and indexes.
            dump(db,base/"sql")
            actual=sorted((base/"sql").glob("*.sql"))
            self.assertEqual([p.name for p in parts],[p.name for p in actual])
            for a,b in zip(parts,actual):
                self.assertEqual(hashlib.sha256(a.read_bytes()).hexdigest(),hashlib.sha256(b.read_bytes()).hexdigest(),a.name)
            before=hashlib.sha256(db.read_bytes()).hexdigest()
            restore(db)
            self.assertEqual(before,hashlib.sha256(db.read_bytes()).hexdigest())

    def test_complete_museum_marriage_volume(self):
        with tempfile.TemporaryDirectory() as directory:
            db=Path(directory)/"fresh.sqlite"
            restore(db)
            with sqlite3.connect(db) as c:
                sid=c.execute("SELECT id FROM source WHERE archive_ref='Voloshcha museum 2-19'").fetchone()[0]
                self.assertEqual(c.execute("SELECT count(*),sum(expected_rows) FROM page WHERE source_id=?",(sid,)).fetchone(),(50,285))
                self.assertEqual(c.execute("SELECT count(*) FROM page WHERE source_id=? AND status='non_record'",(sid,)).fetchone()[0],3)
                self.assertEqual(c.execute("SELECT count(*) FROM record r JOIN page p ON p.id=r.page_id WHERE p.source_id=?",(sid,)).fetchone()[0],285)
                rid='94cf76a4-aed9-54ac-8235-d81e7139649a'
                ids={r[0] for r in c.execute("SELECT id FROM observation WHERE source_record_id=?",(rid,))}
                self.assertEqual(len(ids),9)
                self.assertTrue({'cebf9081-6001-56c8-8717-b10717dce94b','79d07535-25ad-50ec-a299-e946de617fa3','b956fe15-c5ed-5fb7-9f42-12efd138db8c','9dae885e-1dee-5284-bd5c-e9e83f8c2c7b','26386994-64e0-591c-bc49-216b514e958c','ac435969-032d-509a-8aba-807ff5ae90e8','3560eee1-e6b4-549f-bc52-a05bfbba32d1','cc16dc19-706b-5cf9-8934-9eee77a32273'}.issubset(ids))
                self.assertIsNone(c.execute("SELECT observation_id,kind FROM name_form WHERE observation_id IN (SELECT id FROM observation WHERE source_record_id=?) GROUP BY observation_id,kind HAVING count(*)>1",(rid,)).fetchone())
                self.assertEqual(c.execute("SELECT count(*) FROM relationship_assertion WHERE record_id=?",(rid,)).fetchone()[0],9)

if __name__=="__main__":unittest.main()
