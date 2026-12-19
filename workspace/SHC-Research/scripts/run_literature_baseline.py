"""Fixed additive MATLAB benchmark through the existing private Prefect server."""
import json
import os
from pathlib import Path
import sys
import zipfile
from uuid import uuid4
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api')
os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
from prefect import flow,task
from prefect.cache_policies import NO_CACHE
from prefect.context import get_run_context
from workflows.evidence_research import fixed_resource_slot,matlab_batch,q,verify_baseline
from shc.literature_inventory import file_hash
PACKAGE=ROOT/'research/literature/v20261108_corpus_01'

@task(retries=0,cache_policy=NO_CACHE)
def literature_matlab_baseline(case_id):
    folder=PACKAGE/'runs'/case_id;folder.mkdir(parents=True,exist_ok=False)
    sources={str(p.relative_to(ROOT)):file_hash(p) for p in (PACKAGE/'matlab').glob('*.m')}
    sources[str(Path(__file__).relative_to(ROOT))]=file_hash(Path(__file__))
    manifest={'case_id':case_id,'source_sha256':sources,'prefect_run_id':str(get_run_context().task_run.flow_run_id),
              'operation':'fixed_synthetic_geometry_supply_capillary_fixture','activation_cure_recovery_prediction':False}
    (folder/'input_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    with zipfile.ZipFile(folder/'EXECUTED_SOURCE.zip','x') as z:
        for name in sources:z.write(ROOT/name,name)
    verify_baseline()
    with fixed_resource_slot('analytical-import.lock'):
        matlab_batch(f"addpath('{q(PACKAGE/'matlab')}');runLiteratureSupplyBaseline('{q(folder/'results')}','{case_id}');",folder)
    report=json.loads((folder/'results/result.json').read_text(encoding='utf-8'))
    verify_baseline()
    assert all(file_hash(ROOT/p)==sha for p,sha in sources.items()),'Source changed during execution'
    if not report['passed']:raise RuntimeError('MATLAB test gate failed')
    return {'case_id':case_id,'prefect_run_id':manifest['prefect_run_id'],'result':str(folder/'results/result.json'),
            'tests_passed':report['tests_passed'],'classification':'VERIFIED_CODE_ONLY','physical_validation':'NOT_ESTABLISHED'}

@flow(name='shc-local-literature-matlab-baseline',retries=0,persist_result=True)
def run():
    if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Private persistent Prefect required')
    result=literature_matlab_baseline(str(uuid4()))
    (PACKAGE/'MATLAB_EXECUTION.json').write_text(json.dumps(result,indent=2),encoding='utf-8');return result

if __name__=='__main__':run()
