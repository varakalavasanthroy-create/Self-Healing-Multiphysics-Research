"""Bounded local review followed by a deterministic same-mesh time-step test.

Does not rewrite acceptance evidence or admit downstream crack cases.
"""
import os,sys,json,hashlib,math,time,datetime
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE/'scripts'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api')
os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback only')
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import verify_baseline
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
@flow(name='shc-capsule-isolated-time-step-diagnostic',retries=0)
def run():
    out=BASE/'14_numerical_verification/isolated_time_20261110_01';out.mkdir(exist_ok=False)
    state={'prefect_id':str(get_run_context().flow_run.id),'status':'PREFLIGHT',
      'date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'reference':'CFD01_L1_A01','candidate':'CFD01_L1_A02',
      'scope':'Same fixed mesh, material inputs, initial state and2CPU; dt5ns versus7.5ns through9us. Two levels only; no order/GCI or convergence-pass claim.',
      'original_acceptance_unchanged':True,'other_crack_cases':'BLOCKED_PENDING_UPSTREAM_NUMERICAL_ACCEPTANCE',
      'mechanical_rupture':'BLOCKED_MISSING_TARGET_FAILURE_LAW','curing':'BLOCKED_MISSING_APPROVED_CATALYST_KINETICS',
      'recovery':'BLOCKED_MISSING_HEALED_MATERIAL_OR_INTERFACE_DATA','automatic_retries':0}
    def save():
        t=out/'RESULT.tmp';t.write_text(json.dumps(state,indent=2));t.replace(out/'RESULT.json')
    save()
    try:
        verify_baseline();reference=BASE/'08_fluent_cases/CFD01_L1_A01';old=read(reference/'execution.json')
        script=BASE/'scripts/run_capsule_native.py'
        if sha(script)!=old['source_sha256']:raise RuntimeError('Native source differs from reference; review required before isolated comparison')
        mesh=BASE/'07_fluent_meshes/CFD01_L1';pins={p.name:sha(p) for p in mesh.iterdir() if p.is_file()}
        g=read(mesh/'geometry.json');bound=.4*math.sqrt(970*g['min_edge_m']**3/(math.pi*.032))
        assert 7.5e-9<=bound and old['processor_count']==2
        acceptance=BASE/'14_numerical_verification/CFD01_L0_A07_acceptance.json';old_acceptance_sha=sha(acceptance)
        state.update(capillary_dt_bound_s=bound,mesh_sha256=pins,native_source_sha256=sha(script));save()
        closed=BASE/'18_fluent_gui_replay/v20261110_04/SESSION.json'
        deadline=time.monotonic()+180
        while time.monotonic()<deadline:
            if read(closed)['status']=='INSPECTION_SESSION_CLOSED':break
            time.sleep(1)
        else:raise RuntimeError('Owned inspection still active; no second solver')
        from local_continuation import run as local_review
        state['status']='LOCAL_MODEL_REVIEW';save();review=local_review()
        state['local_review']=review['directory'];state['status']='RUNNING_NATIVE_TIME_DIAGNOSTIC';save()
        from dispatch import run as dispatch
        candidate=dispatch('CFD01','A02',1,1200,7.5e-9,40,2)
        newdir=BASE/'08_fluent_cases/CFD01_L1_A02';new=read(newdir/'history.json');ref=read(reference/'history.json')
        flux=np.loadtxt(newdir/'liquid_flux.out',skiprows=3,ndmin=2)
        assert np.array_equal(flux[:,0],np.arange(1,1201))
        initial=new[0]['total_liquid_m3'];net=np.r_[0,np.cumsum(flux[:,1:].sum(axis=1))*7.5e-9*g['equivalent_depth_m']/970]
        balance=max(abs(r['total_liquid_m3']-initial-net[r['step']])/initial for r in new)
        comparisons=[]
        for r in ref:
            matches=[v for v in new if abs(v['physical_time_s']-r['physical_time_s'])<1e-14]
            if matches:
                v=matches[0];comparisons.append({'physical_time_s':r['physical_time_s'],
                  'reference_crack_liquid_m3':r['crack_liquid_m3'],'candidate_crack_liquid_m3':v['crack_liquid_m3'],
                  'reference_core_liquid_m3':r['capsule_liquid_m3'],'candidate_core_liquid_m3':v['capsule_liquid_m3']})
        assert len(comparisons)>=4
        assert all(sha(mesh/p)==h for p,h in pins.items()) and sha(acceptance)==old_acceptance_sha
        last=new[-1]
        state.update(status='EXECUTED_TIME_SENSITIVITY_REQUIRES_REVIEW',mass_balance_max_relative=balance,
          conservation_budget_passed=bool(balance<=.001),common_time_comparisons=comparisons,
          final_equivalent_crack_length_m=last['equivalent_crack_liquid_length_m'],
          original_4um_length_screen_passed=last['equivalent_crack_liquid_length_m']>=4e-6,
          mesh_convergence='NOT_ESTABLISHED',time_convergence='NOT_ESTABLISHED',physical_validation='NOT_ESTABLISHED',
          baseline_files_unchanged=verify_baseline());save();return state
    except Exception as e:
        state.update(status='FAILED_REQUIRES_REVIEW',reason=str(e)[:700],error_type=type(e).__name__);save();raise
if __name__=='__main__':run()
