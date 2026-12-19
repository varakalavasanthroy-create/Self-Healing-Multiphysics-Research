"""Prefect-owned result acceptance, native-field rendering and MATLAB check."""
import os,sys,json
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE/'scripts'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback Prefect required')
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import fixed_resource_slot,matlab_batch,q,verify_baseline
from shc.core import resources
from verify_release import verify
from render_release import render
from readback_states import check as readback
@flow(name='shc-real-capsule-field-validation-and-animation',retries=0,persist_result=True)
def run(name):
    verify_baseline();proof=verify(name)
    if proof['release_animation_acceptance']!='PASSED':raise RuntimeError('Release/animation acceptance failed; no video created')
    with fixed_resource_slot('heavy-solver.lock'):
        resources(ROOT);readback(name)
    render(name)
    logs=BASE/'17_execution_logs'/f'{name}_matlab';logs.mkdir(exist_ok=False)
    with fixed_resource_slot('heavy-solver.lock'):
        resources(ROOT)
        matlab_batch(f"addpath('{q(BASE/'13_matlab_validation')}');validateAndEncode('{q(BASE)}','{name}');",logs)
    result=json.loads((BASE/'13_matlab_validation'/name/'MATLAB_VALIDATION_AND_VIDEO.json').read_text())
    (BASE/'15_reports'/f'{name}_postprocessing.json').write_text(json.dumps({'prefect_flow_id':str(get_run_context().flow_run.id),'name':name,'status':'EXECUTED_FLOW_DEMONSTRATION_ONLY','matlab':result,'structural_rupture':'PRESCRIBED_NOT_COMPUTED','physical_validation':'NOT_ESTABLISHED'},indent=2))
    return result
if __name__=='__main__':run(sys.argv[1])
