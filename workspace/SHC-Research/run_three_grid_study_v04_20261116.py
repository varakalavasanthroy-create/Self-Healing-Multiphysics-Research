"""Single Prefect authority, sequential real Fluent runs, no forced process termination."""
import os,sys,json,time,datetime,subprocess,hashlib,csv,math
from pathlib import Path
import psutil,numpy as np
R=Path(__file__).resolve().parent;F=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION';O=F/'remaining_stages_validation/v20261116_04';S=O/'07_numerical_verification/three_grid_native_study'
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(R/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback only')
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import fixed_resource_slot,verify_baseline
from shc.core import resources
def read(p):return json.loads(p.read_text())
def atomic(p,v):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(v,indent=2,default=str));t.replace(p)
def active():return [{'pid':p.pid,'name':p.info['name']}for p in psutil.process_iter(['name'])if(p.info['name']or'').lower()in {'fluent.exe','fl2610.exe','ansys261.exe','matlab.exe'}]
@flow(name='shc-authorized-three-grid-native-spatial-study-v4',retries=0,persist_result=True)
def run():
 cfg=read(S/'CAMPAIGN_CONFIG.json');state={'study_id':cfg['study_id'],'prefect_id':str(get_run_context().flow_run.id),'status':'PREFLIGHT','started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'case_results':[],'physical_validation':'NOT_ESTABLISHED','original_4um_gate':'FAILED_UNCHANGED','force_terminate_allowed':False,'native_adapter_changes':cfg['adapter_changes']}
 def save():
  state['updated_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();atomic(S/'CAMPAIGN_STATE.json',state)
  manifest=read(O/'PROGRESS_MANIFEST.json');manifest['controlled_spatial_study']={'prefect_id':state['prefect_id'],'status':state['status'],'current_case':state.get('current_case'),'native_progress':state.get('native_progress'),'state_file':str(S/'CAMPAIGN_STATE.json')};atomic(O/'PROGRESS_MANIFEST.json',manifest)
 save()
 try:
  verify_baseline()
  if hashlib.sha256((S/'run_native_controlled.py').read_bytes()).hexdigest()!=cfg['derived_adapter_sha256']:raise RuntimeError('Frozen adapter changed')
  for candidate in cfg['cases']:
   state['current_case']=candidate['case_id'];state.pop('native_progress',None)
   for name,h in candidate['mesh_input_sha256'].items():
    if hashlib.sha256((S/'07_fluent_meshes'/f"CFD01_L{candidate['level']}"/name).read_bytes()).hexdigest()!=h:raise RuntimeError('Frozen mesh changed')
   deadline=time.monotonic()+1800
   while True:
    apps=active();ram=psutil.virtual_memory().available/2**30;disk=psutil.disk_usage(str(S)).free/2**30;cpu=psutil.cpu_percent(interval=1)
    state['preflight']={'applications':apps,'ram_available_GiB':ram,'disk_available_GiB':disk,'cpu_percent':cpu,'license':'Native checkout must succeed at launch; installed product alone is not entitlement'}
    if not apps and ram>=12 and disk>=20 and cpu<60:break
    state['status']='WAITING_FOR_APPLICATION_EXIT_OR_RESOURCES';save()
    if time.monotonic()>deadline:raise RuntimeError('30min resource wait expired; no application terminated and no solver launched')
    time.sleep(14)
   with fixed_resource_slot('heavy-solver.lock'):
    resources(R)
    if active():raise RuntimeError('Application appeared after resource check; no second solver')
    case=S/'08_fluent_cases'/candidate['case_id']
    if case.exists():raise RuntimeError('Case already exists; no replay/overwrite')
    args=[str(R/'.venv/Scripts/python.exe'),'-E','-X','utf8',str(S/'run_native_controlled.py'),'CFD01','--attempt','A03','--level',str(candidate['level']),'--steps',str(cfg['steps']),'--dt',str(cfg['dt_s']),'--cadence',str(cfg['cadence']),'--processors',str(cfg['processors']),'--max-iter',str(cfg['max_iter'])]
    state['status']='LAUNCHING_NATIVE_CHECKOUT';state['command']=args;save()
    logpath=S/(candidate['case_id']+'_launcher.log')
    with logpath.open('xb')as log:
     proc=subprocess.Popen(args,cwd=R,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW);state['owned_launcher_pid']=proc.pid;save();began=time.monotonic()
     while proc.poll()is None:
      try:
       native=read(case/'execution.json');state['native_progress']={k:native.get(k)for k in ['status','steps_completed','time_s','elapsed_s','reason','actual_solver_version']};state['status']='NATIVE_RUNNING'if native.get('steps_completed',0)>0 else 'NATIVE_INITIALIZING'
      except (OSError,ValueError):pass
      if time.monotonic()-began>10800:state['status']='RUNNING_OVER_TIME_BUDGET_REQUIRES_REVIEW';state['runtime_warning']='No forced termination. Hold resource lock, preserve active computation, do not start another case.'
      save();time.sleep(15)
     code=proc.returncode
    native=read(case/'execution.json');history=read(case/'history.json')if(case/'history.json').exists()else[]
    result={'case_id':candidate['case_id'],'return_code':code,'native_status':native.get('status'),'steps_completed':native.get('steps_completed'),'time_s':native.get('time_s'),'elapsed_s':native.get('elapsed_s'),'reason':native.get('reason'),'execution_file':str(case/'execution.json')}
    state['case_results'].append(result);save()
    if code!=0 or native.get('status')!='EXECUTED_REQUIRES_INDEPENDENT_RELEASE_AND_CONSERVATION_CHECKS':raise RuntimeError('Native case failed; no automatic retry or downstream convergence claim')
    if abs(history[-1]['physical_time_s']-cfg['common_end_time_s'])>1e-13:raise RuntimeError('Common physical endpoint not reached')
    initial=history[0]['total_liquid_m3'];balance=max(abs(v['total_liquid_m3']-initial)/initial for v in history);result['relative_inventory_change_max']=balance
    if balance>.001:raise RuntimeError('Original0.1percent global liquid inventory budget failed')
    state['status']='CASE_EXECUTED_PENDING_SPATIAL_COMPARISON';save()
    if time.monotonic()-began>10800:raise RuntimeError('Completed case exceeded runtime budget; stop before next case for resource review')
  state['status']='THREE_GRIDS_EXECUTED_REQUIRES_INDEPENDENT_COMPARISON';state['baseline_files_unchanged']=verify_baseline();save()
  return state
 except Exception as e:
  state['status']='FAILED_OR_BLOCKED_REQUIRES_REVIEW';state['reason']=str(e);state['error_type']=type(e).__name__;save();raise
if __name__=='__main__':run()
