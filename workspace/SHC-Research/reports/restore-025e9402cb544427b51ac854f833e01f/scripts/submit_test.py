"""Submit only the checked-in synthetic case; Prefect stores pending execution."""
import os,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api')
from prefect.deployments import run_deployment
run=run_deployment('shc-elastic-verification/synthetic-verification',
    parameters={'parameters':json.loads((ROOT/'cases/elastic-test.json').read_text())},timeout=180)
result={'run_id':str(run.id),'state':run.state.type.value,'scope':'Queued synthetic verification deployment'}
(ROOT/'reports/prefect-deployment.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
