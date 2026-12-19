"""Stage 6C4 utilities. All generated evidence is confined to this increment."""
import csv, hashlib, json, os, pathlib, sys, datetime
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parent.parent
PRIOR=HERE.parent/'v20261116_06C3'
EXE=pathlib.Path('C:/Program Files/ANSYS Inc/v261/ansys/bin/winx64/ANSYS261.exe')
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def load(p):return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def save(p,v):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 def default(a):
  if type(a).__module__.startswith('numpy') and hasattr(a,'item'):return a.item()
  raise TypeError('Unsupported JSON type: '+str(type(a)))
 s=json.dumps(v,indent=2,allow_nan=False,default=default)
 with p.open('x',encoding='utf-8') as f:f.write(s)
def csvout(p,rows):
 rows=list(rows)
 if not rows:raise ValueError('Do not create empty numerical tables')
 with pathlib.Path(p).open('x',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def safe(root,relative):
 s=str(relative).replace('\\','/');parts=pathlib.PurePosixPath(s)
 if parts.is_absolute() or ':' in s or '..' in parts.parts:raise ValueError('Unsafe manifest path')
 p=(pathlib.Path(root)/pathlib.Path(*parts.parts)).resolve()
 if not p.is_relative_to(pathlib.Path(root).resolve()):raise ValueError('Outside root')
 return p
def note(p,s):
 with pathlib.Path(p).open('x',encoding='utf-8') as f:f.write(s)
