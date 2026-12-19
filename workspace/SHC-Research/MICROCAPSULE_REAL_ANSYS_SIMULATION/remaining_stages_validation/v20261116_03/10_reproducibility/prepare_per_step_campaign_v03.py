from pathlib import Path
import json,hashlib,shutil,py_compile
R=Path(__file__).resolve().parent;BASE=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation';OLD=BASE/'v20261116_02/07_numerical_verification/three_grid_native_study';O=BASE/'v20261116_03';NEW=O/'07_numerical_verification/three_grid_native_study'
st=json.loads((OLD/'CAMPAIGN_STATE.json').read_text());assert st['status']=='FAILED_OR_BLOCKED_REQUIRES_REVIEW' and not st['case_results'];assert not(OLD/'08_fluent_cases').exists()
NEW.mkdir(exist_ok=True)
if not(NEW/'07_fluent_meshes').exists():shutil.copytree(OLD/'07_fluent_meshes',NEW/'07_fluent_meshes')
assert not(NEW/'run_native_controlled.py').exists(),'Frozen adapter already exists'
cfg=json.loads((OLD/'CAMPAIGN_CONFIG.json').read_text());cfg['study_id']='controlled_three_grid_20261116_03';cfg['status']='PREPARED_RESOURCE_BLOCKED_NOT_SUBMITTED';cfg['parent_study_state']=str(OLD/'CAMPAIGN_STATE.json')
for c in cfg['cases']:c['case_id']=c['case_id'].replace('_A01','_A03')
s=(OLD/'run_native_controlled.py').read_text();assert repr(str(OLD))in s;s=s.replace(repr(str(OLD)),repr(str(NEW)))
header="step,time_s,unit_depth_phase2_into_crack_kg_s,represented_into_crack_m3_s\\n"
newheader="step,time_s,unit_depth_phase2_into_crack_kg_s,represented_into_crack_m3_s,crack_liquid_m3,core_liquid_m3,total_liquid_m3,crack_exit_outflow_m3_s,gas_vent_outflow_m3_s\\n"
assert header in s;s=s.replace(header,newheader)
needle="            mass=float(fsv('SV_FLUX','phase-2')[finverse]@cut);volume=mass*g['equivalent_depth_m']/970.\n"
assert needle in s
s=s.replace(needle,needle+'''            alpha_step=sv('SV_VOF','phase-2')[inverse]
            crack_v=float(alpha_step[crack]@areas[crack]*g['equivalent_depth_m']);core_v=float(alpha_step[core]@areas[core]*g['equivalent_depth_m']);total_v=float(alpha_step@areas*g['equivalent_depth_m'])
            def boundary_out(name):
                values=np.asarray(solver.fields.solution_variable_data.get_data(variable_name='SV_FLUX',zone_names=[name],domain_name='phase-2')[name])
                return float(values.sum())*g['equivalent_depth_m']/970.
            exit_q=boundary_out('crack_exit');vent_q=boundary_out('gas_vent')
            native_time=float(s.solution.run_calculation.transient_controls.flow_time.get_state())
            if abs(native_time-step*a.dt)>1e-13:raise RuntimeError('Per-step diagnostic time mismatch')
''')
old="fp.write(f'{step},{step*a.dt:.17g},{mass:.17g},{volume:.17g}\\n')";new="fp.write(f'{step},{native_time:.17g},{mass:.17g},{volume:.17g},{crack_v:.17g},{core_v:.17g},{total_v:.17g},{exit_q:.17g},{vent_q:.17g}\\n')"
assert old in s;s=s.replace(old,new)
s=s.replace('neck_phase_flux_per_step.csv','phase_inventory_and_flux_per_step.csv')
p=NEW/'run_native_controlled.py';p.write_text(s);py_compile.compile(str(p),doraise=True)
cfg['derived_adapter_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();cfg['adapter_changes']+=['Continuation03: native phase2 cell-VOF inventories and both external phase2 face outflows recorded on EVERY step along with oriented crack-entry flux. Diagnostic-only change.'];cfg['per_step_inventory_and_flux']=True
(NEW/'CAMPAIGN_CONFIG.json').write_text(json.dumps(cfg,indent=2))
runner=(R/'run_three_grid_study_v2_20261116.py').read_text();runner=runner.replace('remaining_stages_validation/v20261116_02','remaining_stages_validation/v20261116_03').replace("'--attempt','A01'","'--attempt','A03'").replace("spatial-study-v2'","spatial-study-v3'")
p=R/'run_three_grid_study_v03_20261116.py';p.write_text(runner);py_compile.compile(str(p),doraise=True)
record={'status':'PREPARED_NOT_LAUNCHED','parent_wait_expired':True,'parent_native_case_count':0,'source_physics_unchanged':True,'common_dt_s':cfg['dt_s'],'common_end_s':cfg['common_end_time_s'],'steps':cfg['steps'],'cases':[c['case_id']for c in cfg['cases']],'adapter_sha256':cfg['derived_adapter_sha256'],'runner':str(p),'per_step_fields':['native phase2 entrance face flux','native phase2 cell inventory in original crack set','native phase2 core/global inventories','native phase2 crack_exit and gas_vent flux'],'diagnostic_file':'phase_inventory_and_flux_per_step.csv','native_case_data_cadence':cfg['cadence'],'original_gate_m':4e-6}
(NEW/'PREPARATION_CHECK.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2))
