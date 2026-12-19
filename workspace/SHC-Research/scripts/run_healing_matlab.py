"""Fixed MATLAB benchmark under existing Prefect resource guard."""
import sys,os,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Approved loopback Prefect API required; cloud/remote dispatch forbidden')
from prefect import flow
from workflows.evidence_research import fixed_resource_slot,matlab_batch,q,verify_baseline
BASE=ROOT/'simulation_capsule_healing/v20261109_01'
@flow(name='shc-healing-matlab-analytical',retries=0)
def run():
 verify_baseline();folder=BASE/'matlab_analytical';launch=BASE/'logs/matlab_02';launch.mkdir(exist_ok=False)
 with fixed_resource_slot('heavy-solver.lock'):
  matlab_batch(f"cd('{q(folder)}');runCapillaryHealing('{q(folder/'executed_02')}');",launch)
 return json.loads((folder/'executed_02/tests.json').read_text())
if __name__=='__main__':run()
