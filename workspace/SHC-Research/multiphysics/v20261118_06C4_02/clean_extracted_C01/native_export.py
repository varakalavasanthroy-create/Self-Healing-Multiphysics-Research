"""AUX2 only. No SOLU, SOLVE, SAVE, WRFULL, geometry or configuration changes."""
from common import *
import subprocess,psutil,time,msvcrt,argparse
def execute(label):
 plan=load(HERE/'FROZEN_PLAN.json');names=plan['first_batch'] if label=='A01' else plan['conditional_second_batch']
 if label not in ['A01','A02']:raise ValueError('Unapproved native export label')
 if label=='A02':
  data=load(HERE/'COARSE_NATIVE_OPERATOR_RESULTS.json')
  if {r['name'] for r in data}!={'AL_GAUSS','PURE_LM_NODAL'} or any(r['extreme_eigenpair_relative_residual']>1e-8 or r['native_matrix_times_saved_solution_vs_applied_load_relative']>1e-6 for r in data):raise PermissionError('First native operator batch not verified')
 folder=HERE/'NATIVE_MATRIX_EXPORTS'/label;folder.mkdir(parents=True,exist_ok=False);lines=['/CLEAR','/FILNAME,matrix','/AUX2'];pins=[]
 for name in names:
  source=PRIOR/'NATIVE_CONTACT_ATTEMPTS'/name/'patch.full';pins.append(dict(path=source.relative_to(ROOT).as_posix(),sha256=sha(source)))
  lines += [f"FILEAUX2,'{source.with_suffix('').as_posix()}',full",f'HBMAT,{name},hb,,ASCII,STIFF,YES,YES']
 lines+=['FINISH','/EXIT,NOSAVE'];text='\n'.join(lines)+'\n'
 if any(line.split(',')[0].strip().upper() in ['/SOLU','SOLVE','SAVE','WRFULL','RESUME'] for line in lines):raise ValueError('Unsafe export deck')
 note(folder/'export.inp',text);save(folder/'SOURCE_PINS.json',pins)
 with (ROOT/'logs/heavy-solver.lock').open('a+b') as lock:
  lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
  try:
   heavy=[p.info for p in psutil.process_iter(['pid','name']) if any(s in (p.info['name'] or '').lower() for s in ['ansys','fluent','matlab'])]
   mem=psutil.virtual_memory().available
   if heavy or mem<8*2**30:raise RuntimeError('BLOCKED_PROCESS_OR_RAM:'+str(heavy))
   cmd=[str(EXE),'-b','-smp','-np','2','-m','1024','-j','matrix','-i','export.inp','-o','export.out'];t=time.monotonic()
   save(folder/'PRELAUNCH.json',dict(command=cmd,input_sha256=sha(folder/'export.inp'),available_RAM_bytes=mem,heavy_processes=heavy,utc=now(),kind='READ_ONLY_AUX2_NO_SOLVE'))
   with (folder/'launcher.log').open('xb') as f:
    child=subprocess.Popen(cmd,cwd=folder,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    try:rc=child.wait(timeout=180)
    except subprocess.TimeoutExpired:save(folder/'EXECUTION.json',dict(status='DEADLINE_NO_PROCESS_TERMINATED',pid=child.pid));raise
   err=(folder/'matrix.err').read_text(errors='replace') if (folder/'matrix.err').exists() else ''
   save(folder/'EXECUTION.json',dict(command=cmd,exit_code=rc,elapsed_s=time.monotonic()-t,errors=err.count('*** ERROR ***'),warnings=err.count('*** WARNING ***'),kind='READ_ONLY_AUX2_NO_SOLVE',new_SOLVE_commands=0,sources_unchanged=all(sha(ROOT/r['path'])==r['sha256'] for r in pins)))
   if rc or '*** ERROR ***' in err or any(sha(ROOT/r['path'])!=r['sha256'] for r in pins):raise RuntimeError('Native matrix export/integrity failed; preserve logs and stop dependent work')
  finally:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
 print('Native read-only export',label,'completed:',', '.join(names))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('label');execute(p.parse_args().label)
