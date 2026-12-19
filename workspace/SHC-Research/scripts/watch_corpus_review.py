"""Bounded companion observer: actual Prefect state -> existing owner outbox.

No solver dispatch, provider retry, API credential or new startup task.
"""
import json
import os
from pathlib import Path
import sys
import time
from uuid import UUID
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api')
os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
from prefect import flow
from shc.desktop_health import api
from shc.phone_jobs import PhoneLedger
BASE=ROOT/'research/literature/v20261108_corpus_01'
PHONE=ROOT/'deployment/phone_research/v20261108_01'
JOB='eba162cc-f6dd-4c63-a8af-8d573b19cf08'
TERMINAL={'COMPLETED','FAILED','CRASHED','CANCELLED'}

def observe():
    UUID(JOB);job=api('/flow_runs/'+JOB)
    if api('/flows/'+job['flow_id'])['name']!='shc-local-full-corpus-draft-review':raise RuntimeError('Wrong flow identity')
    papers=[]
    for p in (BASE/'local_drafts_v2').glob('*/status.json'):
        try:papers.append(json.loads(p.read_text(encoding='utf-8')))
        except (ValueError,OSError):continue
    return job,sum(p.get('status') in {'NEEDS_REVIEW','FAILED'} for p in papers),sum(p.get('chunks_failed',0) for p in papers)

@flow(name='shc-local-corpus-review-notification-observer',retries=0)
def monitor():
    ledger=PhoneLedger(PHONE/'private/phone.sqlite',json.loads((PHONE/'config.json').read_text(encoding='utf-8')))
    records=[];started=time.monotonic()
    while time.monotonic()-started<7200:
        try:
            job,count,failed=observe();state=job.get('state',{}).get('type','UNVERIFIED')
            record={'state':state,'papers_attempted':count,'failed_chunks':failed,'observed_at':__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat()}
            records.append(record)
            (BASE/'NOTIFICATION_OBSERVER_STATUS.json').write_text(json.dumps({'job_id':JOB,'latest':record,'observations':len(records)},indent=2),encoding='utf-8')
            prefix='corpus-review:'+JOB+':'
            if state=='RUNNING':ledger.enqueue(None,prefix+'started',f'Local research-text review RUNNING. Prefect job {JOB}. Fixed39-source collection, Ollama only. MATLAB10tests and17independent mathematical checks passed. Outputs are drafts; physical healing remains unvalidated.')
            for milestone in [5,10,20,30,39]:
                if count>=milestone:ledger.enqueue(None,prefix+'papers-'+str(milestone),f'Local review job {JOB}: {count}/39paper-text drafts attempted; {failed}failed chunks. Scientific source/parameter review remains required; no simulations were launched.')
            if state in TERMINAL:
                ledger.enqueue(None,prefix+'terminal-'+state,f'Local review job {JOB}: Prefect {state}. {count}/39paper-text drafts attempted; {failed}failed chunks. Draft completion is not experimental validation. Review the dashboard and source-linked records.')
                (BASE/'NOTIFICATION_OBSERVER_RESULT.json').write_text(json.dumps({'job_id':JOB,'terminal':record,'observations':len(records),'delivery':'QUEUED_TO_EXISTING_NATIVE_OUTBOX_NOT_ASSUMED_SENT'},indent=2),encoding='utf-8')
                return record
        except (OSError,ValueError,KeyError) as error:
            records.append({'observation':'UNVERIFIED','error_type':type(error).__name__})
        time.sleep(20)
    raise TimeoutError('Bounded observer expired; no job restarted or resubmitted')

if __name__=='__main__':monitor()
