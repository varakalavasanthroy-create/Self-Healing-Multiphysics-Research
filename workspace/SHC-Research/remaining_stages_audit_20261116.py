"""Read-only baseline audit; no job submission, credentials, settings or evidence edits."""
from pathlib import Path
import json,csv,hashlib,datetime,platform,os,msvcrt,importlib.metadata
import psutil,requests
R=Path(__file__).resolve().parent;F=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION';O=F/'remaining_stages_validation/v20261116_02'
dirs=['01_baseline_audit','02_filling_gate','03_shell_rupture','04_fracture_fluid_coupling','05_curing','06_mechanical_recovery','07_numerical_verification','08_validation_and_uncertainty','09_figures_and_reports','10_reproducibility']
for d in dirs:(O/d).mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,indent=2,default=str),encoding='utf-8')
pin=[]
def add(p,role):
 if p.is_file():pin.append({'path':str(p.relative_to(R)),'sha256':sha(p),'bytes':p.stat().st_size,'role':role})
for p in [R/'README.md',R/'docs/BLOCKERS.md',R/'materials/candidates.json',F/'14_numerical_verification/entry_dynamics_20261115_01/INTERPRETATION.md',F/'14_numerical_verification/CFD01_L0_A07_acceptance.json',F/'02_research_materials/MATERIAL_AND_GEOMETRY_BASIS.md',F/'03_mechanical_geometry/MECHANICAL_READINESS.md']:
 add(p,'baseline / criteria / evidence')
for case in ['CFD01_L0_A07','CFD01_L1_A01','CFD01_L1_A02','CFD01_L1_A04']:
 for p in (F/'08_fluent_cases'/case).iterdir():
  if p.is_file()and p.suffix in ['.py','.json','.h5','.trn','.out']:add(p,'native executed case')
for p in (F/'scripts').glob('*.py'):add(p,'existing reviewed adapter source')
for row in json.loads((F/'08_fluent_cases/CFD01_L0_A07/history.json').read_text()):
 for key,hk in [('npz','npz_sha256'),('data_file','data_sha256')]:
  p=F/row[key];assert sha(p)==row[hk],p;add(p,'L0 saved state source')
for p in (R/'models/analytical-v1/engineering_enhancement/phases12_18/v20261106_01').glob('*.m'):add(p,'existing conditional calibration code')
for p in [F/'20_evidence_audit/v20261110_01/EVIDENCE_GAP_REPORT.md',F/'20_evidence_audit/v20261110_01/SOURCE_PROPERTY_CANDIDATES.csv',R/'research/advanced_multiphysics/v20261109_01/FINAL_AUDIT.md',R/'research/advanced_multiphysics/v20261109_01/matlab_after/checks.json']:add(p,'scientific source assessment')
with (O/'01_baseline_audit/PINNED_INPUTS.csv').open('w',newline='',encoding='utf-8-sig')as f:w=csv.DictWriter(f,fieldnames=list(pin[0]));w.writeheader();w.writerows(pin)
from workflows.evidence_research import verify_baseline
baseline=verify_baseline()
jobs=[]
for p in psutil.process_iter(['pid','name','ppid','create_time','memory_info']):
 if (p.info['name']or'').lower()in ['matlab.exe','fluent.exe','fl2610.exe','ansys261.exe']:
  try:cmd=p.cmdline();mode='batch'if'-batch'in cmd else 'mode not established';cpu=p.cpu_times();jobs.append({'pid':p.pid,'name':p.name(),'parent_pid':p.ppid(),'created_utc':datetime.datetime.fromtimestamp(p.create_time(),datetime.timezone.utc).isoformat(),'memory_rss_bytes':p.memory_info().rss,'cpu_seconds':cpu.user+cpu.system,'matlab_mode':mode,'scientific_job_state':'NOT_INFERRED_FROM_PROCESS','executable':p.exe()})
  except psutil.Error:jobs.append({'pid':p.pid,'metadata':'unavailable'})
try:
 response=requests.post('http://127.0.0.1:4200/api/flow_runs/filter',json={'flow_runs':{'state':{'type':{'any_':['RUNNING','PENDING','SCHEDULED']}}},'limit':50},timeout=10);response.raise_for_status();flows=[{'id':x['id'],'name':x['name'],'state_type':x.get('state_type'),'state_name':x.get('state_name')}for x in response.json()]
except Exception as e:flows={'status':'API_READ_FAILED','error':type(e).__name__}
lockpath=R/'logs/heavy-solver.lock';lockstatus='NOT_TESTED'
try:
 with lockpath.open('r+b')as f:
  f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1);lockstatus='AVAILABLE_AT_PROBE'
except OSError as e:lockstatus={'status':'UNAVAILABLE','error_type':type(e).__name__,'errno':e.errno}
versions={}
for n in ['ansys-fluent-core','ansys-mapdl-core','ansys-mechanical-core','ansys-dpf-core','prefect','numpy','gmsh']:
 try:versions[n]=importlib.metadata.version(n)
 except importlib.metadata.PackageNotFoundError:versions[n]='NOT_IN_THIS_ENVIRONMENT'
save(O/'01_baseline_audit/ENVIRONMENT_AND_JOBS.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':platform.python_version(),'versions':versions,'available_ram_GiB':psutil.virtual_memory().available/2**30,'free_disk_GiB':psutil.disk_usage(str(R)).free/2**30,'engineering_processes':jobs,'prefect_active_queued':flows,'existing_solver_byte_lock':lockstatus,'baseline_files_unchanged':baseline,'pinned_inputs':len(pin),'new_native_solver_launch':'NOT_ATTEMPTED: existing conservative guard forbids concurrent MATLAB/ANSYS applications'})
manifest={'execution_id':'remaining_stages_validation_v20261116_02','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'baseline_files_unchanged':baseline,'original_filling_criterion_m':4e-6,'physical_parameter_changes':False,'stages':{'filling':{'status':'FAILED','value_equivalent_length_m':1.7554270461569711e-6,'next':'Native phase flux and units readback; controlled spatial study'},'shell_rupture':{'status':'BLOCKED','reason':'Compatible shell failure, matrix fracture and interface calibration unavailable'},'fracture_fluid_coupling':{'status':'BLOCKED','reason':'No predicted rupture source; existing fluid openings prescribed'},'curing':{'status':'BLOCKED','reason':'Approved target formulation/kinetics and explicit original cure criterion unavailable'},'mechanical_recovery':{'status':'BLOCKED','reason':'Calibrated healed-region/interface properties, matching virgin/damaged/healed tests and recovery criterion unavailable'}},'current_task':'Offline native-file diagnostics and evidence assessment','native_steps_executed':0}
save(O/'PROGRESS_MANIFEST.json',manifest)
print(json.dumps({'output':str(O),'pinned_inputs':len(pin),'baseline':baseline,'jobs':jobs,'prefect':flows,'lock':lockstatus},indent=2))
