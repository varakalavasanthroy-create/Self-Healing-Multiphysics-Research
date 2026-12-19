"""One read-only native Fluent session; no iterations or source writes."""
import os,json,sys,datetime,inspect,hashlib
from pathlib import Path
import psutil
R=Path(__file__).resolve().parent; F=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION'
O=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_02/02_filling_gate/native_flux_readback';O.mkdir(parents=True,exist_ok=True)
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
   import numpy as np,re,csv
   from scipy.spatial import cKDTree
   top=np.load(F/'07_fluent_meshes/CFD01_L0/topology.npz');pts=top['points'];centres=top['centres']
   lines=(F/'07_fluent_meshes/CFD01_L0/CFD01_fluent.msh').read_text().splitlines();faces=[];reading=False
   for line in lines:
    if line.startswith('(13 (3 '):reading=True;continue
    if reading:
     if line.startswith('))'):break
     faces.append([int(v,16) for v in line.split()])
   faces=np.asarray(faces,dtype=np.int64);assert faces.shape==(24506,4)
   mid=pts[faces[:,:2]-1].mean(axis=1);c0=faces[:,2]-1;c1=faces[:,3]-1
   crack=(centres[:,0]>=90e-6);cut=crack[c1].astype(int)-crack[c0].astype(int)
   def sv(vn,zone='interior',domain='mixture'):
    return np.asarray(s.fields.solution_variable_data.get_data(variable_name=vn,zone_names=[zone],domain_name=domain)[zone])
   native_centres=sv('SV_CENTROID').reshape(-1,2);dist,idx=cKDTree(mid).query(native_centres)
   assert dist.max()<1e-12 and len(np.unique(idx))==24506
   inv=np.argsort(idx);avec=sv('SV_AREA').reshape(-1,2)[inv]
   orient=np.sign(np.sum(avec*(centres[c1]-centres[c0]),axis=1));assert np.all(orient!=0)
   coefficients=cut*orient
   np.savez_compressed(O/'FACE_CUT_GEOMETRY.npz',faces=faces,midpoints=mid,native_to_mesh=idx,areas=avec,coefficients=coefficients)
   result['face_cut_definition']='Boundary of original centroid-defined crack cells x>=90um; oriented into crack. Native phase2 SV_FLUX summed, not mixture flux times alpha.'
   result['face_cut_count']=int(np.count_nonzero(cut));result['cut_x_range_m']=[float(mid[cut!=0,0].min()),float(mid[cut!=0,0].max())]
   result['native_face_mapping_max_error_m']=float(dist.max())
   result['phase_flux_units']='Native 2D face mass flux: unit-depth kg/s; multiply117.6e-6m reporting depth for represented mass rate; divide970kg/m3 for represented volume rate. Not3D hydraulics.'
   result['boundary_report_definition']=s.settings.solution.report_definitions.get_state()
   try:result['native_boundary_flux_reports']=s.settings.solution.report_definitions.compute(report_defs=['liquid_gas_vent','liquid_crack_exit'])
   except Exception as e:result['native_report_compute_error']=str(e)[:500]
   history=json.loads((src/'history.json').read_text());rows=[];maxadd=0.
   for row in history:
    dat=F/row['data_file'];before=hashlib.sha256(dat.read_bytes()).hexdigest();assert before==row['data_sha256']
    s.settings.file.read_data(file_name=str(dat))
    now=float(s.settings.solution.run_calculation.transient_controls.flow_time.get_state());assert abs(now-row['physical_time_s'])<1e-14
    f2=sv('SV_FLUX',domain='phase-2')[inv];f1=sv('SV_FLUX',domain='phase-1')[inv];fm=sv('SV_FLUX')[inv];alpha=sv('SV_VOF',domain='phase-2')[inv]
    add=float(np.max(abs(f2+f1-fm)));maxadd=max(maxadd,add);assert add<1e-12
    q=float(f2@coefficients)*117.6e-6/970
    boundary={n:float(sv('SV_FLUX',zone=n,domain='phase-2').sum()) for n in ['gas_vent','crack_exit']}
    np.savez_compressed(O/('native_faces_%06d.npz'%row['step']),phase2_mass_flux=f2,phase1_mass_flux=f1,mixture_mass_flux=fm,phase2_face_vof=alpha,time_s=now)
    rows.append({'step':row['step'],'time_s':now,'native_phase2_into_crack_unit_depth_kg_s':float(f2@coefficients),'represented_into_crack_kg_s':q*970,'represented_into_crack_m3_s':q,'gas_vent_unit_depth_kg_s':boundary['gas_vent'],'crack_exit_unit_depth_kg_s':boundary['crack_exit'],'crack_inventory_m3':row['crack_liquid_m3'],'phase_sum_error_unit_depth_kg_s':add,'source_dat_sha256':before})
    assert hashlib.sha256(dat.read_bytes()).hexdigest()==before
    with (O/'PHASE_SPECIFIC_FACE_FLUX.csv').open('w',newline='')as of:
     writer=csv.DictWriter(of,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
   result['states_read']=len(rows);result['phase_flux_additivity_max']=maxadd
   result['source_data_hashes_unchanged']=True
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
