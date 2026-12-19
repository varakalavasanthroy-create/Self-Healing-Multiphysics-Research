"""Portable backup verification; live originals are optional, never implicit."""
from pathlib import Path
import hashlib,json,os
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def verify(base=None,workspace=None):
 base=Path(base or Path(__file__).parent);rows=json.loads((base/'BASELINE_RELATIVE.json').read_text())
 live=workspace or os.environ.get('SHC_VERIFY_LIVE')
 for r in rows:
  assert sha(base/r['backup_relative'])==r['sha256'],r
  if live:assert sha(Path(live)/r['source_relative'])==r['sha256'],r
 return {'backups_verified':len(rows),'live_originals_verified':len(rows) if live else 0}
if __name__=='__main__':print(json.dumps(verify()))
