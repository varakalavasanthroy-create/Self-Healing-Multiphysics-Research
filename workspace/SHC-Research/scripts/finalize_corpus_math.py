"""One fixed post-review MATLAB verification; no AI or solver-model generation."""
from contextlib import closing
import json
import os
from pathlib import Path
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api')
os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
from prefect import flow
from shc.desktop_health import api
from shc.phone_jobs import PhoneLedger
from shc.literature_inventory import file_hash
import psutil
BASE=ROOT/'research/literature/v20261108_corpus_01'
JOB='eba162cc-f6dd-4c63-a8af-8d573b19cf08'

def safe_to_run(job_state,slot_count,owner_alive):
    return job_state in {'COMPLETED','FAILED','CRASHED','CANCELLED'} and slot_count==0 and not owner_alive

@flow(name='shc-post-corpus-fixed-mathematical-verification',retries=0)
def finalize():
    marker=BASE/'POST_REVIEW_MATH_RESERVATION.json'
    with marker.open('x',encoding='utf-8') as f:json.dump({'state':'WAITING','source_sha256':file_hash(Path(__file__)),'automatic_retries':0},f)
    owner=json.loads((BASE/'LOCAL_REVIEW_BACKGROUND_PROCESS.json').read_text())['pid']
    deadline=time.monotonic()+7200
    while time.monotonic()<deadline:
        state=api('/flow_runs/'+JOB)['state']['type']
        limit=api('/v2/concurrency_limits/shc-heavy-solver')
        alive=False
        if psutil.pid_exists(owner):
            try:alive=any(str(ROOT/'scripts/run_corpus_review.py').casefold() in a.casefold() for a in psutil.Process(owner).cmdline())
            except psutil.Error:alive=True
        if safe_to_run(state,limit['active_slots'],alive):break
        time.sleep(20)
    else:raise TimeoutError('Review owner/resource did not become quiescent; no numerical action started')
    marker.write_text(json.dumps({'state':'STARTED','source_sha256':file_hash(Path(__file__)),'automatic_retries':0},indent=2))
    env=os.environ.copy();env.pop('PYTHONHOME',None);env.pop('PYTHONPATH',None)
    for script,log in [('run_literature_baseline.py','POST_REVIEW_MATLAB.log'),('check_literature_baseline.py','POST_REVIEW_INDEPENDENT.log')]:
        with (BASE/log).open('xb') as f:
            p=subprocess.run([str(ROOT/'.venv/Scripts/python.exe'),'-E','-X','utf8',str(ROOT/'scripts'/script)],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=1100)
        if p.returncode:raise RuntimeError('Fixed verification failed; retain logs and do not automatically retry')
    result=json.loads((BASE/'MATLAB_EXECUTION.json').read_text())
    independent=json.loads((BASE/'INDEPENDENT_CHECKS.json').read_text())
    result.update(independent_checks=len(independent['checks']),independent_passed=independent['all_passed'],
        label_correction='mass_balance_residual renamed volume_balance_residual; value has m3 units; governing equations unchanged')
    (BASE/'POST_REVIEW_MATH_RESULT.json').write_text(json.dumps(result,indent=2))
    marker.write_text(json.dumps({'state':'COMPLETED','result_file':'POST_REVIEW_MATH_RESULT.json'},indent=2))
    phone=ROOT/'deployment/phone_research/v20261108_01'
    PhoneLedger(phone/'private/phone.sqlite',json.loads((phone/'config.json').read_text())).enqueue(None,
        'corpus-post-math:'+result['case_id'],f'Post-review mathematical verification completed. MATLAB {result["tests_passed"]}tests; {result["independent_checks"]}independent checks. Case {result["case_id"]}. Geometry/supply code verification only; physical rupture, cure and fracture recovery remain unvalidated.')
    return result

if __name__=='__main__':finalize()
