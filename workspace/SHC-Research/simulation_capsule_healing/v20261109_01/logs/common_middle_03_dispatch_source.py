"""Prefect is the only dispatcher. Fixed bounded child; no automatic replay."""
import os,sys,json,subprocess,argparse,time,datetime,shutil,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Approved loopback Prefect API required; cloud/remote dispatch forbidden')
from prefect import flow,task
from prefect.context import get_run_context
from prefect.cache_policies import NO_CACHE
from workflows.evidence_research import fixed_resource_slot,verify_baseline
from shc.healing_benchmark import reserve_run
import psutil
BASE=ROOT/'simulation_capsule_healing/v20261109_01'
@task(retries=0,cache_policy=NO_CACHE)
def execute(args,mode='capillary'):
    children={'capillary':'run_healing_native.py','finite':'run_finite_healing_native.py'}
    if mode not in children:raise ValueError('Unapproved solver adapter')
    # Resource admission is allowed to wait BEFORE any native operation starts.
    # It is not a replay of a partially executed simulation and never lowers 8GiB.
    observations=[];stable=0;deadline=time.monotonic()+300
    while time.monotonic()<deadline:
        ram=psutil.virtual_memory().available/1024**3;observations.append({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'available_ram_GiB':ram})
        stable=stable+1 if ram>=9 else 0
        if stable>=3:break
        time.sleep(3)
    with (BASE/'logs'/f'{args[0]}_resource_admission.json').open('x') as f:json.dump({'observations':observations,'admitted':stable>=3,'native_operation_started':False},f,indent=2)
    if stable<3:raise RuntimeError('Stable resource admission unavailable; no native solver started')
    with fixed_resource_slot('heavy-solver.lock'):
        if any((p.info['name'] or '').lower() in {'ansys261.exe','fluent.exe','fl2610.exe','matlab.exe'} for p in psutil.process_iter(['name'])):raise RuntimeError('Existing solver must finish first')
        (BASE/'logs'/f'{args[0]}_prelaunch.json').write_text(json.dumps({'date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'available_ram_GiB':psutil.virtual_memory().available/1024**3,'free_disk_GiB':shutil.disk_usage(ROOT).free/1024**3,'active_engineering_solver_count':0,'strict_prefect_heavy_slot_held':True,'processor_count':1,'license_status':'Native checkout will determine actual Fluent availability; no other entitlement assumed'},indent=2))
        env=os.environ.copy();env.pop('PYTHONHOME',None);env.pop('PYTHONPATH',None)
        with (BASE/'logs'/f'{args[0]}.log').open('xb') as log:
            p=subprocess.Popen([str(ROOT/'.venv/Scripts/python.exe'),'-E','-X','utf8',str(ROOT/'scripts'/children[mode]),*args],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
            try:code=p.wait(timeout=43200)
            except subprocess.TimeoutExpired:
                parent=psutil.Process(p.pid);owned=parent.children(recursive=True)
                for c in owned:c.terminate()
                parent.terminate();psutil.wait_procs(owned+[parent],timeout=10);raise RuntimeError('Owned solver deadline: outcome unknown, no retry')
        if code:raise RuntimeError('Native run failed; preserved log '+args[0])
        deadline=time.monotonic()+30
        while any((p.info['name'] or '').lower() in {'fluent.exe','fl2610.exe'} for p in psutil.process_iter(['name'])):
            if time.monotonic()>deadline:raise RuntimeError('Native solver has not exited; do not launch another')
            time.sleep(1)
    return json.loads((BASE/'fluent'/args[0]/'execution.json').read_text())
@flow(name='shc-capsule-healing-capillary',retries=0)
def run(args):
    count=verify_baseline()
    reserve_run(BASE,args,str(get_run_context().flow_run.id))
    name=args[0]
    with (BASE/'logs'/f'{name}_dispatch_source.py').open('xb') as f:f.write(Path(__file__).read_bytes())
    return execute(args)
if __name__=='__main__':run(sys.argv[1:])
