"""Owner-only repair for the exact pre-inference excerpt-contract failure.

No generic failed-job replay. Existing result and job remain preserved. The
existing monitor submits one new, idempotent Prefect review receipt.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import uuid
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.desktop_health import BASE,api,job,utc
from shc.reference_ingest import ReferenceStore


def main():
    p=argparse.ArgumentParser();p.add_argument('reference_id');a=p.parse_args();uuid.UUID(a.reference_id)
    active=api('/flow_runs/filter',{'flow_runs':{'state':{'type':{'any_':['RUNNING','PENDING','CANCELLING']}}}})
    if active:raise RuntimeError('Wait for all active jobs before reconciliation')
    store=ReferenceStore(BASE/'private/phone.sqlite',BASE/'private/references')
    from shc.phone_jobs import PhoneLedger
    ledger=PhoneLedger(store.database,json.loads((BASE/'config.json').read_text()))
    with store.db() as d:
        d.execute('BEGIN IMMEDIATE')
        old=d.execute('SELECT result FROM reference_proposals WHERE reference_id=?',(a.reference_id,)).fetchone()
        value=json.loads(old[0]) if old else {}
        if value.get('status')!='FAILED_REQUIRES_RECONCILIATION' or value.get('error_category')!='ValueError' or value.get('error')!='Evidence fields must be bounded nonempty strings':
            raise RuntimeError('Only the exact demonstrated pre-inference contract failure can be reconciled here')
        prior=d.execute('SELECT job_id FROM receipts WHERE reference_id=? AND job_id IS NOT NULL ORDER BY created DESC LIMIT 1',(a.reference_id,)).fetchone()
        if not prior or job(prior[0])['state']!='FAILED':raise RuntimeError('Actual previous Prefect failure required')
        record={'reference_id':a.reference_id,'status':'RETRY_AUTHORIZED_AFTER_INPUT_CONTRACT_FIX','observed_at':utc(),
            'previous_job_id':prior[0],'reason':'Excerpt contract rejected before Hermes subprocess creation; adapter now uses1200characters/page.',
            'source_sha256':hashlib.sha256((ROOT/'workflows/reference_review.py').read_bytes()).hexdigest()}
        d.execute('UPDATE reference_proposals SET result=?,created=? WHERE reference_id=?',(json.dumps(record),utc(),a.reference_id))
        receipt=str(uuid.uuid4());key='owner-reconciled-input-contract:'+a.reference_id
        d.execute('INSERT INTO receipts VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(receipt,key,'LOCAL_OWNER','LOCAL_OWNER','0',
            'One reconciled bounded review after pre-inference input fix','RECEIVED','reference_review',None,None,utc(),a.reference_id))
        d.execute('INSERT INTO reference_events(reference_id,state,created) VALUES(?,?,?)',(a.reference_id,'OWNER_RECONCILED_PRE_INFERENCE_CONTRACT_FAILURE',utc()))
    record['new_receipt_id']=receipt
    (BASE/('REFERENCE_RECONCILIATION_'+a.reference_id+'.json')).write_text(json.dumps(record,indent=2))
    print(json.dumps(record,indent=2))


if __name__=='__main__':main()
