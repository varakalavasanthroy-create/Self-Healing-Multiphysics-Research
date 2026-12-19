"""Explicit bounded one-shot local solver runner. Never a scheduler callback."""
from common import *
import subprocess, psutil, time, argparse
def solve(name,followup=False,original=False):
 import msvcrt
 folder=safe(HERE/'NATIVE_CONTACT_ATTEMPTS',name)
 model=load(folder/'model.json');plan=load(HERE/'FROZEN_PLAN.json')
 if sha(folder/'patch.inp')!=model['input_sha256']:raise ValueError('Input hash mismatch')
 attempts=list((HERE/'NATIVE_CONTACT_ATTEMPTS').glob('*/execution.json'))
 if not followup and not original and len(attempts)>=plan['initial_screen_budget']:raise ValueError('Initial four-solve diagnostic budget exhausted')
 if original:
  op=load(HERE/'ORIGINAL_TRANSFER_PLAN.json')
  if load(HERE/'PATCH_QUALIFICATION.json')['decision']!='PASS' or name!=op['name'] or model['input_sha256']!=op['input_sha256']:raise PermissionError('Original diagnostic not admitted')
  if op['maximum_solves']!=1:raise PermissionError('Original native budget changed')
 if followup:
  if not (HERE/'COARSE_PATCH_ADMISSION.json').exists() or load(HERE/'COARSE_PATCH_ADMISSION.json')['decision']!='PASS':raise ValueError('Follow-up not admitted')
  allowed=load(HERE/'FOLLOWUP_PLAN.json')
  if name not in allowed['permitted_names']:raise PermissionError('Native name is outside the approved limited follow-up plan')
  if model['k2']!=4 or model['k4']!=1 or model['material']!={'E_Pa':3.4e9,'nu':.35}:raise PermissionError('Follow-up physics is not the admitted configuration')
 if (folder/'execution.json').exists():raise FileExistsError('Refuse rerun/overwrite')
 with (ROOT/'logs/heavy-solver.lock').open('a+b') as lock:
  lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
  try:
   heavy=[p.info for p in psutil.process_iter(['pid','name']) if any(s in (p.info['name'] or '').lower() for s in ['ansys','fluent','matlab'])]
   if heavy:raise RuntimeError('BLOCKED_ACTIVE_USER_SOLVER:'+str(heavy))
   if psutil.virtual_memory().available<8*2**30:raise RuntimeError('BLOCKED_RAM')
   state=dict(utc=now(),input_sha256=model['input_sha256'],plan_sha256=sha(HERE/'FROZEN_PLAN.json'),resource=dict(available_RAM_bytes=psutil.virtual_memory().available,physical_cores=psutil.cpu_count(logical=False),heavy_processes=heavy),authorization='User Stage6C4 controlled benchmark only',followup=followup)
   cmd=[str(EXE),'-b','-smp','-np','2','-m','1024','-j','patch','-i','patch.inp','-o','solver.out'];state.update(command=cmd,cwd=str(folder))
   save(folder/'PRELAUNCH.json',state);t=time.monotonic()
   with (folder/'launcher.log').open('xb') as f:
    child=subprocess.Popen(cmd,cwd=folder,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    try:rc=child.wait(timeout=180)
    except subprocess.TimeoutExpired:
     save(folder/'execution.json',dict(**state,pid=child.pid,status='DEADLINE_NO_PROCESS_TERMINATED',elapsed_s=time.monotonic()-t))
     raise RuntimeError('STOP_EXPANSION; native child still owns work, no process terminated')
   out=(folder/'solver.out').read_text(errors='replace') if (folder/'solver.out').exists() else ''
   err=(folder/'patch.err').read_text(errors='replace') if (folder/'patch.err').exists() else ''
   done=dict(**state,pid=child.pid,status='EXECUTED_NOT_SCIENTIFICALLY_ADMITTED',exit_code=rc,errors=err.count('*** ERROR ***'),warnings=err.count('*** WARNING ***'),elapsed_s=time.monotonic()-t,native_license_evidence='solver.out checkout/product messages; no license change',native_complete='SOLUTION DONE' in out or 'SOLUTION IS DONE' in out)
   save(folder/'execution.json',done);print(json.dumps(done))
  finally:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('name');p.add_argument('--followup',action='store_true');a=p.parse_args();solve(a.name,a.followup)
