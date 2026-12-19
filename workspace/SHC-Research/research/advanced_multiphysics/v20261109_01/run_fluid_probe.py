"""Prefect owns this single bounded diagnostic; no automated failed-job replay."""
from pathlib import Path
import os,sys,subprocess,json
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import fixed_resource_slot,verify_baseline,adapter
from audit import save
@flow(name='shc-advanced-capillary-checkpoint-diagnostic',retries=0)
def run():
    if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback only')
    with (BASE/'FLUID_RESERVED.json').open('x') as f:json.dump({'prefect_flow_id':str(get_run_context().flow_run.id)},f)
    verify_baseline()
    with fixed_resource_slot('heavy-solver.lock'):
        adapter().resource_preflight()
        with (BASE/'FLUID_NATIVE.log').open('xb') as log:
            p=subprocess.Popen([str(ROOT/'.venv/Scripts/python.exe'),'-E','-X','utf8',str(BASE/'fluent_restart_probe.py')],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
            try:code=p.wait(timeout=900)
            except subprocess.TimeoutExpired:
                import psutil
                own=psutil.Process(p.pid);children=own.children(recursive=True)
                for c in children:c.terminate()
                own.terminate();psutil.wait_procs(children+[own],timeout=10);raise RuntimeError('Diagnostic deadline; no replay')
        if code:raise RuntimeError('Fluent diagnostic failed; raw log retained')
    return json.loads((BASE/'fluent/restart_guard_01/execution.json').read_text())
if __name__=='__main__':run()
