"""Bounded one-variable native diagnostic, not the approved three-grid result."""
from pathlib import Path
import os,json,hashlib,subprocess,datetime,psutil,shutil
R=Path(__file__).resolve().parent
os.environ['PREFECT_API_URL']='http://127.0.0.1:4200/api'
os.environ.setdefault('PREFECT_HOME',str(R/'.prefect'))
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import fixed_resource_slot,verify_baseline
from shc.core import resources
O=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_04'
S=O/'07_numerical_verification/three_grid_native_study'
D=O/'07_numerical_verification/pressure_linear_probe'
@flow(name='shc-bounded-pressure-linear-probe-v4',retries=0,persist_result=True)
def run():
 with fixed_resource_slot('heavy-solver.lock'):
  resources(R);assert psutil.virtual_memory().available>=12*2**30
  active=[p.pid for p in psutil.process_iter(['name']) if (p.info['name']or'').lower()in {'fluent.exe','fl2610.exe','ansys261.exe','matlab.exe'}]
  assert not active,active
  assert not D.exists(),'Preserve previous diagnostic; no overwrite'
  assert json.loads((S/'CAMPAIGN_STATE.json').read_text())['status']=='FAILED_OR_BLOCKED_REQUIRES_REVIEW'
  verify_baseline();D.mkdir()
  shutil.copytree(S/'07_fluent_meshes/CFD01_L1',D/'07_fluent_meshes/CFD01_L1')
  original=(S/'run_native_controlled.py').read_text();source=original.replace(repr(str(S)),repr(str(D)))
  token="s.solution.controls.advanced.multi_grid.mg_controls['pressure'].termination_criteria=.01"
  assert source.count(token)==1
  source=source.replace(token,token[:-3]+'.001')
  import ast;ast.parse(source)
  adapter=D/'run_native_controlled.py';adapter.write_text(source)
  record={'status':'RUNNING','prefect_id':str(get_run_context().flow_run.id),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'purpose':'Test whether tighter pressure linear solution removes early continuity stagnation; no physical change','changed_control':{'name':'pressure AMG termination_criteria','before':.01,'after':.001},'unchanged':{'dt_s':1.5e-9,'mesh_cells':14981,'processors':2,'max_iterations':400,'nonlinear_residual_criterion':1e-5},'requested_steps':20,'target_physical_validation':'NOT_ESTABLISHED','parent_adapter_sha256':hashlib.sha256(original.encode()).hexdigest(),'probe_adapter_sha256':hashlib.sha256(adapter.read_bytes()).hexdigest()}
  path=D/'PROBE_STATE.json';path.write_text(json.dumps(record,indent=2))
  args=[str(R/'.venv/Scripts/python.exe'),'-E','-X','utf8',str(adapter),'CFD01','--attempt','A04','--level','1','--steps','20','--dt','1.5e-9','--cadence','10','--processors','2','--max-iter','400']
  with (D/'launcher.log').open('xb')as log:
   done=subprocess.run(args,cwd=R,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
  e=json.loads((D/'08_fluent_cases/CFD01_L1_A04/execution.json').read_text());record.update(status=e['status'],return_code=done.returncode,reason=e.get('reason'),baseline_unchanged=verify_baseline());path.write_text(json.dumps(record,indent=2))
  print(json.dumps(record,indent=2))
  if done.returncode:raise RuntimeError('Bounded numerical probe failed; no automatic retry')
if __name__=='__main__':run()
