from pathlib import Path
import hashlib,json,datetime,os
HERE=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('SHC_WORKSPACE_ROOT',HERE.parents[1])).resolve()
PRIOR=ROOT/'multiphysics/v20261116_04'
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def save(p,data):
    Path(p).parent.mkdir(parents=True,exist_ok=True)
    Path(p).write_text(json.dumps(data,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v)),encoding='utf-8')
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
