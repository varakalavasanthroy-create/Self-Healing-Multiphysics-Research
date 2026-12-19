from pathlib import Path,PureWindowsPath
import json,hashlib,csv
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];C2=ROOT/'multiphysics/v20261116_06C2';TI=ROOT/'multiphysics/toolchain_integration_20261116_01';B=ROOT/'multiphysics/v20261116_06B'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for a in iter(lambda:f.read(1048576),b''):h.update(a)
 return h.hexdigest()
def load(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,obj):Path(p).write_text(json.dumps(obj,indent=2,default=lambda a:a.item() if hasattr(a,'item') else str(a)),encoding='utf-8')
def safe(root,s):
 s=str(s).replace('\\','/');root=Path(root).resolve()
 if s.startswith('/') or PureWindowsPath(s).drive or '..' in s.split('/') or ':' in s:raise ValueError('Unsafe relative path')
 p=(root/s).resolve()
 if not p.is_relative_to(root):raise ValueError('Outside root')
 return p
def csvout(name,rows):
 with (HERE/name).open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
