from pathlib import Path,PureWindowsPath
import json,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];C=ROOT/'multiphysics/v20261116_06C';B=ROOT/'multiphysics/v20261116_06B'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def save(p,d):Path(p).write_text(json.dumps(d,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v)))
def safe(root,s):
 s=str(s).replace('\\','/');root=Path(root).resolve()
 if PureWindowsPath(s).drive or s.startswith('/') or '..' in s.split('/'):raise ValueError('Unsafe path')
 p=(root/s).resolve()
 if not p.is_relative_to(root):raise ValueError('Root escape')
 return p
def csvout(name,rows):
 import csv
 with (HERE/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
