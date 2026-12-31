import importlib.util
from pathlib import Path
import tempfile
import unittest
import os

spec=importlib.util.spec_from_file_location("release_retention",Path(__file__).resolve().parents[1]/"deploy"/"prune_releases.py")
retention=importlib.util.module_from_spec(spec)
spec.loader.exec_module(retention)

class ReleaseRetentionTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.web=Path(self.temp.name)/"web"
        self.web.mkdir()
        self.releases=self.web/"releases"
        self.releases.mkdir()
        self.builds=[]
        for i in range(15):
            p=self.releases/f"{i:07x}"
            p.mkdir()
            for name in retention.REQUIRED:
                (p/name).write_text("reproducible build")
            os.utime(p,(100+i,100+i))
            self.builds.append(p)
        (self.web/"current").symlink_to("releases/"+self.builds[0].name)
        (self.releases/"not-a-revision").mkdir()
        (self.releases/"badbeef").mkdir()
        (self.releases/"f00ba12").symlink_to(self.builds[1],target_is_directory=True)

    def test_dry_run_and_apply_protect_rollback(self):
        self.assertEqual({p.name for p in retention.candidates(self.web,10)},{p.name for p in self.builds[1:5]})
        self.assertEqual(len(retention.prune(self.web,10,2,False)),2)
        self.assertTrue(all(p.exists() for p in self.builds))
        self.assertEqual(len(retention.prune(self.web,10,2,True)),2)
        self.assertEqual(len(retention.prune(self.web,10,40,True)),2)
        self.assertTrue(self.builds[0].is_dir())
        self.assertTrue(all(p.is_dir() for p in self.builds[5:]))
        self.assertTrue((self.releases/"not-a-revision").is_dir())
        self.assertTrue((self.releases/"badbeef").is_dir())
        self.assertTrue((self.releases/"f00ba12").is_symlink())

    def test_refuses_outside_or_invalid_active(self):
        (self.web/"current").unlink()
        (self.web/"current").symlink_to(self.web.parent)
        with self.assertRaises(ValueError):
            retention.prune(self.web,10,40,True)
        self.assertTrue(all(p.exists() for p in self.builds))

    def test_refuses_keep_less_than_two(self):
        with self.assertRaises(ValueError):
            retention.prune(self.web,1,40,True)

if __name__=="__main__":
    unittest.main()
