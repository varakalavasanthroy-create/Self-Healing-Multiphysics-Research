"""Manually authorized, resource-guarded, zero-iteration Fluent discovery."""
import json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
from prefect import flow,task
from prefect.cache_policies import NO_CACHE
from workflows.evidence_research import fixed_resource_slot
import psutil
OUT=ROOT/'research/literature/v20261109_master_01'
@task(retries=0,cache_policy=NO_CACHE)
def native_capillary_capability():
    with fixed_resource_slot('heavy-solver.lock'):
        if any((p.info['name'] or '').lower() in {'ansys261.exe','fluent.exe','fl2610.exe'} for p in psutil.process_iter(['name'])):
            raise RuntimeError('An existing engineering solver must finish first')
        env=os.environ.copy();env.pop('PYTHONHOME',None);env.pop('PYTHONPATH',None)
        with (OUT/'CAPILLARY_IMAGES_V2_LAUNCH.log').open('xb') as log:
            p=subprocess.Popen([str(ROOT/'.venv/Scripts/python.exe'),'-E','-X','utf8',str(ROOT/'scripts/export_capillary_smoke_images_v2.py')],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
            try:code=p.wait(timeout=240)
            except subprocess.TimeoutExpired:
                parent=psutil.Process(p.pid);owned=parent.children(recursive=True)
                for child in owned:child.terminate()
                parent.terminate();psutil.wait_procs(owned+[parent],timeout=10);raise
        if code:raise RuntimeError('Native capability probe failed; inspect preserved launch log')
    return json.loads((OUT/'capillary/smoke_02/visuals_v2/execution.json').read_text())
@flow(name='shc-capillary-saved-result-image-export',retries=0)
def run():return native_capillary_capability()
if __name__=='__main__':run()












