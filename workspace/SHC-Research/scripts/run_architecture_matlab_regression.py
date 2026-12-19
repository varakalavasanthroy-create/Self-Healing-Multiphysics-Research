"""Actual existing MATLAB suites dispatched and recorded through Prefect."""
import json
import os
from pathlib import Path
import sys
import uuid
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
from prefect import flow,task
from prefect.cache_policies import NO_CACHE
from workflows.evidence_research import fixed_resource_slot,matlab_batch,q
from shc.architecture_state import BASE,utc

@task(retries=0,cache_policy=NO_CACHE)
def architecture_matlab_regressions():
    folder=BASE/'regressions'/str(uuid.uuid4());folder.mkdir(parents=True,exist_ok=False)
    try:
        with fixed_resource_slot('analytical-import.lock'):
            matlab_batch(f"addpath('{q(BASE/'adapters')}');runArchitectureFRegressions('{q(ROOT)}','{q(folder/'results')}');",folder)
    finally:
        if (folder/'results/report.json').is_file():
            report=json.loads((folder/'results/report.json').read_text(encoding='utf-8'));report['raw_folder']=str(folder)
            (BASE/'MATLAB_REGRESSION_REPORT.json').write_text(json.dumps(report,indent=2))
    report=json.loads((folder/'results/report.json').read_text(encoding='utf-8'));report['raw_folder']=str(folder);(BASE/'MATLAB_REGRESSION_REPORT.json').write_text(json.dumps(report,indent=2));return report

@flow(name='shc-architecture-f-existing-matlab-regression',retries=0)
def regression():return architecture_matlab_regressions()

if __name__=='__main__':regression()
