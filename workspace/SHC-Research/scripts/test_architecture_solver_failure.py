"""One controlled native solver-error test inside a real Prefect flow."""
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
from prefect import flow,task
from prefect.context import get_run_context
from prefect.cache_policies import NO_CACHE
from workflows.evidence_research import fixed_resource_slot
from shc.architecture_state import BASE,Registry,utc,file_sha

@task(retries=0,cache_policy=NO_CACHE)
def expect_native_failure(case_id,flow_run_id):
    folder=BASE/'faults'/case_id;folder.mkdir(parents=True,exist_ok=False)
    text='/BATCH\n/CLEAR,NOSTART\n/FILNAME,controlled_error\n/PREP7\nFINISH\n/SOLU\nANTYPE,STATIC\nSOLVE\nFINISH\n/EXIT,NOSAVE\n'
    (folder/'input.inp').write_text(text,encoding='ascii')
    command=['C:/Program Files/ANSYS Inc/v261/ansys/bin/winx64/ANSYS261.exe','-b','-smp','-np','2','-m','1024','-j','controlled_error','-i','input.inp','-o','solver.out']
    with fixed_resource_slot('heavy-solver.lock'):
        with (folder/'launcher.log').open('wb') as out:result=subprocess.run(command,cwd=folder,stdout=out,stderr=subprocess.STDOUT,timeout=90,creationflags=subprocess.CREATE_NO_WINDOW)
    raw=(folder/'solver.out').read_text(encoding='utf-8',errors='replace');errors=raw.count('*** ERROR ***');rst=list(folder.glob('*.rst'))
    report={'execution_id':'architecture_f_20261108_01','observed_at':utc(),'case_id':case_id,'prefect_run_id':flow_run_id,
        'test':'CONTROLLED_EMPTY_MODEL_EXPECTED_NATIVE_SOLVER_FAILURE','solver_exit_code':result.returncode,'actual_error_markers':errors,'rst_files':[p.name for p in rst],
        'expected_failure_detected':errors>0 and not rst,'automatic_retry_count':0,'input_sha256':file_sha(folder/'input.inp'),'output_sha256':file_sha(folder/'solver.out')}
    (folder/'test_report.json').write_text(json.dumps(report,indent=2));(BASE/'SOLVER_FAILURE_TEST.json').write_text(json.dumps(report,indent=2))
    if not report['expected_failure_detected']:raise RuntimeError('Expected controlled native error was not verified')
    return report

@flow(name='shc-architecture-f-controlled-native-failure-test',retries=0)
def controlled_failure():
    case=str(uuid.uuid4());reg=Registry();old=reg.reserve(case,{'operation':'controlled_empty_model_error_v1'},str(get_run_context().flow_run.id))
    if old:return {'no_test_replayed':True,'previous_case':old['id']}
    try:
        result=expect_native_failure(case,str(get_run_context().flow_run.id));reg.finish(case,'COMPLETED',result);reg.event(case,'controlled_solver_failure','WORKING',{'activity':'EXPECTED_NATIVE_ERROR_DETECTED','physical_result':False});return result
    except Exception as e:reg.finish(case,'FAILED',{'error':type(e).__name__});raise

if __name__=='__main__':controlled_failure()
