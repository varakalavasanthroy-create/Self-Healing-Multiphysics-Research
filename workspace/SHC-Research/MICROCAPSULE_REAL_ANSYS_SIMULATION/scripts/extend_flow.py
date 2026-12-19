"""Explicit bounded continuation, never replay a failed native operation."""
import json,os,subprocess,sys,re
from pathlib import Path
import psutil
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback only')
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import fixed_resource_slot,verify_baseline
from shc.core import resources
@flow(name='shc-real-capsule-saved-state-continuation',retries=0)
def run(parent,name,additional):
    if not all(re.fullmatch(r'CFD01_L[0-2]_A\d{2}',x) for x in [parent,name]) or parent==name or not 40<=additional<=1200:raise ValueError('Invalid continuation schema')
    verify_baseline();logdir=BASE/'17_execution_logs';meta={'prefect_flow_id':str(get_run_context().flow_run.id),'parent':parent,'execution_id':name,'additional_steps':additional,'scope':'Same physics and dt; actual completed checkpoint continuation, not rupture or model fitting'}
    with (logdir/f'{name}_dispatch.json').open('x') as f:json.dump(meta,f,indent=2)
    with fixed_resource_slot('heavy-solver.lock'):
        resources(ROOT)
        if any((p.info['name'] or '').lower() in {'ansys261.exe','fluent.exe','fl2610.exe','matlab.exe'} for p in psutil.process_iter(['name'])):raise RuntimeError('Existing engineering application active')
        with (logdir/f'{name}_native.log').open('xb') as log:
            p=subprocess.Popen([str(ROOT/'.venv/Scripts/python.exe'),'-E','-X','utf8',str(BASE/'scripts/extend_capsule_native.py'),parent,name,'--additional',str(additional)],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
            try:code=p.wait(timeout=7200)
            except subprocess.TimeoutExpired:
                own=psutil.Process(p.pid);children=own.children(recursive=True)
                for c in children:c.terminate()
                own.terminate();psutil.wait_procs(children+[own],timeout=10);raise RuntimeError('Owned continuation deadline; outcome unknown')
        if code:raise RuntimeError('Native continuation failed; preserve diagnostic')
    return json.loads((BASE/'08_fluent_cases'/name/'execution.json').read_text())
if __name__=='__main__':run(sys.argv[1],sys.argv[2],int(sys.argv[3]))
