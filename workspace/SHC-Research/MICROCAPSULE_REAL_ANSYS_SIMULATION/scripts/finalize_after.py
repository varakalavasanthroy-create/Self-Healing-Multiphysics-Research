"""Durable bounded Prefect follow-on, independent of a live LLM conversation."""
import datetime,json,os,sys,time,urllib.request,uuid,re
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE/'scripts'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback only')
from prefect import flow,get_run_logger
from prefect.context import get_run_context
from postprocess import run as postprocess
@flow(name='shc-capsule-completion-gated-finalizer',retries=0,persist_result=True)
def run(name):
    if not re.fullmatch(r'CFD0[1-5]_L[0-2]_A\d{2}',name):raise ValueError('Invalid case schema')
    dispatch=json.loads((BASE/'17_execution_logs'/f'{name}_dispatch.json').read_text());identifier=str(uuid.UUID(dispatch['prefect_flow_id']));record={'execution_id':name,'prefect_flow_id':str(get_run_context().flow_run.id),'upstream_prefect_id':identifier,'status':'WAITING_FOR_ACTUAL_SOLVER_FLOW','video_exported':False}
    dest=BASE/'17_execution_logs'/f'{name}_finalizer.json'
    if dest.exists():raise FileExistsError('Finalizer already reserved')
    def save():
        tmp=dest.with_suffix('.tmp');tmp.write_text(json.dumps(record,indent=2));tmp.replace(dest)
    save();log=get_run_logger();deadline=time.monotonic()+7500
    try:
        while time.monotonic()<deadline:
            with urllib.request.urlopen('http://127.0.0.1:4200/api/flow_runs/'+identifier,timeout=10) as r:upstream=json.load(r)['state']['type']
            if upstream=='COMPLETED':break
            if upstream in ['FAILED','CRASHED','CANCELLED','CANCELLING']:raise RuntimeError('Upstream is '+upstream+'; no movie or dependent CFD jobs authorized')
            time.sleep(10)
        else:raise TimeoutError('Bounded finalizer wait ended; outcome unverified; no replay')
        record['status']='VERIFYING_ACTUAL_RELEASE_BEFORE_RENDER';save();result=postprocess(name)
        record.update(status='COMPLETED_ACTUAL_FLOW_DEMONSTRATION',video_exported=True,video=result['video'],scope='Prescribed-open finite capsule flow only; no physical validation or computed shell rupture');save();return record
    except Exception as e:record.update(status='FAILED_NO_ACCEPTED_VIDEO',reason=str(e));save();raise
if __name__=='__main__':run(sys.argv[1])
