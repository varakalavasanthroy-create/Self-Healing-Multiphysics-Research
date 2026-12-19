from pathlib import Path
import ast,json,hashlib,math
R=Path(__file__).resolve().parent;B=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation';OLD=B/'v20261116_02/07_numerical_verification/three_grid_native_study';S=B/'v20261116_04/07_numerical_verification/three_grid_native_study'
def settings(p):
 tree=ast.parse(p.read_text());result=[]
 for n in ast.walk(tree):
  if isinstance(n,ast.Assign):
   for t in n.targets:
    name=ast.unparse(t)
    if name.startswith(('mat.','mp.','forces.','angle.','bc.','s.setup.','s.solution.','s.results.')):result.append((name,ast.unparse(n.value)))
 return result
a=settings(OLD/'run_native_controlled.py');b=settings(S/'run_native_controlled.py');assert a==b,(a,b)
cfg=json.loads((S/'CAMPAIGN_CONFIG.json').read_text());assert cfg['dt_s']==1.5e-9 and cfg['common_end_time_s']==9e-6 and cfg['steps']==6000
assert hashlib.sha256((S/'run_native_controlled.py').read_bytes()).hexdigest()==cfg['derived_adapter_sha256']
for c in cfg['cases']:
 for name,h in c['mesh_input_sha256'].items():assert hashlib.sha256((S/'07_fluent_meshes'/f"CFD01_L{c['level']}"/name).read_bytes()).hexdigest()==h
 assert cfg['dt_s']<=c['capillary_dt_screen_s']
source=(S/'run_native_controlled.py').read_text()
for token in ["alpha_step=sv('SV_VOF','phase-2')",'crack_liquid_m3','total_liquid_m3',"boundary_out('crack_exit')","boundary_out('gas_vent')",'phase_flux_step(target)']:assert token in source
result={'status':'PASSED_PRELAUNCH_SOURCE_AND_INPUT_CHECKS','target_physical_validation':'NOT_ESTABLISHED','native_steps':0,'physical_and_solver_setting_assignments_identical_to_parent':len(a),'frozen_meshes':3,'common_dt_below_all_capillary_screens':True,'per_step_native_inventory_and_phase_flux_code_present':True,'scope':'Static code/input check only. Native API execution for added per-step inventory remains untested until actual launch.'}
(S/'PRELAUNCH_CONTRACT_VERIFICATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
