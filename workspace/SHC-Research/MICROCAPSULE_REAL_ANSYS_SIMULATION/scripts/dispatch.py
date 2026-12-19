"""Single authoritative Prefect job, fixed adapter and bounded case selection."""
import argparse,json,os,subprocess,sys,datetime,re
from pathlib import Path
import psutil
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback Prefect required')
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import fixed_resource_slot,verify_baseline
from shc.core import resources

@flow(name='shc-real-capsule-prescribed-opening-vof',retries=0,persist_result=True)
def run(case,attempt,level,steps,dt,cadence,processors=1):
    if case not in ['CFD01','CFD02','CFD03','CFD04','CFD05']:raise ValueError('Unapproved case')
    if not re.fullmatch(r'A\d{2}',attempt) or level not in (0,1,2) or not 1<=steps<=5000 or not 1e-9<=dt<=5e-8 or not 1<=cadence<=100 or processors not in (1,2):raise ValueError('Unreviewed execution parameters')
    if case!='CFD01':
        proof=json.loads((BASE/'14_numerical_verification/CFD01_release_acceptance.json').read_text())
        if proof['release_animation_acceptance']!='PASSED':raise RuntimeError('CFD01 actual release/conservation must pass first')
    verify_baseline();name=f'{case}_L{level}_{attempt}'
    logdir=BASE/'17_execution_logs';logdir.mkdir(parents=True,exist_ok=True)
    record={'prefect_flow_id':str(get_run_context().flow_run.id),'case':case,'attempt':attempt,'level':level,'steps':steps,'dt_s':dt,'cadence':cadence,'approval_basis':'User explicitly requests an actual finite-capsule transient and permits a separately labelled prescribed rupture with parameterized data. This independent demonstration does not pass or override the failed slit verification.','rupture_computed':False,'physical_validation':'NOT_ESTABLISHED'}
    with (logdir/f'{name}_dispatch.json').open('x') as f:json.dump(record,f,indent=2)
    with fixed_resource_slot('heavy-solver.lock'):
        resources(ROOT)
        active=[p.info for p in psutil.process_iter(['pid','name']) if (p.info['name'] or '').lower() in {'ansys261.exe','fluent.exe','fl2610.exe','matlab.exe'}]
        if active:raise RuntimeError('Another engineering application is active')
        args=[str(ROOT/'.venv/Scripts/python.exe'),'-E','-X','utf8',str(BASE/'scripts/run_capsule_native.py'),case,'--attempt',attempt,'--level',str(level),'--steps',str(steps),'--dt',str(dt),'--cadence',str(cadence),'--processors',str(processors)]
        record.update(command=args,available_ram_GiB=psutil.virtual_memory().available/2**30)
        (logdir/f'{name}_prelaunch.json').write_text(json.dumps(record,indent=2))
        with (logdir/f'{name}_native.log').open('xb') as log:
            proc=subprocess.Popen(args,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
            try:code=proc.wait(timeout=7200)
            except subprocess.TimeoutExpired:
                parent=psutil.Process(proc.pid);children=parent.children(recursive=True)
                for p in children:p.terminate()
                parent.terminate();psutil.wait_procs(children+[parent],timeout=10)
                raise RuntimeError('Owned solver deadline; outcome unknown; no automatic retry')
        if code:raise RuntimeError('Native adapter failed; preserved diagnostic '+name)
    return json.loads((BASE/'08_fluent_cases'/name/'execution.json').read_text())
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('case');p.add_argument('--attempt',default='A01');p.add_argument('--level',type=int,default=0);p.add_argument('--steps',type=int,default=600);p.add_argument('--dt',type=float,default=5e-8);p.add_argument('--cadence',type=int,default=20);p.add_argument('--processors',type=int,choices=[1,2],default=1);a=p.parse_args();run(a.case,a.attempt,a.level,a.steps,a.dt,a.cadence,a.processors)
