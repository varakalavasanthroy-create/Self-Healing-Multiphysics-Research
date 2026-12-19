from pathlib import Path
import importlib.util,json,os,math,hashlib
R=Path(__file__).resolve().parent;F=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION';O=F/'remaining_stages_validation/v20261116_02/07_numerical_verification/controlled_spatial_preparation'
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(R/'.prefect'))
from prefect import flow
from workflows.evidence_research import fixed_resource_slot
@flow(name='shc-third-spatial-mesh-preparation-only',retries=0)
def run():
 with fixed_resource_slot('heavy-solver.lock'):
  p=O/'capsule_geometry_three_grid.py'
  if p.exists():raise RuntimeError('Use a new output version')
  s=(O/'capsule_geometry_controlled_refinement.py').read_text();s=s.replace('if level not in (0,1,2):','if level not in (0,1,2,3):').replace("level in (1,2):","level in (1,2,3):");p.write_text(s)
  spec=importlib.util.spec_from_file_location('three_grid_geom',p);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);g=mod.generate('CFD01',3)
  ref=json.loads((F/'07_fluent_meshes/CFD01_L1/geometry.json').read_text());keys=['D_m','t_m','Ro_m','Ri_m','aperture_m','crack_paths_m','matrix_bounds_m','spherical_core_volume_m3','equivalent_depth_m','gas_replacement','initialization','rupture_origin']
  assert all(g[k]==ref[k]for k in keys)
  bound=.4*math.sqrt(970*g['min_edge_m']**3/(math.pi*.032));assert 2e-9<=bound
  result={'status':'PROVISIONAL_MESH_ONLY','geometry':g,'capillary_dt_bound_s':bound,'common_dt_s':2e-9,'common_end_time_s':9e-6,'common_steps':4500,'physical_keys_preserved':keys,'derived_script_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'native_steps':0}
  (O/'THIRD_MESH_RESULT.json').write_text(json.dumps(result,indent=2));return {'cells':g['cells'],'minSICN':g['minSICN'],'dt_bound_s':bound}
if __name__=='__main__':print(run())
