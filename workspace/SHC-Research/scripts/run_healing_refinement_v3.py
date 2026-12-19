"""Deterministic capillary-only refinement campaign. No local/cloud LLM loop.

This is not a capsule fracture, finite release, cure or recovery simulation.
All heavy children run sequentially through the existing guarded Prefect flow.
"""
import os,sys,json,time,urllib.request,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'scripts'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
from prefect import flow
from run_healing_flow import run as native_run
from compare_healing_run import compare
from workflows.evidence_research import verify_baseline
BASE=ROOT/'simulation_capsule_healing/v20261109_01'
PLAN=[('common_coarse_03',200,4,1.5625e-8,32000),('common_middle_03',400,8,1.5625e-8,32000),('common_fine_03',800,16,1.5625e-8,32000),('time_middle_03',800,16,1.25e-8,40000),('time_fine_03',800,16,1e-8,50000)]

def wait_for_coarse():
    d=json.loads((BASE/'logs/coarse_01_prefect.json').read_text());identifier=d['flow_run_id'];deadline=time.monotonic()+7200
    while time.monotonic()<deadline:
        with urllib.request.urlopen('http://127.0.0.1:4200/api/flow_runs/'+identifier,timeout=10) as r:state=json.load(r)['state']['type']
        if state=='COMPLETED':return
        if state not in {'RUNNING','PENDING','SCHEDULED'}:raise RuntimeError('Upstream coarse Prefect state '+state)
        time.sleep(30)
    raise TimeoutError('Upstream coarse did not complete; no dependent solver started')

def result_gate(row):
    return (row['mass_balance_passed'] and row['alpha_bounded'] and row['meaningful_advance_gate']
      and row['analytical_window_sample_count']>=3 and row['analytical_front_relative_error_window_max']<=.05
      and row['converged_announcements']>=row['inputs']['steps']
      and row['last_reported_step']==row['inputs']['steps']
      and math.isclose(row['final_time_s'],.0005,rel_tol=1e-8))

@flow(name='shc-capillary-space-time-verification-v3',retries=0,persist_result=True)
def run():
    report=BASE/'validation/refinement_campaign_03.json'
    with report.open('x') as reserved:json.dump({'status':'RESERVED'},reserved)
    state={'execution_id':'capsule_healing_20261109_01','date':'2026-11-09','status':'WAITING_FOR_UPSTREAM','purpose':'Synthetic capillary numerical verification only','software':'Fluent2026R1 CPU / PyFluent0.43.0','common_final_time_s':.0005,'plan':PLAN,'physical_validation':'NOT_ESTABLISHED','results':[]}
    def save():
        tmp=report.with_suffix('.tmp');tmp.write_text(json.dumps(state,indent=2));tmp.replace(report)
    save()
    try:
        verify_baseline();wait_for_coarse();coarse=compare('coarse_01')
        if not result_gate(coarse):raise RuntimeError('Coarse base numerical gate failed; retain logs and stop dependent release')
        state['status']='CHECKING_OUTPUT_POLICY_EQUIVALENCE';save()
        native_run(['quiet_pilot_03','--steps','200','--frames','10'])
        pilot=compare('quiet_pilot_03');old=json.loads((BASE/'fluent/coarse_01/history.json').read_text());old20=next(x for x in old if x['index']==200)
        relative=abs(pilot['volume_equivalent_front_m']/old20['x_volume_m']-1)
        state['quiet_policy_equivalence']={'front_relative_difference':relative,'passed':relative<=1e-7 and pilot['mass_balance_passed'],'purpose':'Graphics disabled; original host-return interval preserved; numerical fields must reproduce'};save()
        if not state['quiet_policy_equivalence']['passed']:raise RuntimeError('Output policy changed solution; do not start refinement')
        for name,nx,ny,dt,steps in PLAN:
            state['status']='RUNNING_'+name;save()
            native_run([name,'--nx',str(nx),'--ny',str(ny),'--dt',str(dt),'--steps',str(steps),'--frames','50'])
            row=compare(name);state['results'].append(row);save()
            if not result_gate(row):raise RuntimeError(name+' failed prospective base numerical gate')
        rows={r['execution_id']:r for r in state['results']}
        xf=rows['common_fine_03']['volume_equivalent_front_m'];xm=rows['common_middle_03']['volume_equivalent_front_m']
        xtf=rows['time_fine_03']['volume_equivalent_front_m'];xtm=rows['time_middle_03']['volume_equivalent_front_m']
        state['mesh_front_relative_change']=abs(xf-xm)/abs(xf);state['dt_front_relative_change']=abs(xtf-xtm)/abs(xtf)
        # Also expose advancing displacement, never only x0-dominated absolute fronts.
        state['mesh_advance_relative_change']=abs(xf-xm)/abs(xf-1e-4);state['dt_advance_relative_change']=abs(xtf-xtm)/abs(xtf-1e-4)
        passed=state['mesh_front_relative_change']<=.02 and state['dt_front_relative_change']<=.01
        state['status']='VERIFIED_NUMERICALLY_SYNTHETIC_CAPILLARY' if passed else 'FAILED_REFINEMENT_GATE'
        state['gci']='NOT_CLAIMED: report raw refinement; check asymptotic/monotonic behaviour separately'
        state['capsule_release']='NOT_EXECUTED_BY_THIS_CAMPAIGN';save()
        if not passed:raise RuntimeError('Prospective space/time gate failed')
        return state
    except Exception as e:
        state.update(status='FAILED_OR_BLOCKED',error_type=type(e).__name__,reason=str(e)[:1000]);save();raise
if __name__=='__main__':run()
