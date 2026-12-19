"""Approved bounded CFD02-05 follow-on, AFTER actual CFD01 media acceptance.

No retries, unrestricted agent loop, recurring service or cloud dependency.
"""
import json,os,sys,time,urllib.request,uuid,re
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE/'scripts'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback only')
from prefect import flow
from prefect.context import get_run_context
from capsule_geometry import generate
from dispatch import run as solve
from postprocess import run as postprocess
from readback_states import check as readback
from workflows.evidence_research import fixed_resource_slot,verify_baseline
from shc.core import resources
@flow(name='shc-approved-capsule-straight-to-branched-campaign',retries=0,persist_result=True)
def run(upstream_name):
    if not re.fullmatch(r'CFD01_L[0-2]_A\d{2}',upstream_name):raise ValueError('Invalid upstream case')
    path=BASE/'17_execution_logs/CRACK_CASE_CAMPAIGN.json'
    if path.exists():raise FileExistsError('Campaign already reserved; inspect state, never replay automatically')
    upstream=json.loads((BASE/'17_execution_logs'/f'{upstream_name}_finalizer.json').read_text());identifier=str(uuid.UUID(upstream['prefect_flow_id']))
    state={'prefect_flow_id':str(get_run_context().flow_run.id),'upstream_finalizer':identifier,'upstream_case':upstream_name,'status':'WAITING_FOR_CFD01_ACTUAL_RELEASE_VIDEO','cases':[],'scope':'User-approved2D prescribed-opening demonstrations; not calibration, fracture, curing or experimental validation','future_3D_and_other_capsules':'NOT_STARTED; require separate geometry and numerical qualification'}
    def save():
        tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(state,indent=2));tmp.replace(path)
    save();deadline=time.monotonic()+7500
    try:
        while time.monotonic()<deadline:
            with urllib.request.urlopen('http://127.0.0.1:4200/api/flow_runs/'+identifier,timeout=10) as r:status=json.load(r)['state']['type']
            if status=='COMPLETED':break
            if status in ['FAILED','CRASHED','CANCELLED','CANCELLING']:raise RuntimeError('CFD01 finalizer '+status+'; no further cases launched')
            time.sleep(10)
        else:raise TimeoutError('CFD01 finalizer wait expired; no dependent jobs')
        verify_baseline()
        # The first finalizer was loaded before the optional readback addition.
        # Make that additional native DAT verification explicit before any next case.
        if not (BASE/'14_numerical_verification'/f'{upstream_name}_native_readback/RESULT.json').exists():
            with fixed_resource_slot('heavy-solver.lock'):resources(ROOT);readback(upstream_name)
        for case in ['CFD02','CFD03','CFD04','CFD05']:
            state['status']='GENERATING_'+case;save();resources(ROOT);generate(case,0)
            state['status']='RUNNING_'+case;save();name=case+'_L0_A01'
            solve(case,'A01',0,1200,2.5e-8,40)
            state['status']='VERIFYING_AND_RENDERING_'+case;save();postprocess(name)
            state['cases'].append({'case':name,'status':'EXECUTED_FLOW_DEMONSTRATION_ONLY','acceptance_file':f'14_numerical_verification/{name}_acceptance.json'});save()
        state['status']='COMPLETED_BOUNDED_2D_FLOW_CAMPAIGN';save();return state
    except Exception as e:state.update(status='FAILED_DEPENDENT_WORK_STOPPED',reason=str(e));save();raise
if __name__=='__main__':run(sys.argv[1])
