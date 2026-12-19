from pathlib import Path
import os,subprocess,json,time,datetime,psutil,hashlib
R=Path(__file__).resolve().parent;O=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_03'
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(R/'.prefect'))
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import fixed_resource_slot,verify_baseline
@flow(name='shc-calibration-independent-mathematical-benchmarks',retries=0)
def run():
 record={'prefect_id':str(get_run_context().flow_run.id),'status':'PREFLIGHT','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Normalized mathematical verification only. No target rupture/curing/recovery data assigned.','existing_matlab_terminated':False,'solver_processes_terminated':False}
 p=O/'07_numerical_verification/MATLAB_LAUNCH.json'
 def save():p.write_text(json.dumps(record,indent=2))
 save()
 try:
  with fixed_resource_slot('heavy-solver.lock'):
   if any((x.info['name']or'').lower()in ['fluent.exe','fl2610.exe','ansys261.exe']for x in psutil.process_iter(['name'])):raise RuntimeError('Native solver active; no overlap')
   if psutil.virtual_memory().available<12*2**30:raise RuntimeError('Need12GiB available RAM')
   exe=Path('C:/Program Files/MATLAB/R2026a/bin/matlab.exe');assert exe.exists()
   src=O/'10_reproducibility/runIndependentBenchmarks.m';record['matlab_source_sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
   out=O/'07_numerical_verification/matlab_actual';assert not out.exists()
   exp="addpath('"+str(src.parent).replace('\\','/').replace("'","''")+"');runIndependentBenchmarks('"+str(out).replace('\\','/').replace("'","''")+"');"
   args=[str(exe),'-wait','-singleCompThread','-batch',exp];record['command']=args;record['status']='STARTING_BATCH';save()
   with (O/'07_numerical_verification/MATLAB_NATIVE.log').open('xb')as f:
    proc=subprocess.Popen(args,cwd=R,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW);record['owned_pid']=proc.pid;save()
    while proc.poll()is None:
     record['status']='BATCH_PROCESS_PRESENT_NOT_YET_ACCEPTED';save();time.sleep(5)
   record['return_code']=proc.returncode
   if proc.returncode:raise RuntimeError('MATLAB returned failure; inspect preserved native log')
   result=json.loads((out/'execution.json').read_text());record['result']=result
   if result['status']!='PASSED_MATHEMATICAL_CHECKS':raise RuntimeError('Mathematical tests failed')
   record['status']='EXECUTED_MATHEMATICAL_CHECKS';record['baseline_files_unchanged']=verify_baseline();save();return record
 except Exception as e:record.update(status='FAILED_OR_BLOCKED',reason=str(e),error_type=type(e).__name__);save();raise
if __name__=='__main__':print(run()['status'])
