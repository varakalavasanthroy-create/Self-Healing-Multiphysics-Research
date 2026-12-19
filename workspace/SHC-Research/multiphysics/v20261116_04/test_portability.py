import unittest,tempfile,json
from pathlib import Path
from integrity import verify,safe,sha
class Portable(unittest.TestCase):
 def fixture(self,sep='/'):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);r=Path(t.name);(r/'sub').mkdir();(r/'sub/a').write_bytes(b'fixture');(r/'BASELINE_RELATIVE.json').write_text(json.dumps([{'backup_relative':'sub'+sep+'a','source_relative':'sub'+sep+'a','sha256':sha(r/'sub/a')}]));return r
 def test_windows(self):self.assertEqual(verify(self.fixture('\\'))['backups_verified'],1)
 def test_posix(self):self.assertEqual(verify(self.fixture('/'))['backups_verified'],1)
 def test_live_both_forms(self):
  for sep in ['\\','/']:
   with self.subTest(separator=sep):
    r=self.fixture(sep);self.assertEqual(verify(r,r)['live_originals_verified'],1)
 def test_traversal_and_absolute(self):
  for s in ['../a','sub/../../a','sub\\..\\..\\a','C:\\a','/tmp/a','\\\\server\\share\\a','C:a']:
   with self.subTest(s=s),self.assertRaises(ValueError):safe(self.fixture(),s)
 def test_missing(self):
  r=self.fixture();(r/'sub/a').unlink()
  with self.assertRaises(FileNotFoundError):verify(r)
 def test_mutation(self):
  r=self.fixture();(r/'sub/a').write_bytes(b'mutated')
  with self.assertRaises(ValueError):verify(r)
if __name__=='__main__':unittest.main(verbosity=2)
