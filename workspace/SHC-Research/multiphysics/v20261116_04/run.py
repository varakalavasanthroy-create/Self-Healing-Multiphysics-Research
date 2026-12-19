from pathlib import Path
import sys,os,json,shutil,subprocess,datetime,csv,msvcrt,re
import numpy as np
from integrity import sha,verify
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];PRIOR=ROOT/'multiphysics/v20261116_03';GEN=ROOT/'research/engineering/v20261106_01/ansys'
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else str(x)),encoding='utf-8')
def setup():
 (HERE/'RESERVED.json').open('x').write(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}))
 rows=json.loads((PRIOR/'portable/BASELINE_RELATIVE.json').read_text());save(HERE/'BASELINE_RELATIVE.json',rows)
 shutil.copytree(PRIOR/'portable/source_snapshot',HERE/'source_snapshot')
 log=subprocess.run([sys.executable,'-m','unittest','test_portability','-v'],cwd=HERE,capture_output=True,text=True);(HERE/'portability_windows.log').write_text(log.stdout+log.stderr);assert log.returncode==0
 save(HERE/'PORTABILITY_TEST_RESULTS.json',{'Windows':{'tests':6,'exit_code':log.returncode},'POSIX':'UNTESTED: runtime availability check pending','integrity':verify(HERE,ROOT)})
 for n in ['CORRECTED_240_CASE_REGISTRY.csv','CORRECTED_240_CASE_REGISTRY.xlsx','FAILURE_REGISTER.csv']:shutil.copy2(PRIOR/n,HERE/n)
 save(HERE/'CRITERIA.json',{'fixed_before_runs':True,'reference':'Exact Williams leading-displacement field prescribed at cylinder/end boundaries; isotropic plane-strain I/II plus antiplane III, no free-end claim','interior_front':'middle half of front; endpoints excluded','contours':'3,4,5; inner1/2 and outer6 excluded prospectively','K_normalized_error_max':.02,'J_relative_error_max':.05,'K_plateau_max':.02,'J_plateau_max':.03,'finest_middle_K_change_max':.01,'finest_middle_J_change_max':.02,'J_vs_K_energy_error_max':.03,'native_fracture_warnings_allowed':False,'physical_validation':'NONE'})
 # Snapshot actual generator and prerequisites; do not patch the originals.
 snap=HERE/'HOMOGENEOUS_BENCHMARK/source';snap.mkdir(parents=True)
 for name in ['generate_cases.py','generate_cases_v2.py','verification_parameters.json']:shutil.copy2(GEN/name,snap/name)
 save(HERE/'SOURCE_PINS.json',[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)} for p in [GEN/'generate_cases.py',GEN/'generate_cases_v2.py',GEN/'verification_parameters.json',PRIOR/'native_contour_listing_A02/probe.inp',PRIOR/'native_contour_listing_A02/probe.out']])
