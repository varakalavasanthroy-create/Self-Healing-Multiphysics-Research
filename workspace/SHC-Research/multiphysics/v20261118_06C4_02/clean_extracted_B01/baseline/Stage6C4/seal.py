"""Seal only reviewed portable evidence; preserve every old result and log."""
from common import *
import zipfile,subprocess
def main():
 files=[];exclude_suffix={'.rst','.db','.full','.rdb','.esav','.r001','.dsp','.dll','.sqlite','.wal','.shm'}
 for p in sorted(HERE.rglob('*')):
  rel=p.relative_to(HERE)
  if not p.is_file() or any(s in rel.parts for s in ['PRIVATE_READONLY_SNAPSHOT','clean_extracted','workflow_runs','__pycache__']):continue
  if p.suffix.lower() in exclude_suffix or p.name in ['DELIVERED_MANIFEST.json','REPRODUCIBLE_EVIDENCE_PACKAGE.zip','PACKAGE_SHA256.json','CLEAN_EXTRACTION_VERIFICATION.json','CLEAN_EXTRACTION_VERIFICATION.log']:continue
  files.append(dict(path=rel.as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
 save(HERE/'DELIVERED_MANIFEST.json',files)
 r=subprocess.run([sys.executable,'-B',str(HERE/'verify.py'),'--live-root',str(ROOT)],cwd=ROOT,capture_output=True,text=True)
 if r.returncode:raise RuntimeError(r.stdout+r.stderr)
 package=HERE/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip'
 with zipfile.ZipFile(package,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for row in files:z.write(HERE/row['path'],row['path'])
  z.write(HERE/'DELIVERED_MANIFEST.json','DELIVERED_MANIFEST.json')
 # Safe package-relative clean extraction; check each name before writing.
 dest=HERE/'clean_extracted';dest.mkdir(exist_ok=False)
 with zipfile.ZipFile(package) as z:
  for info in z.infolist():
   p=safe(dest,info.filename);p.parent.mkdir(parents=True,exist_ok=True)
   with p.open('xb') as f:f.write(z.read(info))
 q=subprocess.run([sys.executable,'-B',str(dest/'verify.py')],cwd=dest,capture_output=True,text=True)
 note(HERE/'CLEAN_EXTRACTION_VERIFICATION.log',q.stdout+q.stderr)
 save(HERE/'CLEAN_EXTRACTION_VERIFICATION.json',dict(live_root_exit_code=r.returncode,live_root_output=r.stdout,clean_windows_exit_code=q.returncode,clean_output=q.stdout,POSIX='NOT_EXECUTED',read_only_replay=True))
 save(HERE/'PACKAGE_SHA256.json',dict(path=package.name,bytes=package.stat().st_size,sha256=sha(package),files=len(files)+1,source_manifest=sha(HERE/'SOURCE_MANIFEST.json')))
 if q.returncode:raise RuntimeError('Clean extraction failed; preserve package as failed attempt')
 print('Sealed package',package.name,package.stat().st_size,'bytes; clean Windows and live-source replay passed.')
if __name__=='__main__':main()
