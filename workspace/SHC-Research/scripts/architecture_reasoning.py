"""Isolated, bounded LangGraph entry point. No scheduler or solver imports."""
import argparse
import json
import os
from pathlib import Path
import sys
import msvcrt
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ['LANGSMITH_TRACING']='false';os.environ['LANGCHAIN_TRACING_V2']='false'
from shc.architecture_state import BASE
from shc.reasoning_graph import ReasoningRequest,run

def main():
    parser=argparse.ArgumentParser();parser.add_argument('request_id');parser.add_argument('--decision-id');args=parser.parse_args()
    from uuid import UUID
    UUID(args.request_id)
    folder=BASE/'reasoning'/args.request_id
    request=ReasoningRequest.model_validate_json((folder/'request.json').read_text(encoding='utf-8'))
    lock=(BASE/'private/reasoning.lock').open('a+b');lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0)
    try:
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        result=run(request.model_dump(),args.decision_id)
        from uuid import uuid4
        path=folder/('result-'+str(uuid4())+'.json');path.write_text(json.dumps(result,indent=2,allow_nan=False),encoding='utf-8')
        tmp=folder/'latest.tmp';tmp.write_text(json.dumps({'result_file':path.name,'status':result['status'],'observed_at':result['observed_at']}),encoding='utf-8');tmp.replace(folder/'latest.json')
        print(json.dumps({'result_file':str(path),'status':result['status'],'proposal_count':len(result.get('proposals',[]))}))
    finally:lock.close()

if __name__=='__main__':main()
