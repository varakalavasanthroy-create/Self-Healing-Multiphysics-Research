"""One deterministic refined mesh. CAD/mesh only; no native solver run."""
import os,json,hashlib,math,sys,datetime,importlib.util
from pathlib import Path
import psutil
R=Path(__file__).resolve().parent;F=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION';O=F/'remaining_stages_validation/v20261116_02/07_numerical_verification/controlled_spatial_preparation'
O.mkdir(parents=True,exist_ok=True)
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(R/'.prefect'))
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import fixed_resource_slot,verify_baseline
@flow(name='shc-controlled-spatial-mesh-preparation-only',retries=0)
def run():
 with fixed_resource_slot('heavy-solver.lock'):
  if psutil.virtual_memory().available<12*2**30:raise RuntimeError('Need12GiB available RAM')
  if any((p.info['name']or'').lower()in ['fluent.exe','fl2610.exe','ansys261.exe'] for p in psutil.process_iter(['name'])):raise RuntimeError('Native solver active')
  source=F/'scripts/capsule_geometry.py';original=source.read_text();s=original
  s=s.replace("BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent",'BASE=Path('+repr(str(O))+');ROOT=Path('+repr(str(R))+')')
  s=s.replace("if case=='CFD01' and level==1:","if case=='CFD01' and level in (1,2):")
  s=s.replace("'Mesh.MeshSizeMin',.0003)","'Mesh.MeshSizeMin',.0003/(1.5**(level-1)))")
  s=s.replace("('VIn',.0005)","('VIn',.0005/(1.5**(level-1)))")
  s=s.replace("cfg['neck_nominal_cell_m']=.5e-6", "cfg['neck_nominal_cell_m']=.5e-6/(1.5**(level-1))")
  derived=O/'capsule_geometry_controlled_refinement.py'
  if derived.exists():raise RuntimeError('Output version exists; do not overwrite mesh')
  derived.write_text(s)
  spec=importlib.util.spec_from_file_location('controlled_spatial_mesh',derived);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
  g=mod.generate('CFD01',2);ref=json.loads((F/'07_fluent_meshes/CFD01_L1/geometry.json').read_text())
  physical=['D_m','t_m','Ro_m','Ri_m','aperture_m','crack_paths_m','matrix_bounds_m','spherical_core_volume_m3','equivalent_depth_m','gas_replacement','initialization','rupture_origin']
  for k in physical:
   if g[k]!=ref[k]:raise RuntimeError('Physical geometry changed: '+k)
  bound=.4*math.sqrt(970*g['min_edge_m']**3/(math.pi*.032))
  if 2.5e-9>bound:raise RuntimeError('Proposed2.5ns exceeds refined capillary screen')
  record={'status':'PROVISIONAL_MESH_PREPARATION_NOT_SOLVED','prefect_id':str(get_run_context().flow_run.id),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_original_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'derived_source_sha256':hashlib.sha256(derived.read_bytes()).hexdigest(),'mesh':g,'physical_keys_exactly_preserved':physical,'capillary_dt_screen_s':bound,'proposed_dt_s':2.5e-9,'proposed_common_end_s':9e-6,'proposed_steps':3600,'cpu_count':2,'native_steps_executed':0,'required_reference':'Fresh original L1 at2.5ns; existing5ns L1 is NOT a matched spatial reference','baseline_files_unchanged':verify_baseline(),'source_change_reason':'Extend the existing focused-neck sizing to level2, refining all wall/interior/neck target sizes by1.5 with identical physical CAD and field-region extents. Output rooted only in this new workstream.'}
  (O/'RESULT.json').write_text(json.dumps(record,indent=2));return {'status':record['status'],'cells':g['cells'],'minSICN':g['minSICN'],'dt_screen_s':bound}
if __name__=='__main__':print(run())
