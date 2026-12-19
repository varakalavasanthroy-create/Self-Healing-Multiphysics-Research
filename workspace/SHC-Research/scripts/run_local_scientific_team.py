"""Owner launcher; no cloud AI; safe defaults create proposals only."""
import argparse,json,os,sys,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
from workflows.local_scientific_team import local_scientific_team
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--run-id',default=None);parser.add_argument('--approved-fixed-benchmarks',action='store_true')
    args=parser.parse_args();ident=str(uuid.UUID(args.run_id)) if args.run_id else str(uuid.uuid4())
    print('Local team request:',ident,flush=True)
    result=local_scientific_team(ident,args.approved_fixed_benchmarks);print(json.dumps(result,indent=2))
