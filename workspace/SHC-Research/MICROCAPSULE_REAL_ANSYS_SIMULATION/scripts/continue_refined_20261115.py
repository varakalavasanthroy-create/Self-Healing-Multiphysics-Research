"""Continue the completed refined native state, not a repeat initial solve."""
import os,sys,json,datetime
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE/'scripts'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback only')
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import verify_baseline
@flow(name='shc-continue-refined-capsule-to16us',retries=0)
def run():
    out=BASE/'14_numerical_verification/refined_continuation_20261115_01';out.mkdir(exist_ok=False)
    state={'prefect_id':str(get_run_context().flow_run.id),'status':'PREFLIGHT',
      'date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'parent':'CFD01_L1_A01',
      'candidate':'CFD01_L1_A03','purpose':'Continue from10us to16us with unchanged mesh, physics and5ns dt; not a convergence or target-validation claim',
      'automatic_retries':0,'other_crack_cases':'NOT_SUBMITTED','mechanical_rupture_computed':False,
      'curing_computed':False,'mechanical_recovery_computed':False}
    def save():
        p=out/'RESULT.tmp';p.write_text(json.dumps(state,indent=2,allow_nan=False));p.replace(out/'RESULT.json')
    save()
    try:
        verify_baseline()
        from extend_flow import run as continue_native
        state['status']='RUNNING_NATIVE_CONTINUATION';save()
        actual=continue_native('CFD01_L1_A01','CFD01_L1_A03',1200)
        folder=BASE/'08_fluent_cases/CFD01_L1_A03';h=json.loads((folder/'history.json').read_text())
        flux=np.loadtxt(folder/'liquid_flux.out',skiprows=3,ndmin=2)
        assert np.array_equal(flux[:,0],np.arange(1,3201))
        dt=actual['configuration']['dt'];depth=actual['geometry']['equivalent_depth_m']
        assert dt==5e-9 and actual['steps_completed']==3200
        net=np.r_[0,np.cumsum(flux[:,1:].sum(axis=1))*dt*depth/970]
        initial=h[0]['total_liquid_m3'];mass=float(max(abs(r['total_liquid_m3']-initial-net[r['step']])/initial for r in h))
        state.update(status='EXECUTED_REQUIRES_NUMERICAL_REVIEW',physical_end_time_s=h[-1]['physical_time_s'],
          completed_steps=actual['steps_completed'],maximum_relative_mass_residual=mass,
          conservation_budget_passed=bool(mass<=.001),final_crack_filling_fraction=h[-1]['crack_filling_fraction'],
          equivalent_crack_length_m=h[-1]['equivalent_crack_liquid_length_m'],
          original4um_screen_passed=bool(h[-1]['equivalent_crack_liquid_length_m']>=4e-6),
          mesh_time_verification='NOT_ESTABLISHED',physical_validation='NOT_ESTABLISHED',
          baseline_unchanged=verify_baseline());save();return state
    except Exception as e:state.update(status='FAILED_REQUIRES_REVIEW',reason=str(e)[:700]);save();raise
if __name__=='__main__':run()
