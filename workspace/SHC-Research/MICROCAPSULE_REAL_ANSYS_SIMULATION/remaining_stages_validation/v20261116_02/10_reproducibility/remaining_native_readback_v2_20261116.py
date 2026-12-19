"""One read-only native Fluent session; no iterations or source writes."""
import os,json,sys,datetime,inspect,hashlib
from pathlib import Path
import psutil
R=Path(__file__).resolve().parent; F=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION'
O=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_02/02_filling_gate/native_readback_v2';O.mkdir(parents=True,exist_ok=True)
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(R/'.prefect'))
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import fixed_resource_slot,verify_baseline
from shc.core import resources
@flow(name='shc-paper-readonly-native-units-and-face-data',retries=0)
def run():
 result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'prefect_id':str(get_run_context().flow_run.id),'scope':'Read saved case and data only. No iterations, initialization, parameter edits or native source writes.'}
 s=None
 try:
  with fixed_resource_slot('heavy-solver.lock'):
   resources(R)
   active=[p.info for p in psutil.process_iter(['name','pid']) if (p.info['name'] or '').lower() in {'fluent.exe','fl2610.exe','ansys261.exe'}]
   if active:raise RuntimeError('Engineering application active; no second solver')
   import time,requests
   rr=requests.post('http://127.0.0.1:4200/api/flow_runs/filter',json={'flow_runs':{'state':{'type':{'any_':['RUNNING']}}},'limit':50},timeout=10);rr.raise_for_status()
   other=[x['id'] for x in rr.json() if x['id']!=result['prefect_id']]
   if other:raise RuntimeError('Other running Prefect jobs; readback deferred')
   if psutil.virtual_memory().available<12*2**30:raise RuntimeError('Readback requires12GiB available RAM')
   mp=[p for p in psutil.process_iter(['name']) if (p.info['name']or'').lower()=='matlab.exe']
   before={p.pid:sum(p.cpu_times()[:2]) for p in mp};time.sleep(2)
   deltas={p.pid:sum(p.cpu_times()[:2])-before[p.pid] for p in mp if p.is_running()}
   result['idle_matlab_cpu_seconds_over2s']=deltas
   if sum(deltas.values())>.2:raise RuntimeError('MATLAB activity detected; no readback alongside it')
   result['inspection_resource_exception']='Zero iterations; original solver guard unchanged. Existing resource lock held,12GiB minimum RAM, no other running Prefect job/native solver, observed idle MATLAB.'
   verify_baseline()
   import ansys.fluent.core as pf
   pf.config.hide_log_secrets=True;pf.config.launch_fluent_ip='127.0.0.1'
   s=pf.launch_fluent(product_version='26.1.0',dimension=2,precision='double',processor_count=1,ui_mode='no_gui',cwd=str(O),fluent_path='C:/Program Files/ANSYS Inc/v261/fluent/ntbin/win64/fluent.exe',env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'},start_timeout=120,cleanup_on_exit=True,insecure_mode=False)
   s.transcript.start(file_name=str(O/'readback.trn'),write_to_stdout=False)
   src=F/'08_fluent_cases/CFD01_L0_A07'
   pins={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [src/'final.cas.h5',src/'final.dat.h5']}
   s.settings.file.read_case_data(file_name=str(src/'final.cas.h5'))
   angle=s.settings.setup.boundary_conditions.wall['solid_wall'].phase['mixture'].multiphase.contact_angles['phase-2-phase-1'].value
   result['contact_angle_state_with_units']=angle.state_with_units()
   result['version']=str(s.get_fluent_version())
   import numpy as np
   fd=s.fields.field_data
   result['surface_info']=fd.surfaces()
   result['scalar_fields']=fd.scalar_fields()
   result['field_data_signature']=str(inspect.signature(fd.get_field_data))
   zi=s.fields.solution_variable_info.get_zones_info();result['zones']={n:str(zi[n]) for n in zi.zone_names}
   for domain in ['mixture','phase-1','phase-2']:
    try:
     vi=s.fields.solution_variable_info.get_variables_info(zone_names=['interior'],domain_name=domain)
     result[domain+'_face_variables']=list(vi.solution_variables)
     arrays={}
     for vn in vi.solution_variables:
      if any(key in vn for key in ['FLUX','CENTROID','AREA','VOF']):
       try:
        arr=np.asarray(s.fields.solution_variable_data.get_data(variable_name=vn,zone_names=['interior'],domain_name=domain)['interior'])
        arrays[vn]=arr;result[domain+'_'+vn]={'shape':arr.shape,'min':float(arr.min()),'max':float(arr.max())}
       except Exception as e:result[domain+'_'+vn+'_error']=str(e)[:500]
     if arrays:np.savez_compressed(O/(domain+'_native_face_fields.npz'),**arrays)
    except Exception as e:result[domain+'_face_error']=str(e)[:700]
   result['source_hashes_unchanged']=all(hashlib.sha256((src/n).read_bytes()).hexdigest()==h for n,h in pins.items())
   result['status']='EXECUTED_READBACK_NO_ITERATIONS'
 except Exception as e:
  import traceback
  result.update(status='FAILED_READBACK',error=str(e)[:1500],traceback=traceback.format_exc())
 finally:
  if s:
   try:s.exit()
   except Exception:pass
  (O/'RESULT.json').write_text(json.dumps(result,indent=2,default=str))
 return result['status']
if __name__=='__main__': print(run())
