"""Manual read-only-evidence Prefect flow. No schedules, retry or solver dispatch."""
import os,sys,json,uuid,datetime
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE))
from SCIENTIFIC_GATE_ENGINE.engine import downstream,sha
from research_workflow import workers

def evaluate():
    evidence=workers.snapshots();cases=workers.verify_candidates();pressure=workers.registered_pressure();native=workers.inspect_native();j=workers.independent_j_evidence();mesh=workers.mesh_quality()
    gates={str(s):downstream(s,'G01_C01_M2',pressure['outcome']) for s in range(7,15)}
    return dict(mode='READ_ONLY_EVIDENCE_DRY_RUN',integrity=evidence,candidates=cases,contact=pressure,homogeneous_J=j,native=native,mesh=mesh,downstream=gates,matlab=workers.matlab_test_plan(),new_solver_processes=0,registry_changes=0,experimental_validation='NONE')

def main():
    ident=str(uuid.uuid4());folder=BASE/'research_workflow/runs'/ident;folder.mkdir(parents=True,exist_ok=False)
    inputs=dict(scientific_source_manifest_sha256=sha(BASE/'SCIENTIFIC_SOURCE_MANIFEST.json'),implementation_sha256={p.relative_to(BASE).as_posix():sha(p) for p in [Path(__file__),BASE/'research_workflow/workers.py',BASE/'SCIENTIFIC_GATE_ENGINE/engine.py',BASE/'research_workflow/solver_guard.py']},scope='READ_ONLY_NO_SOLVER_OR_INFERENCE')
    (folder/'INPUT_MANIFEST.json').write_text(json.dumps(inputs,indent=2),encoding='utf-8')
    def event(state,detail):
        with (folder/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),task_id=ident,state=state,detail=detail))+'\n')
    event('PREPARED',dict(stage='INTEGRATION_DRY_RUN',case_id=None,input_manifest_sha256=sha(BASE/'SCIENTIFIC_SOURCE_MANIFEST.json'),resources='CPU-only read-only postprocessing',retry=False))
    # Per-process settings only; do not mutate a user profile or start a server.
    os.environ.update(PREFECT_API_URL='http://127.0.0.1:4200/api',PREFECT_SERVER_EPHEMERAL_ENABLED='false',PREFECT_SERVER_ALLOW_EPHEMERAL_MODE='false',PREFECT_HOME=str(folder/'prefect_home'),PREFECT_SERVER_ANALYTICS_ENABLED='false',PREFECT_CLIENT_METRICS_ENABLED='false',PREFECT_LOGGING_TO_API_ENABLED='false',PREFECT_RESULTS_PERSIST_BY_DEFAULT='false',PREFECT_LOCAL_STORAGE_PATH=str(folder/'prefect_storage'),DO_NOT_TRACK='1')
    from prefect import flow,task
    from prefect.runtime import flow_run
    @task(name='verify-immutable-source-snapshots',retries=0,persist_result=False)
    def source_task():return workers.snapshots()
    @task(name='verify-240-canonical-candidates',retries=0,persist_result=False)
    def candidate_task():return workers.verify_candidates()
    @task(name='replay-full-patch-contact-norms',retries=0,persist_result=False)
    def contact_task():return workers.registered_pressure()
    @task(name='inspect-native-evidence-and-qualified-J-scope',retries=0,persist_result=False)
    def evidence_task():return dict(native=workers.inspect_native(),J=workers.independent_j_evidence(),mesh=workers.mesh_quality())
    @task(name='enforce-downstream-scientific-gates',retries=0,persist_result=False)
    def admission_task(contact):return {str(s):downstream(s,'G01_C01_M2',contact['outcome']) for s in range(7,15)}
    @flow(name='shc-toolchain-readonly-scientific-integration',retries=0,persist_result=False,log_prints=False)
    def dry_flow():
        a=source_task();b=candidate_task();c=contact_task();d=evidence_task();g=admission_task(c)
        return dict(prefect_run_id=str(flow_run.id),source=a,candidates=b,contact=c,evidence=d,downstream=g,new_solver_processes=0,registry_changes=0,scheduler_completed_is_not_scientific_admission=True)
    event('RUNNING','Manual Prefect flow; no deployments or schedules')
    try:
        result=dry_flow();event('EXECUTED','Prefect orchestration finished; physics gates evaluated separately')
        (folder/'result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        event('NUMERICALLY_VERIFIED',dict(scope='Integrity/ID/pressure replay only',Gate6A=result['contact']['outcome']))
        event('SCIENTIFIC_ADMISSION_REJECTED',dict(reason='Full-patch pressure norms exceed frozen5% thresholds',no_automatic_retry=True))
        for name,h in inputs['implementation_sha256'].items():
            if sha(BASE/name)!=h:raise RuntimeError('Workflow implementation changed during execution')
        out=dict(execution_state='EXECUTED_DRY_RUN',scientific_admission='REJECTED',run_id=ident,run_folder=folder.relative_to(BASE).as_posix(),input_manifest_sha256=sha(folder/'INPUT_MANIFEST.json'),**result)
    except Exception as e:
        event('FAILED_OR_BLOCKED',dict(type=type(e).__name__,reason=str(e)[:500],retry=False))
        # Deterministic fallback is a separate execution, never labelled Prefect success.
        result=evaluate();out=dict(execution_state='DETERMINISTIC_FALLBACK_EXECUTED',prefect_status='FAILED_OR_UNAVAILABLE',prefect_error_type=type(e).__name__,prefect_error=str(e)[:500],run_id=ident,**result)
    (BASE/'WORKFLOW_DRY_RUN_RESULT.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
