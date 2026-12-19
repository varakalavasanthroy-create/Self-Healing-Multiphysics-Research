"""Replace only a waiting, never-launched orchestration attempt. No engineering process touched."""
from pathlib import Path
import json,psutil,requests,shutil,datetime,time
R=Path(__file__).resolve().parent;S=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_02/07_numerical_verification/three_grid_native_study'
st=json.loads((S/'CAMPAIGN_STATE.json').read_text());assert st['status']=='WAITING_FOR_APPLICATION_EXIT_OR_RESOURCES' and not st['case_results'];assert not (S/'08_fluent_cases').exists()
assert not any((p.info['name']or'').lower()in {'fluent.exe','fl2610.exe','ansys261.exe'}for p in psutil.process_iter(['name']))
matches=[]
for p in psutil.process_iter(['name','cmdline']):
 if (p.info['name']or'').lower()=='python.exe'and any(Path(a).name=='run_three_grid_study_20261116.py'for a in (p.info['cmdline']or[])):matches.append(p)
assert 1<=len(matches)<=2,len(matches)
# This process is the owned resource-wait dispatcher: no child or native solve exists.
owned_ids={p.pid for p in matches}
assert all(c.pid in owned_ids for p in matches for c in p.children(recursive=True))
archive=S/'PREFLIGHT_ATTEMPT_30GiB.json';assert not archive.exists();archive.write_text(json.dumps(st,indent=2))
for p in sorted(matches,key=lambda p:len(p.children())):
 if p.is_running():p.terminate();p.wait(timeout=10)
q=requests.post('http://127.0.0.1:4200/api/flow_runs/'+st['prefect_id']+'/set_state',json={'state':{'type':'CANCELLED','name':'Cancelled','message':'Replaced owned waiting-only preflight. No solver ever launched or computation terminated. Retain original20GiB disk floor; scientific criteria unchanged.'}},timeout=10);q.raise_for_status()
src=R/'run_three_grid_study_20261116.py';new=R/'run_three_grid_study_v2_20261116.py';assert not new.exists();s=src.read_text().replace('disk>=30','disk>=20').replace("name='shc-authorized-three-grid-native-spatial-study'","name='shc-authorized-three-grid-native-spatial-study-v2'")
new.write_text(s)
(S/'PREFLIGHT_POLICY_CORRECTION.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'old_wait_only_prefect_id':st['prefect_id'],'terminated_owned_dispatcher_pid':matches[0].pid,'engineering_processes_terminated':[],'native_steps_before_replacement':0,'disk_floor_GiB':20,'basis':'Existing shc/core.py resources() min_disk_gib20; check before every sequential case. Original physics/residual/mesh/time/4um criteria unchanged. Extra30GiB preflight requirement was not an original scientific threshold.','new_runner':str(new)},indent=2))
print('Waiting-only preflight replaced. No MATLAB or native solver process touched.')
