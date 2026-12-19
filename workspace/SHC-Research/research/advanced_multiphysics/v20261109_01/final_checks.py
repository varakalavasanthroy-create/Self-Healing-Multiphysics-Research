"""Read-only result audit. Does not submit or resume engineering jobs."""
import datetime,json,math,sys,urllib.request
from pathlib import Path
import psutil
from PIL import Image
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[2]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE))
from audit import sha,save
from workflows.evidence_research import verify_baseline

def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def matches(folder,entries):return bool(entries) and all((folder/n).is_file() and sha(folder/n)==h for n,h in entries.items())
def run():
    result={'execution_id':BASE.name,'observed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'physical_validation':'NOT_ESTABLISHED'}
    result['historical_baseline_files_unchanged']=verify_baseline()
    baseline=load(BASE/'BASELINE.json')['files']
    changed=[n for n,h in baseline.items() if not (ROOT/n).is_file() or sha(ROOT/n)!=h]
    approved={'scripts/phone_dashboard.py':'phone_dashboard.before.py','scripts/run_healing_native.py':'run_healing_native.before.py'}
    result['initial_snapshot']={'files':len(baseline),'unchanged':len(baseline)-len(changed),'intentional_changes':changed,'backup_hashes_match':all(sha(BASE/'backups'/approved[n])==baseline[n] for n in changed if n in approved)}
    assert set(changed)==set(approved) and result['initial_snapshot']['backup_hashes_match']
    native=load(BASE/'STRUCTURAL_EXECUTION.json');matlab=load(BASE/'matlab_after/checks.json')
    cases=[]
    for item in native['cases']:
        folder=BASE/'mechanical'/item['name'];ex=load(folder/'execution.json')
        mr=next(r for r in matlab['fracture'] if r['case_name']==item['name']);pr=item['comparison']
        differences={k:abs(mr[k]-pr[k]) for k in ['KI_FE','KII_FE','KIII_FE','J_FE_J_m2','J_relative_error']}
        equivalent=all(math.isclose(mr[k],pr[k],rel_tol=1e-12,abs_tol=1e-12) for k in differences)
        good=matches(folder,ex['output_checksums'])
        assert good and equivalent and ex['exit_code']==0 and ex['solver_error_markers']==0
        cases.append({'case':item['name'],'hashes_match':good,'matlab_python_agree':equivalent,'max_absolute_reduction_difference':max(differences.values()),'warnings':ex['solver_warning_markers']})
    result['fracture_cases']=cases
    result['shell_cases']=[]
    for level in range(3):
        folder=BASE/'mechanical'/f'shell_{level}';ex=load(folder/'execution.json');good=matches(folder,ex['output_sha256'])
        assert good and ex['exit_code']==0 and ex['solver_error_markers']==0
        result['shell_cases'].append({'level':level,'hashes_match':good,'warnings':ex['solver_warning_markers']})
    reg=load(BASE/'matlab_before/checks.json')['regression']
    result['matlab_tests']={k:{z:v[z] for z in ['total','passed','failed','incomplete']} for k,v in reg.items() if isinstance(v,dict) and 'total' in v}
    result['matlab_tests_excluded']=reg['optionalExcludedTests']
    result['matlab_version']=matlab['matlab_version']
    result['prefect']=[]
    for label,identifier in [('structural',native['prefect_flow_id']),('restart','6a94d97b-8e93-454b-af1a-3b7305cc654f'),('production_guard_smoke','7fbf47ca-5354-4d23-a1e3-9e5d1e2dd2ce'),('video_encoding','67234762-2cb2-4302-958b-f96162d3d063'),('failed_refinement','e57b011e-6e18-4ae5-8401-6a25a6a5bcbb')]:
        try:
            with urllib.request.urlopen('http://127.0.0.1:4200/api/flow_runs/'+identifier,timeout=5) as response:d=json.load(response)
            row={'label':label,'id':identifier,'state':d['state']['type'],'name':d['name']}
        except Exception as e:row={'label':label,'id':identifier,'state':'UNVERIFIED','error_type':type(e).__name__}
        result['prefect'].append(row)
    fluid=ROOT/'simulation_capsule_healing/v20261109_01/fluent'
    probe=load(BASE/'fluent/restart_guard_01/execution.json')
    result['restart_checkpoint_unchanged']=matches(fluid/'common_fine_03',probe['source_sha256'])
    assert result['restart_checkpoint_unchanged']
    smoke=load(fluid/'guard_smoke_04/execution.json')
    result['guard_smoke']={k:smoke[k] for k in ['status','steps_completed','time_s','source_snapshot_sha256_unchanged']}
    assert sha(ROOT/'scripts/run_healing_native.py')==smoke['source_sha256'] and smoke['steps_completed']==20 and smoke['source_snapshot_sha256_unchanged']
    fine=load(fluid/'common_fine_03/history.json');dt=1.5625e-8
    rejected=[{'step':r['index'],'expected_time_s':r['index']*dt,'observed_time_s':r['time_s'],'liquid_volume_per_depth_m2':r['liquid_volume_m3_unit_depth']} for r in fine if not math.isclose(r['index']*dt,r['time_s'],rel_tol=1e-9,abs_tol=1e-14)]
    save(BASE/'INVALID_FINE_SNAPSHOTS.json',{'source':str(fluid/'common_fine_03'),'reason':'Native solve stopped advancing after divergence; later requested-step fields are invalid. Preserve originals, exclude from scientific exports.','rejected_history_rows':rejected,'fine_run_validation':'FAILED','earlier_steps':'Time-consistent only; not independently numerically verified'})
    result['invalid_fine_snapshot_count']=len(rejected)
    figures=load(BASE/'FIGURE_MANIFEST.json');result['figures']=[]
    for item in figures:
        assert matches(ROOT,item['source_sha256'])
        outs=[ROOT/p for p in item['outputs']];assert all(p.is_file() and p.stat().st_size>0 for p in outs)
        with Image.open(outs[0]) as im:dimensions=list(im.size);im.verify()
        result['figures'].append({'figure_id':item['figure_id'],'source_hashes_match':True,'png_dimensions':dimensions,'exports':{str(p.relative_to(ROOT)):sha(p) for p in outs}})
    media=ROOT/'simulation_capsule_healing/v20261109_01/animations/common_middle_03_v2'
    frames=load(media/'frame_manifest.json')
    assert len(frames)==51 and all(sha(ROOT/r['source_npz'])==r['source_sha256'] and (media/'frames'/r['frame']).is_file() for r in frames)
    result['animation']=load(media/'mp4_verification.json')
    result['animation'].update(frame_source_hashes_match=True,mp4_sha256=sha(media/'computed_capillary.mp4'),gif_sha256=sha(media/'preview.gif'))
    assert result['animation']['passed']
    result['dashboard']=load(BASE/'DASHBOARD_COMPONENT_TEST.json');assert result['dashboard']['status']=='PASSED'
    result['active_engineering_processes']=[p.info for p in psutil.process_iter(['pid','name']) if (p.info['name'] or '').lower() in {'ansys261.exe','fluent.exe','fl2610.exe','matlab.exe'}]
    result['available_ram_GiB']=psutil.virtual_memory().available/1024**3
    result['scope']='Artifact integrity and independent reductions verified; advanced target fracture/chemistry not validated; CFD refinement failed'
    save(BASE/'FINAL_CHECKS.json',result)
    print(json.dumps({k:result[k] for k in ['historical_baseline_files_unchanged','initial_snapshot','prefect','invalid_fine_snapshot_count','active_engineering_processes']},indent=2))
if __name__=='__main__':run()
