"""Export an explicitly unverified diagnostic movie from proven native states."""
import json,os,sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE/'scripts'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback only')
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import fixed_resource_slot,matlab_batch,q,verify_baseline
from shc.core import resources
from verify_evidence_animation import check
from readback_states import check as readback
from render_release import render
@flow(name='shc-capsule-diagnostic-native-evidence-video',retries=0)
def run(name):
    verify_baseline();decision=check(name)
    if decision['status']!='TRACEABILITY_PASSED':raise RuntimeError('Native data evidence failed; no video')
    with fixed_resource_slot('heavy-solver.lock'):
        resources(ROOT);readback(name)
    render(name,True)
    logs=BASE/'17_execution_logs'/f'{name}_matlab_evidence';logs.mkdir(exist_ok=False)
    with fixed_resource_slot('heavy-solver.lock'):
        resources(ROOT);matlab_batch(f"addpath('{q(BASE/'13_matlab_validation')}');validateAndEncode('{q(BASE)}','{name}',true);",logs)
    result=json.loads((BASE/'13_matlab_validation'/name/'MATLAB_VALIDATION_AND_VIDEO.json').read_text())
    (BASE/'15_reports'/f'{name}_diagnostic_video.json').write_text(json.dumps({'prefect_flow_id':str(get_run_context().flow_run.id),'status':'EXECUTED_DIAGNOSTIC_NATIVE_MOVIE','numerical_prediction_accepted':False,'original_resolution_screen':decision['original_resolution_screen_passed'],'video':result['video'],'physical_end_time_s':result['physical_end_time_s'],'physical_validation':'NOT_ESTABLISHED'},indent=2))
    return result
if __name__=='__main__':run(sys.argv[1])
