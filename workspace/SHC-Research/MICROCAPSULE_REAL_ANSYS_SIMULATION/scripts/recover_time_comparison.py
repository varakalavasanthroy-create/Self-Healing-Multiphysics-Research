"""Recover completed native results; no solver launch, retry or gate overwrite."""
import os,sys,json,hashlib,datetime,csv
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import verify_baseline
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
@flow(name='shc-recover-native-time-comparison-no-resolve',retries=0)
def run():
    out=BASE/'14_numerical_verification/isolated_time_recovery_20261115_01';out.mkdir(exist_ok=False)
    old=read(BASE/'14_numerical_verification/isolated_time_20261110_01/RESULT.json')
    (out/'PREVIOUS_STALE_RECEIPT.json').write_text(json.dumps(old,indent=2))
    candidate=BASE/'08_fluent_cases/CFD01_L1_A02';reference=BASE/'08_fluent_cases/CFD01_L1_A01'
    cfg=read(candidate/'execution.json');assert cfg['status']=='EXECUTED_REQUIRES_INDEPENDENT_RELEASE_AND_CONSERVATION_CHECKS'
    mesh=BASE/'07_fluent_meshes/CFD01_L1'
    assert all(sha(mesh/n)==h for n,h in old['mesh_sha256'].items())
    h=read(candidate/'history.json');r=read(reference/'history.json')
    flux=np.loadtxt(candidate/'liquid_flux.out',skiprows=3,ndmin=2)
    assert np.array_equal(flux[:,0],np.arange(1,1201))
    g=cfg['geometry'];initial=h[0]['total_liquid_m3']
    net=np.r_[0,np.cumsum(flux[:,1:].sum(axis=1))*cfg['configuration']['dt']*g['equivalent_depth_m']/970]
    balance=float(max(abs(v['total_liquid_m3']-initial-net[v['step']])/initial for v in h))
    for v in h:
        assert sha(BASE/v['data_file'])==v['data_sha256'] and sha(BASE/v['npz'])==v['npz_sha256']
    comparisons=[]
    for v in r:
        m=[x for x in h if abs(x['physical_time_s']-v['physical_time_s'])<1e-14]
        if m:
            x=m[0];comparisons.append({'physical_time_s':v['physical_time_s'],
              'reference_crack_m3':v['crack_liquid_m3'],'candidate_crack_m3':x['crack_liquid_m3'],
              'reference_core_m3':v['capsule_liquid_m3'],'candidate_core_m3':x['capsule_liquid_m3']})
    assert len(comparisons)>=4
    with (out/'COMMON_TIME_COMPARISON.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=comparisons[0]);w.writeheader();w.writerows(comparisons)
    result={'prefect_id':str(get_run_context().flow_run.id),'date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'status':'RECOVERED_COMPLETED_NATIVE_TIME_DIAGNOSTIC','original_reporting_failure':'NumPy boolean not JSON serializable',
      'solver_restarted':False,'original_failed_gate_overwritten':False,'native_case':'CFD01_L1_A02',
      'completed_steps':cfg['steps_completed'],'physical_end_time_s':cfg['time_s'],
      'maximum_relative_mass_residual':balance,'conservation_budget_passed':bool(balance<=.001),
      'final_crack_filling_fraction':h[-1]['crack_filling_fraction'],
      'final_equivalent_crack_length_m':h[-1]['equivalent_crack_liquid_length_m'],
      'original_4um_length_screen_passed':bool(h[-1]['equivalent_crack_liquid_length_m']>=4e-6),
      'common_time_comparisons':comparisons,'mesh_convergence':'NOT_ESTABLISHED',
      'time_convergence':'NOT_ESTABLISHED','physical_validation':'NOT_ESTABLISHED','baseline_unchanged':verify_baseline()}
    (out/'RESULT.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    assert json.loads((out/'RESULT.json').read_text())['status']==result['status']
    return result
if __name__=='__main__':run()
