"""Finalize current evidence only after owned qualification processes finish."""
from pathlib import Path
import json,zipfile,subprocess,sys,hashlib,datetime
from campaign import HERE,save,sha
from register_results import main as register
def main():
 register()
 test=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(HERE),'-p','test_campaign.py','-v'],capture_output=True,text=True)
 (HERE/'TEST_RESULTS.log').write_text(test.stdout+test.stderr,encoding='utf-8');assert test.returncode==0
 # Keep native result evidence; exclude regenerable solver factors/scratch.
 binaries=[{'path':str(p.relative_to(HERE)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in HERE.rglob('*.rst')]
 save(HERE/'NATIVE_RESULT_FILE_MANIFEST.json',{'native_files':binaries,'storage':'Original native result files retained in this workspace; source ZIP references them instead of duplicating gigabytes on the workstation disk'})
 allowed={'.py','.m','.json','.md','.csv','.log','.npz','.mat','.step','.brep','.msh','.vtk','.inp','.out','.err','.png','.sqlite'}
 files=[p for p in HERE.rglob('*') if p.is_file() and p.suffix.lower() in allowed and '__pycache__' not in p.parts and p.name!='DELIVERY_MANIFEST.json']
 manifest={'execution':'stage1_continuation_v20261115_02','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':[{'path':str(p.relative_to(HERE)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in files],'excluded':'Regenerable MAPDL factors, matrix scratch, caches and .zip itself; preserved in workspace. Original project dependencies are reused.','tests_returncode':test.returncode}
 save(HERE/'DELIVERY_MANIFEST.json',manifest)
 dest=HERE/'REPRODUCIBLE_EXECUTION_PACKAGE.zip'
 with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
  for p in files+[HERE/'DELIVERY_MANIFEST.json']:z.write(p,Path('multiphysics')/HERE.name/p.relative_to(HERE))
 print('Packaged',len(files),'files; bytes',dest.stat().st_size)
if __name__=='__main__':main()
