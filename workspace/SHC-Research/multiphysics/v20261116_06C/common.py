from pathlib import Path,PureWindowsPath
import hashlib,json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OLD=ROOT/'multiphysics/v20261116_06B'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def save(p,d):Path(p).write_text(json.dumps(d,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x)))
def safe(root,s):
 s=str(s).replace('\\','/');root=Path(root).resolve()
 if PureWindowsPath(s).drive or s.startswith('/') or '..' in s.split('/'):raise ValueError('Unsafe relative path')
 p=(root/s).resolve()
 if not p.is_relative_to(root):raise ValueError('Root escape')
 return p
