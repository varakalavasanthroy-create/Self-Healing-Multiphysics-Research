"""Fixed Prefect research verification. No autonomous physics or retry loop."""
import datetime, importlib.util, json, os, subprocess, sys, time
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[2]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback Prefect required')
from prefect import flow,task
from prefect.cache_policies import NO_CACHE
from prefect.context import get_run_context
from workflows.evidence_research import fixed_resource_slot,matlab_batch,q,verify_baseline,adapter
from audit import save,sha
from guards import energy
LEGACY=ROOT/'research/engineering/v20261106_01/ansys'
sys.path.insert(0,str(LEGACY))
import generate_cases_v2 as generator
EXE=Path('C:/Program Files/ANSYS Inc/v261/ansys/bin/winx64/ANSYS261.exe')
def check_source():
    d=json.loads((BASE/'BASELINE.json').read_text());bad=[p for p,h in d['files'].items() if sha(ROOT/p)!=h]
    if bad:raise RuntimeError('Preserved source changed '+str(bad))
    return verify_baseline()
@task(retries=0,cache_policy=NO_CACHE)
def matlab_stage(compare=False):
    out=BASE/('matlab_after' if compare else 'matlab_before');log=BASE/('logs/matlab_after' if compare else 'logs/matlab_before');log.mkdir(parents=True,exist_ok=False)
    with fixed_resource_slot('heavy-solver.lock'):
        adapter().resource_preflight()
        matlab_batch(f"addpath('{q(BASE)}');runAdvancedChecks('{q(ROOT)}','{q(BASE)}','{q(out)}',{'true' if compare else 'false'});",log)
    return json.loads((out/'checks.json').read_text())
@task(retries=0,cache_policy=NO_CACHE)
def crack_case(family,level):
    if family not in generator.FAMILIES or level not in (0,1,2):raise ValueError('Unapproved benchmark')
    folder=BASE/'mechanical'/f'crack_{family}_{level}';folder.mkdir(parents=True,exist_ok=False)
    c=json.loads((LEGACY/'verification_parameters.json').read_text());scale=level+1
    generator.crack_deck(c,folder,[x*c['KI_reference_Pa_sqrt_m'] for x in generator.FAMILIES[family]],8*scale,24*scale,4*scale,c['crack_radius_m'],2)
    m=json.loads((folder/'manifest.json').read_text());lines=['/POST1','SET,LAST','ALLSEL,ALL','RSYS,0','*CFOPEN,reactions,csv',"*VWRITE,'node,fx_N,fy_N,fz_N'",'%C']
    for n in m['boundary_nodes']:
        lines += [f'*GET,rx,NODE,{n},RF,FX',f'*GET,ry,NODE,{n},RF,FY',f'*GET,rz,NODE,{n},RF,FZ',f'*VWRITE,{n},rx,ry,rz',"(F10.0,3(',',E22.14))"]
    lines+=['*CFCLOS','FINISH','/EXIT,NOSAVE']
    with (folder/'crack.inp').open('a') as f:f.write('\n'.join(lines)+'\n')
    state={'kind':'crack','family':family,'mesh_level':level,'status':'PREPARED','started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'configuration':c,'input_sha256':sha(folder/'crack.inp'),'prefect_task_run_id':str(get_run_context().task_run.id),'physical_validation':'NOT_ESTABLISHED','model':'3D capsule-free fixed crack, exact leading-field boundary; not growth'}
    save(folder/'execution.json',state)
    try:
        with fixed_resource_slot('heavy-solver.lock'):
            adapter().resource_preflight();state['status']='RUNNING';save(folder/'execution.json',state)
            command=[str(EXE),'-b','-smp','-np','2','-m','1024','-j','bench','-i','crack.inp','-o','solver.out'];state['command']=command
            with (folder/'launcher.log').open('xb') as log:
                proc=subprocess.Popen(command,cwd=folder,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
                state['pid']=proc.pid;save(folder/'execution.json',state);start=time.monotonic()
                try:code=proc.wait(timeout=900)
                except subprocess.TimeoutExpired:
                    import psutil
                    parent=psutil.Process(proc.pid);children=parent.children(recursive=True)
                    for p in children:p.terminate()
                    parent.terminate();psutil.wait_procs(children+[parent],timeout=10)
                    raise RuntimeError('Owned solve deadline; unknown outcome, no automatic retry')
            text=(folder/'solver.out').read_text(errors='replace');state.update(exit_code=code,elapsed_seconds=time.monotonic()-start,solver_error_markers=text.count('*** ERROR ***'),solver_warning_markers=text.count('*** WARNING ***'))
            required=['fracture.csv','displacement.csv','stress.csv','reactions.csv','crack.rst']
            if code or state['solver_error_markers'] or not all((folder/p).is_file() and (folder/p).stat().st_size for p in required):raise RuntimeError('Native solve failed; preserve logs')
            state['status']='SOLVED_NOT_YET_NUMERICALLY_VERIFIED';state['output_checksums']={p:sha(folder/p) for p in required}
            save(folder/'execution.json',state)
        spec=importlib.util.spec_from_file_location('legacy_reduction',LEGACY.parent/'analyze_structural.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        comparison=module.crack(folder);independent_G=energy(m['K_Pa_sqrt_m'],m['E_Pa'],m['nu'])
        if abs(independent_G/comparison['J_reference_J_m2']-1)>1e-13:raise RuntimeError('Independent G mismatch')
        save(folder/'independent_comparison.json',comparison)
        if not comparison['metric_gate']:raise RuntimeError('Inherited numerical metric gate failed')
        return {'name':folder.name,'family':family,'level':level,'folder':str(folder),'comparison':comparison}
    except Exception as e:
        state.update(status='FAILED',error_type=type(e).__name__,reason=str(e));raise
    finally:
        state['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save(folder/'execution.json',state)
@task(retries=0,cache_policy=NO_CACHE)
def shell_case(level):
    with fixed_resource_slot('heavy-solver.lock'):return adapter().run_mesh(BASE/'mechanical'/f'shell_{level}',level)
@flow(name='shc-advanced-multiphysics-structural-verification-v1',retries=0,persist_result=True)
def run():
    with (BASE/'RUN_RESERVED.json').open('x') as f:json.dump({'prefect_flow_id':str(get_run_context().flow_run.id)},f)
    check_source();state={'execution_id':BASE.name,'prefect_flow_id':str(get_run_context().flow_run.id),'status':'RUNNING_ANALYTICAL','cases':[],'physical_validation':'NOT_ESTABLISHED'}
    def record():save(BASE/'STRUCTURAL_EXECUTION.json',state)
    record()
    try:
        matlab_stage(False)
        for family,level in [(m,l) for m in ['I','II','III'] for l in [0,1,2]]+[(m,1) for m in ['I_II','I_III','II_III','I_II_III']]:
            state['status']=f'RUNNING_{family}_{level}';record();state['cases'].append(crack_case(family,level));record()
            save(BASE/'structural_cases.json',[{k:r[k] for k in ['name','family','level','folder']} for r in state['cases']])
        for level in [0,1,2]:state['status']='RUNNING_INTACT_SHELL_'+str(level);record();shell_case(level)
        state['status']='RUNNING_MATLAB_COMPARISON';record();matlab_stage(True);check_source()
        state['status']='EXECUTED_AND_CROSS_CHECKED_CONDITIONAL_BENCHMARKS';record();return {'status':state['status'],'cases':len(state['cases'])}
    except Exception as e:
        state.update(status='FAILED',error_type=type(e).__name__,reason=str(e)[:1200]);record();raise
if __name__=='__main__':run()
