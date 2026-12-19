from common import *
import zipfile,subprocess
def main():
 records=[]
 for p in sorted(HERE.rglob('*')):
  rel=p.relative_to(HERE)
  if not p.is_file() or any(x in rel.parts for x in ['private_prefect_home','__pycache__']) or any(x.startswith('clean_extracted') for x in rel.parts):continue
  if p.parent==HERE and p.name in ['DELIVERED_MANIFEST.json','REPRODUCIBLE_EVIDENCE_PACKAGE.zip','PACKAGE_SHA256.json','CLEAN_VERIFICATION.log','CLEAN_VERIFICATION.json']:continue
  if p.suffix.lower() in ['.rst','.full','.db','.sqlite','.esav','.rdb','.dsp','.zip']:continue
  records.append(dict(path=rel.as_posix(),sha256=sha(p),size=p.stat().st_size))
 save(HERE/'DELIVERED_MANIFEST.json',records)
 r=subprocess.run([sys.executable,'-B',str(HERE/'verify.py'),'--live-root',str(ROOT)],cwd=ROOT,capture_output=True,text=True)
 if r.returncode:raise RuntimeError(r.stdout+r.stderr)
 zpath=HERE/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip'
 with zipfile.ZipFile(zpath,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for row in records:z.write(HERE/row['path'],row['path'])
  z.write(HERE/'DELIVERED_MANIFEST.json','DELIVERED_MANIFEST.json')
 dest=HERE/'clean_extracted_C01';dest.mkdir(exist_ok=False)
 with zipfile.ZipFile(zpath) as z:
  for info in z.infolist():
   p=safe(dest,info.filename);p.parent.mkdir(parents=True,exist_ok=True)
   with p.open('xb') as f:f.write(z.read(info))
 q=subprocess.run([sys.executable,'-B',str(dest/'verify.py')],cwd=dest,capture_output=True,text=True)
 note(HERE/'CLEAN_VERIFICATION.log',q.stdout+q.stderr);save(HERE/'CLEAN_VERIFICATION.json',dict(live_source_exit_code=r.returncode,live_output=r.stdout,clean_Windows_exit_code=q.returncode,clean_output=q.stdout,POSIX='NOT_EXECUTED'))
 save(HERE/'PACKAGE_SHA256.json',dict(path=zpath.name,size=zpath.stat().st_size,sha256=sha(zpath),files=len(records)+1))
 if q.returncode:raise RuntimeError('Clean replay failed; preserve failed package')
 print('Package sealed; current and clean extracted Windows replay passed;',zpath.stat().st_size,'bytes.')
if __name__=='__main__':main()
