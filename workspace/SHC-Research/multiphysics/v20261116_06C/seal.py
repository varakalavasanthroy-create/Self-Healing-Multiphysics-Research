import os,json,zipfile,subprocess,sys
from pathlib import Path
from common import *
for row in json.loads((OLD/'DELIVERED_MANIFEST.json').read_text()):assert sha(safe(OLD,row['path']))==row['sha256']
for row in json.loads((HERE/'SOURCE_NATIVE_MANIFEST.json').read_text()):assert sha(row['path'])==row['sha256']
save(HERE/'CAMPAIGN_STATUS.json',dict(registered_candidates=240,Gate6A='REJECTED',historical_conditional_capsule_structural=4,homogeneous_contact_qualified=0,contact_qualified_capsule=0,fracture_qualified_capsule=0,rupture_qualified=0,hydraulic_connected=0,CFD_admitted=0,production_Fluent_completed=0,experimentally_validated=0,new_native_solves=0))
(HERE/'REPRODUCIBILITY.md').write_text('Portable manifest verification uses only Python standard library. Regression and field replay use existing NumPy, SciPy/PyMAPDL Reader dependencies; none installed here. Package-relative JSON/CSV results are included. Original large RST/DB/factors are external, indexed by exact path,size,SHA256 in SOURCE_NATIVE_MANIFEST.json; re-running analyze.py requires that preserved native workspace. The package is NOT a complete native ANSYS solve archive. Clean extraction supports verify.py and test_adverse.py without opening the original RSTs. POSIX-host execution untested. All native postprocessing uses last result set or explicitly enumerated saved times, never implicit result0.\n')
env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
test=subprocess.run([sys.executable,'-m','unittest','test_adverse','-v'],cwd=HERE,env=env,capture_output=True,text=True);assert test.returncode==0; (HERE/'TEST_RESULTS.log').write_text(test.stdout+test.stderr)
files=[]
for folder,dirs,names in os.walk(HERE):
 dirs[:]=[d for d in dirs if d not in ['__pycache__','clean_extracted']]
 for n in names:
  p=Path(folder,n)
  if p.suffix in ['.zip','.pyc'] or n=='DELIVERED_MANIFEST.json':continue
  files.append(p)
save(HERE/'DELIVERED_MANIFEST.json',[dict(path=str(p.relative_to(HERE)).replace('\\','/'),bytes=p.stat().st_size,sha256=sha(p)) for p in files])
archive=HERE/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in files+[HERE/'DELIVERED_MANIFEST.json']:z.write(p,p.relative_to(HERE))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None;out=HERE/'clean_extracted';out.mkdir(exist_ok=False);z.extractall(out)
for args in [['verify.py'],['-m','unittest','test_adverse','-v']]:
 p=subprocess.run([sys.executable,*args],cwd=out,env=env,capture_output=True,text=True);assert p.returncode==0,p.stderr;print(p.stdout+p.stderr)
print('Archive SHA256',sha(archive),'bytes',archive.stat().st_size,'Gate6A REJECTED; zero new native solves')
