"""Manually approved pre-ruptured fixture, gated by actual capillary Prefect proof."""
import os,sys,json,urllib.request,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'scripts'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Approved loopback Prefect API required; cloud/remote dispatch forbidden')
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import verify_baseline
from run_healing_flow import execute
from shc.healing_benchmark import reserve_run
from shc.healing_gates import finite_fixture_admission
BASE=ROOT/'simulation_capsule_healing/v20261109_01'
@flow(name='shc-finite-pre-ruptured-capsule-demonstration',retries=0,persist_result=True)
def run(case_id):
    identifier=uuid.UUID(case_id);verify_baseline()
    proof=json.loads((BASE/'logs/refinement_campaign_03_prefect.json').read_text());report=json.loads((BASE/'validation/refinement_campaign_03.json').read_text())
    with urllib.request.urlopen('http://127.0.0.1:4200/api/flow_runs/'+str(uuid.UUID(proof['flow_run_id'])),timeout=10) as r:status=json.load(r)['state']['type']
    scope=finite_fixture_admission(report,status)
    name='finite_'+identifier.hex;args=[name,'--spacing','1e-6','--dt','1e-8','--steps','5000','--frames','50']
    reserve_run(BASE,args,str(get_run_context().flow_run.id))
    with (BASE/'logs'/f'{name}_scientific_scope.json').open('x') as f:json.dump({'case_id':str(identifier),'gate':scope,'approval_basis':'User explicitly permits a documented pre-ruptured demonstration when calibrated fracture cannot be constructed. These are synthetic benchmark inputs, not target formulation approval.','initial_geometry':'Pre-opened neck and separate gas vent; no computed rupture event','input_configuration':'simulation_capsule_healing/v20261109_01/input_manifest.json','upstream_prefect_id':proof['flow_run_id']},f,indent=2)
    with (BASE/'logs'/f'{name}_dispatch_source.py').open('xb') as f:f.write(Path(__file__).read_bytes())
    return execute(args,mode='finite')
if __name__=='__main__':run(sys.argv[1])
