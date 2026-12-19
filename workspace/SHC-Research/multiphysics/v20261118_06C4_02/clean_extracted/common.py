"""Read-only native-operator continuation; prior scientific increments immutable."""
import os,pathlib,json,hashlib,csv,sys,datetime
os.environ.setdefault('OPENBLAS_NUM_THREADS','2');os.environ.setdefault('OMP_NUM_THREADS','2')
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parent.parent;PRIOR=HERE.parent/'v20261118_06C4'
EXE=pathlib.Path('C:/Program Files/ANSYS Inc/v261/ansys/bin/winx64/ANSYS261.exe')
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def load(p):return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def save(p,x):
 s=json.dumps(x,indent=2,allow_nan=False,default=lambda v:v.item());p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x',encoding='utf-8') as f:f.write(s)
def note(p,s):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x',encoding='utf-8') as f:f.write(s)
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def safe(root,rel):
 s=str(rel).replace('\\','/');q=pathlib.PurePosixPath(s)
 if q.is_absolute() or ':' in s or '..' in q.parts:raise ValueError('Unsafe relative path')
 p=(pathlib.Path(root)/pathlib.Path(*q.parts)).resolve()
 if not p.is_relative_to(pathlib.Path(root).resolve()):raise ValueError('Path outside root')
 return p
def csvout(p,rows):
 if not rows:raise ValueError('No empty numerical deliverable')
 with pathlib.Path(p).open('x',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
