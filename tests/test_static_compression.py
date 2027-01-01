"""Prove the transmitted compressed graph retains the exact canonical JSON bytes."""
import gzip,hashlib,struct,unittest
from pathlib import Path
DIST=Path(__file__).resolve().parents[1]/'dist'
def digest(stream):
 h=hashlib.sha256()
 for chunk in iter(lambda:stream.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
class StaticCompression(unittest.TestCase):
 def test_exact_graph(self):
  plain=DIST/'data.json';compressed=DIST/'data.json.gz'
  self.assertTrue(plain.is_file());self.assertTrue(compressed.is_file())
  with plain.open('rb') as f,gzip.open(compressed,'rb') as z:self.assertEqual(digest(f),digest(z))
  self.assertLess(compressed.stat().st_size,plain.stat().st_size)
  with compressed.open('rb') as f:header=f.read(10)
  self.assertEqual(header[:3],b'\x1f\x8b\x08')
  self.assertEqual(struct.unpack('<I',header[4:8])[0],0)
  self.assertFalse(header[3]&0x08,'gzip header must not contain source filename')
if __name__=='__main__':unittest.main()