def generate(family,level):
 sys.path.insert(0,str(HERE/'HOMOGENEOUS_BENCHMARK/source'));import generate_cases_v2 as g
 cfg=json.loads((HERE/'HOMOGENEOUS_BENCHMARK/source/verification_parameters.json').read_text());scale=level+1;nr=8*scale;nt=24*scale;nz=4*scale;folder=HERE/'HOMOGENEOUS_BENCHMARK'/f'{family}_L{level}';folder.mkdir(exist_ok=False)
 K=np.array(g.FAMILIES[family])*cfg['KI_reference_Pa_sqrt_m'];g.crack_deck(cfg,folder,K.tolist(),nr,nt,nz,cfg['crack_radius_m'],2)
 m=json.loads((folder/'manifest.json').read_text());nodes={int(k):v for k,v in m['nodes'].items()};front=[n for n,v in nodes.items() if v[3]==0];sample=front[nz//4:3*nz//4+1]
 lines=(folder/'crack.inp').read_text().splitlines();lines.insert(lines.index('/PREP7')+1,'/NOPR')
 # Explicit signed extension direction; CTNC/NORM are appropriate for this
 # planar front. Do not add CENC with a coincident all-front component.
 for cid in [1,2]:
  idx=lines.index(f'CINT,NEW,{cid}');end=next((j for j in range(idx+1,len(lines)) if lines[j].startswith('CINT,NCON')),idx)
  lines.insert(end+1,f'CINT,EDIR,COMP,1,0,0,{front[nz//2]}')
 j=lines.index('SOLVE')+1;instrument=['/OUTPUT,contour_domains,txt','CINT,LIST,1']
 for tip in sample:
  for contour in range(1,7):instrument.append(f'CINT,LIST,1,ELEM,{tip},{contour}')
 instrument+=['/OUTPUT'];lines[j:j]=instrument
 lines+=['/EXIT,NOSAVE'];(folder/'crack.inp').write_text('\n'.join(lines)+'\n')
 diag=HERE/'FRACTURE_DOMAIN_DIAGNOSTICS'/folder.name;diag.mkdir(parents=True)
 save(diag/'front.json',[{'node':n,'xyz_m':nodes[n][:3],'normal':[0,1,0],'tangent':[0,0,1],'extension':[1,0,0]} for n in front])
 # Independent structured radial-domain reconstruction, not falsely labelled
 # as the native activated lists. Material IDs are1 for all actual elements.
 with (diag/'independent_radial_domains.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['tip_node','contour','element_id','material_id','provenance'])
  for iz in range(nz//4,3*nz//4+1):
   for c in range(1,7):
    for z in [iz-1,iz]:
     for ir in range(min(c,nr)):
      for a in range(nt):w.writerow([front[iz],c,1+(z*nr+ir)*nt+a,1,'INDEPENDENT_STRUCTURED_RADIAL_TUBE_NOT_NATIVE_CINT_SET'])
 save(folder/'input.json',{'family':family,'level':level,'K':K.tolist(),'source_manifest_sha256':sha(folder/'manifest.json'),'deck_sha256':sha(folder/'crack.inp'),'sample_nodes':sample,'provenance':'NEW_NATIVE_BENCHMARK_INPUT','material':{'E_Pa':cfg['matrix_E_Pa'],'nu':cfg['matrix_nu']},'units':'SI'})
 return folder
def solve(folder):
 import psutil
 if any((p.info['name'] or '').lower() in ['ansys.exe','ansys261.exe','fluent.exe','ansyswbu.exe'] for p in psutil.process_iter(['name'])):raise RuntimeError('BLOCKED_EXISTING_HEAVY_PROCESS')
 if psutil.virtual_memory().available<8*1024**3:raise RuntimeError('BLOCKED_RAM')
 state={'status':'RUNNING','input_sha256':sha(folder/'crack.inp'),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()};save(folder/'execution.json',state)
 exe=Path(os.environ.get('SHC_MAPDL','C:/Program Files/ANSYS Inc/v261/ansys/bin/winx64/ANSYS261.exe'));cmd=[str(exe),'-b','-smp','-np','2','-m','1024','-j','crack','-i','crack.inp','-o','solver.out'];state['command']=cmd
 with (ROOT/'logs/heavy-solver.lock').open('a+b') as f:
  f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
  try:
   with (folder/'launcher.log').open('xb') as log:
    p=subprocess.Popen(cmd,cwd=folder,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW);state['pid']=p.pid;save(folder/'execution.json',state)
    try:rc=p.wait(timeout=180)
    except subprocess.TimeoutExpired:
     proc=psutil.Process(p.pid)
     for child in proc.children(recursive=True):child.terminate()
     proc.terminate();state['status']='UNKNOWN_OUTCOME_DEADLINE';save(folder/'execution.json',state);raise
   text=(folder/'solver.out').read_text(errors='replace');state.update(exit_code=rc,errors=text.count('*** ERROR ***'),warnings=text.count('*** WARNING ***'),status='SOLVED_NOT_QUALIFIED' if rc==0 and '*** ERROR ***' not in text and (folder/'crack.rst').stat().st_size>0 else 'FAILED');state['hashes']={p.name:sha(p) for p in folder.iterdir() if p.suffix in ['.rst','.inp','.csv','.out','.txt','.err']};save(folder/'execution.json',state)
  finally:f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
 return state
def main():
 setup()
 for family in ['I','II','III','I_II_III']:
  for level in range(3):
   folder=generate(family,level);result=solve(folder);print(folder.name,result['status'],flush=True)
   if result['status']!='SOLVED_NOT_QUALIFIED':raise RuntimeError('Native gate failed; stop expansion')
if __name__=='__main__':main()
