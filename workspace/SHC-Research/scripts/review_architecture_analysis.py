"""Owner-operated local approval of verification intent, never target laws."""
import argparse
import json
from pathlib import Path
import re
import sys
import urllib.request
from uuid import UUID
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.architecture_state import BASE

def main():
    p=argparse.ArgumentParser(description='Record a reviewed, hash-bound decision. Neither choice submits a solver.')
    p.add_argument('request_id',type=str);p.add_argument('--input-sha',required=True)
    p.add_argument('--decision',required=True,choices=['APPROVE_VERIFICATION_ONLY','REJECT']);p.add_argument('--reason',required=True)
    args=p.parse_args();UUID(args.request_id)
    if not re.fullmatch('[0-9a-f]{64}',args.input_sha) or not 5<=len(args.reason)<=800:p.error('Exact input SHA256 and reason5–800characters required')
    sys.path.insert(0,str(ROOT/'deployment/ai_failover/v20261107_01/scripts'))
    from common import dpapi
    key=dpapi((BASE/'private/owner-review-key.dpapi').read_bytes()).decode()
    payload={'request_id':args.request_id,'input_sha':args.input_sha,'decision':args.decision,'reason':args.reason}
    request=urllib.request.Request('http://127.0.0.1:20131/architecture/review',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=20) as response:result=json.load(response)
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
