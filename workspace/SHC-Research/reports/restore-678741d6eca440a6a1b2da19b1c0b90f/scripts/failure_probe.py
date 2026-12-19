"""Submit an invalid synthetic parameter; require failure before solver launch."""
import os,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api')
from prefect.deployments import run_deployment
before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'results').rglob('validated.json')}
params=json.loads((ROOT/'cases/elastic-test.json').read_text());params['length_mm']=-1
run=run_deployment('shc-elastic-verification/synthetic-verification',parameters={'parameters':params},timeout=120)
preserved=all(Path(p).exists() and hashlib.sha256(Path(p).read_bytes()).hexdigest()==digest for p,digest in before.items())
result={'run_id':str(run.id),'state':run.state.type.value,'prior_validated_results_unchanged':preserved,'prior_validated_count':len(before)}
(ROOT/'reports/failure-probe.json').write_text(json.dumps(result,indent=2))
assert result['state']=='FAILED' and preserved,result
print(json.dumps(result))
