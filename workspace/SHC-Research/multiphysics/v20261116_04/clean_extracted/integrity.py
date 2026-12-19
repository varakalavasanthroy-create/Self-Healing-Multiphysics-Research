from pathlib import Path,PureWindowsPath
import json,hashlib,os
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def safe(root,relative):
 root=Path(root).resolve();s=str(relative).replace('\\','/')
 if not s or PureWindowsPath(s).drive or s.startswith('/') or any(x=='..' for x in s.split('/')):raise ValueError('Unsafe manifest path')
 p=(root/Path(s)).resolve()
 if not p.is_relative_to(root):raise ValueError('Path escapes root')
 return p
def verify(base=None,workspace=None):
 base=Path(base or Path(__file__).parent);rows=json.loads((base/'BASELINE_RELATIVE.json').read_text());live=workspace or os.environ.get('SHC_VERIFY_LIVE')
 for r in rows:
  if sha(safe(base,r['backup_relative']))!=r['sha256']:raise ValueError('Backup hash mismatch')
  if live and sha(safe(live,r['source_relative']))!=r['sha256']:raise ValueError('Live hash mismatch')
 return {'backups_verified':len(rows),'live_originals_verified':len(rows) if live else 0}
if __name__=='__main__':print(json.dumps(verify()))
