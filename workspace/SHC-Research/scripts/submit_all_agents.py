"""Owner-operated submission of the fixed verification chain, no Codex needed."""
import argparse
import hashlib
import hmac
import json
from pathlib import Path
import sys
import uuid
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.architecture_state import BASE,sha,utc
from shc.desktop_health import api
from workflows.all_agents import execution_manifest,authorize

def main():
    parser=argparse.ArgumentParser(description='Local roles -> MATLAB -> structural meshes -> separate Fluent slit. Numerical verification only.')
    parser.add_argument('--request-id',default=None,help='Reuse the same UUID to reconcile/retry submission without another numerical execution')
    parser.add_argument('--approve-verification-only',action='store_true',required=True)
    args=parser.parse_args();ident=str(uuid.UUID(args.request_id)) if args.request_id else str(uuid.uuid4());inputs=execution_manifest(ident)
    folder=BASE/'private/batch-approvals';folder.mkdir(exist_ok=True);path=folder/(ident+'.json')
    if path.is_file():authorize(ident,inputs)
    else:
        sys.path.insert(0,str(ROOT/'deployment/ai_failover/v20261107_01/scripts'));from common import dpapi
        key=dpapi((BASE/'private/owner-review-key.dpapi').read_bytes());record={'request_id':ident,'input_sha256':sha(inputs),'scope':'VERIFICATION_ONLY','created_at':utc(),
            'reason':'Local owner explicitly requested this fixed numerical verification chain. No target law, rupture, cure or physical validation is approved.'}
        record['hmac_sha256']=hmac.new(key,json.dumps(record,sort_keys=True).encode(),hashlib.sha256).hexdigest()
        with path.open('x',encoding='utf-8') as f:json.dump(record,f,indent=2)
    d=next(d for d in api('/deployments/filter',{}) if d['name']=='all-agents-approved-verification')
    # Stable provider idempotency key, including on a network timeout. No blind retry loop.
    print('Request UUID:',ident,flush=True)
    result=api('/deployments/'+d['id']+'/create_flow_run',{'name':'owner-approved-all-agents-verification','parameters':{'request_id':ident},'idempotency_key':'user-approved-all-agents:'+ident},timeout=15)
    print(json.dumps({'request_id':ident,'prefect_job_id':result['id'],'state':result['state_type'],'no_cloud_ai_required':True,'note':'A queued ID is not evidence that a solver has started'},indent=2))

if __name__=='__main__':main()
