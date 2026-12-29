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

if __name__=="__main__":unittest.main()
