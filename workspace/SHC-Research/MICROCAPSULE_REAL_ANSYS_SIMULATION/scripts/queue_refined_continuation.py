"""Wait without touching an existing engineering process, then try once.
The previous A03 submission was refused before launching a solver; preserved.
"""
import os,sys,json,time,datetime
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE/'scripts'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback only')
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import verify_baseline
@flow(name='shc-defer-refined-continuation-until-workstation-free',retries=0)
def run():
    import psutil
    out=BASE/'14_numerical_verification/refined_continuation_queue_20261115_01';out.mkdir(exist_ok=False)
    state={'prefect_id':str(get_run_context().flow_run.id),'status':'WAITING_FOR_EXISTING_ENGINEERING_APPLICATION',
      'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'parent':'CFD01_L1_A01','candidate':'CFD01_L1_A04',
      'additional_steps':1200,'expected_end_time_s':16e-6,'dt_s':5e-9,'automatic_retries':0,
      'may_stop_other_processes':False,'may_change_physics':False,'scientific_validation':'NOT_ESTABLISHED'}
    def save():
        t=out/'RESULT.tmp';t.write_text(json.dumps(state,indent=2));t.replace(out/'RESULT.json')
    save()
    try:
        verify_baseline();deadline=time.monotonic()+3600
        while time.monotonic()<deadline:
            busy=[{'pid':p.pid,'name':p.info['name']} for p in psutil.process_iter(['name'])
              if (p.info['name'] or '').lower() in {'ansys261.exe','fluent.exe','fl2610.exe','matlab.exe'}]
            state['waiting_for']=busy;save()
            if not busy:break
            time.sleep(10)
        else:raise TimeoutError('Engineering application still active after1hour; no solver started')
        from extend_flow import run as continue_native
        state['status']='SUBMITTING_ONE_NATIVE_CONTINUATION';save()
        actual=continue_native('CFD01_L1_A01','CFD01_L1_A04',1200)
        state.update(status='NATIVE_CONTINUATION_EXECUTED_REQUIRES_REVIEW',native_record=str(BASE/'08_fluent_cases/CFD01_L1_A04/execution.json'),
          steps_completed=actual['steps_completed'],physical_time_s=actual['time_s'],baseline_unchanged=verify_baseline());save()
        return state
    except Exception as e:state.update(status='STOPPED_REQUIRES_REVIEW',reason=str(e)[:700]);save();raise
if __name__=='__main__':run()
