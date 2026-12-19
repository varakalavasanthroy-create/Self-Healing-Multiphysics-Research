"""Approved local backup only. Never deletes, renames or moves any original."""
from pathlib import Path
import os,json,hashlib,datetime,time,shutil
R=Path(__file__).resolve().parent;O=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_03';src=R/'research/architecture_f/v20261108_01/runs/914beeba-fe5a-4cf9-b436-bf236b6c42a9/mesh_0'
approved=Path('D:/SHC-Research-Backups');target=approved/'verified_archive_proposal_20261116_03/architecture_f_mesh_0'
assert str(src.resolve()).lower().startswith(str(R.resolve()).lower()+os.sep)
assert str(target.resolve()).lower().startswith(str(approved.resolve()).lower()+os.sep)
assert src.is_dir() and not target.exists();assert shutil.disk_usage(approved).free>100*2**30
target.mkdir(parents=True);files=[]
for base,dirs,names in os.walk(src,followlinks=False):
 for d in dirs:assert not(Path(base)/d).is_junction()and not(Path(base)/d).is_symlink()
 for n in names:
  p=Path(base)/n;assert not p.is_symlink();files.append(p)
total=sum(p.stat().st_size for p in files);state={'status':'COPYING_ONLY','source':str(src),'backup':str(target),'source_deleted':False,'source_moved':False,'total_bytes':total,'files':len(files),'bytes_copied':0,'verification':[],'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
record=O/'01_baseline_audit/STORAGE_BACKUP_PROPOSAL.json'
def save():
 tmp=record.with_suffix('.tmp');tmp.write_text(json.dumps(state,indent=2));tmp.replace(record)
save();last=time.monotonic()
try:
 for p in files:
  dst=target/p.relative_to(src);dst.parent.mkdir(parents=True,exist_ok=True);before=p.stat();h=hashlib.sha256()
  with p.open('rb')as inp,dst.open('xb')as out:
   while True:
    b=inp.read(16*1024*1024)
    if not b:break
    out.write(b);h.update(b);state['bytes_copied']+=len(b)
    if time.monotonic()-last>5:state['current_file']=str(p.relative_to(src));save();last=time.monotonic()
  after=p.stat();assert before.st_size==after.st_size and before.st_mtime_ns==after.st_mtime_ns,'Source changed during backup'
  state['status']='VERIFYING_BACKUP';save();hd=hashlib.sha256()
  with dst.open('rb')as inp:
   while True:
    b=inp.read(16*1024*1024)
    if not b:break
    hd.update(b)
  assert hd.digest()==h.digest(),'Backup hash differs';state['verification'].append({'relative_path':str(p.relative_to(src)),'bytes':before.st_size,'sha256':h.hexdigest(),'backup_sha256':hd.hexdigest(),'source_mtime_unchanged':True});state['status']='COPYING_ONLY';save()
 state['status']='VERIFIED_BACKUP_ONLY_NO_C_DRIVE_SPACE_FREED';state['completed_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
except Exception as e:state.update(status='FAILED_BACKUP_OR_SOURCE_CHANGED',error_type=type(e).__name__,reason=str(e));save();raise
print(json.dumps({k:v for k,v in state.items()if k!='verification'},indent=2))
