"""Explicitly approved repeat of fixed benchmarks; independent of Codex."""
import hashlib
import hmac
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid
import zipfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from prefect import flow,task
from prefect.cache_policies import NO_CACHE
from prefect.context import get_run_context
from shc.architecture_state import BASE,Registry,sha,file_sha,utc
from workflows.cubic_proof import adapter,manifest,architecture_verify_evidence,architecture_compare
from workflows.architecture_analysis import architecture_local_roles
from workflows.evidence_research import fixed_resource_slot,matlab_batch,q
PACKAGE=ROOT/'research/agent_execution/v20261108_01'

def execution_manifest(request_id):
    uuid.UUID(request_id)
    paths=[Path(__file__),ROOT/'shc/agent_slit.py',ROOT/'scripts/agent_fluent_solver.py',PACKAGE/'SCOPE.md',PACKAGE/'SCOPE_V2.md',PACKAGE/'runAgentTransportReference.m']
    return {'operation':'user_requested_all_agents_verification_v1','explicit_replication_request':request_id,'numerical':manifest(),
        'source_sha256':{p.relative_to(ROOT).as_posix():file_sha(p) for p in paths},'fluent_levels':[8,16,32],'cloud_requests':False,'scope':'Frozen synthetic elastic patch + separate synthetic steady slit; no target material-law approval'}

def authorize(request_id,inputs):
    path=BASE/'private/batch-approvals'/(request_id+'.json');record=json.loads(path.read_text(encoding='utf-8'));sig=record.pop('hmac_sha256')
    sys.path.insert(0,str(ROOT/'deployment/ai_failover/v20261107_01/scripts'));from common import dpapi
    key=dpapi((BASE/'private/owner-review-key.dpapi').read_bytes())
    if not hmac.compare_digest(sig,hmac.new(key,json.dumps(record,sort_keys=True).encode(),hashlib.sha256).hexdigest()):raise PermissionError('Owner batch approval signature invalid')
    if record['request_id']!=request_id or record['input_sha256']!=sha(inputs) or record['scope']!='VERIFICATION_ONLY':raise PermissionError('Batch approval identity/scope changed')
    return record

def notify(request_id,key,text):
    from shc.phone_jobs import PhoneLedger
    phone=ROOT/'deployment/phone_research/v20261108_01';cfg=json.loads((phone/'config.json').read_text())
    PhoneLedger(phone/'private/phone.sqlite',cfg).enqueue(None,'all-agents:'+request_id+':'+key,text)

@task(retries=0,cache_policy=NO_CACHE)
def architecture_matlab_agent(request_id):
    parent=BASE/'runs'/request_id;cfg=adapter().fixture();cfg['case_id']=request_id;(parent/'input.json').write_text(json.dumps(cfg,indent=2))
    with fixed_resource_slot('analytical-import.lock'):
        expression=f"addpath('{q(BASE/'adapters')}');addpath('{q(PACKAGE)}');runArchitectureFBaseline('{q(parent/'input.json')}','{q(parent/'matlab')}');runAgentTransportReference('{q(parent/'transport_matlab')}');"
        matlab_batch(expression,parent)
    a=json.loads((parent/'matlab/matlab_baseline.json').read_text());b=json.loads((parent/'transport_matlab/reference.json').read_text())
    if a['tests_passed']!=6 or not b['checks_passed']:raise RuntimeError('MATLAB verification failed')
    Registry().event(request_id,'MATLAB.agent','WORKING',{'activity':'COMPLETED','geometry_tests':6,'transport_reference':True,'matlab_version':a['matlab_version']});return {'geometry_tests_passed':6,'transport_reference':b}

@task(retries=0,cache_policy=NO_CACHE)
def structural_mesh_agent(request_id,level):
    Registry().event(request_id,'ANSYS.structural.'+str(level),'WORKING',{'activity':'STARTED'})
    with fixed_resource_slot('heavy-solver.lock'):result=adapter().solve(BASE/'runs'/request_id/('mesh_'+str(level)),level)
    Registry().event(request_id,'ANSYS.structural.'+str(level),'WORKING',{'activity':'COMPLETED','source':'Actual native RST and DPF'});return result

@task(retries=0,cache_policy=NO_CACHE)
def structural_mesh_fluent_agent(request_id,ny):
    import psutil
    Registry().event(request_id,'ANSYS.Fluent.'+str(ny),'WORKING',{'activity':'STARTED'})
    parent=BASE/'runs'/request_id
    with fixed_resource_slot('heavy-solver.lock'):
        active=[p.info['name'] for p in psutil.process_iter(['name']) if (p.info['name'] or '').lower() in ['ansys261.exe','fl2610.exe','fluent.exe']]
        if active:raise RuntimeError('Existing engineering solver must finish before Fluent')
        with (parent/('fluent-launch-'+str(ny)+'-'+str(uuid.uuid4())+'.log')).open('xb') as log:
            env=os.environ.copy()
            for key in ['PYTHONHOME','PYTHONPATH']:env.pop(key,None)
            child=subprocess.Popen([str(ROOT/'.venv/Scripts/python.exe'),'-E','-X','utf8',str(ROOT/'scripts/agent_fluent_solver.py'),request_id,str(ny)],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
            try:code=child.wait(timeout=600)
            except subprocess.TimeoutExpired:
                p=psutil.Process(child.pid);owned=p.children(recursive=True)
                for c in owned:c.terminate()
                p.terminate();psutil.wait_procs(owned+[p],timeout=10);raise TimeoutError('Owned Fluent deadline; no automatic replay')
        if code:raise RuntimeError('Fluent task failed; preserved output requires review')
        # Ensure the owned native launcher has finished before admitting the next mesh.
        remaining=[p for p in psutil.process_iter(['name']) if (p.info['name'] or '').lower() in ['fl2610.exe','fluent.exe']]
        _,alive=psutil.wait_procs(remaining,timeout=20)
        if alive:raise RuntimeError('Fluent exit is not yet confirmed; no next solver launched')
    from shc.agent_slit import compare
    report=compare(parent/('fluent_v2_'+str(ny)),json.loads((parent/'transport_matlab/reference.json').read_text()))
    Registry().event(request_id,'ANSYS.Fluent.'+str(ny),'WORKING' if report['passed'] else 'FAILED',{'activity':'COMPLETED','comparison':report})
    if not report['passed']:raise RuntimeError('Fluent numerical acceptance failed; no automatic model changes')
    return report

@flow(name='shc-all-agents-local-verification',retries=0,persist_result=True)
def all_agents(request_id:str):
    uuid.UUID(request_id)
    if os.environ.get('PREFECT_API_URL')!='http://127.0.0.1:4200/api':raise RuntimeError('Private Prefect required')
    inputs=execution_manifest(request_id);approval=authorize(request_id,inputs);reg=Registry();old=reg.reserve(request_id,inputs,str(get_run_context().flow_run.id))
    if old:return {'no_duplicate_execution':True,'case_id':request_id,'previous_state':old['state']}
    parent=BASE/'runs'/request_id;parent.mkdir(exist_ok=False);(parent/'all_agents_input_manifest.json').write_text(json.dumps(inputs,indent=2));(parent/'approval.json').write_text(json.dumps(approval,indent=2))
    with zipfile.ZipFile(parent/'EXECUTED_WORKFLOW_SOURCE.zip','x',compression=zipfile.ZIP_DEFLATED) as z:
        for name in {**inputs['source_sha256'],**inputs['numerical']['source_sha256']}:z.write(ROOT/name,name)
    results={'case_id':request_id,'prefect_run_id':str(get_run_context().flow_run.id),'execution_id':'agent_execution_20261108_01','started_at':utc(),'physical_validation':'UNVERIFIED','status':'RUNNING','scope':inputs['scope']}
    def save():(parent/'all_agents_result.json').write_text(json.dumps(results,indent=2))
    save();notify(request_id,'started',f'Approved verification batch {request_id} actually started in Prefect. Local analysis, MATLAB, structural and separate Fluent benchmarks; no calibrated healing claim.')
    try:
        local=architecture_local_roles(request_id);results['local_analysis']=local;save()
        if local['proposal_count']!=7:raise RuntimeError('Local roles failed their bounded contracts')
        request=json.loads((BASE/'reasoning'/request_id/'request.json').read_text());decision=reg.decision(request_id,request['input_sha'],'APPROVE_VERIFICATION_ONLY','AUTHORIZED_TASK_OPERATOR',approval['reason'])
        resumed=architecture_local_roles(request_id,decision);results['local_review_resume']=resumed
        architecture_verify_evidence(request_id);results['MATLAB']=architecture_matlab_agent(request_id);save()
        for level in [0,1,2]:structural_mesh_agent(request_id,level)
        structural=architecture_compare(request_id);structural.update(prefect_run_id=results['prefect_run_id']);(parent/'verification.json').write_text(json.dumps(structural,indent=2));results['structural']=structural;save()
        notify(request_id,'structural',f'Batch {request_id}: actual MATLAB geometry/slit references and3native structural meshes passed. Starting separate Fluent steady-slit verification; physical rupture and curing remain unvalidated.')
        fluid=[]
        for ny in [8,16,32]:fluid.append(structural_mesh_fluent_agent(request_id,ny));results['Fluent']=fluid;save()
        fine=fluid[-1];change=abs(fine['mean_mass_flow_kg_s_per_m']/fluid[-2]['mean_mass_flow_kg_s_per_m']-1)
        gates=all(r['passed'] for r in fluid) and fine['profile_L2_relative_error']<=.01 and fine['flow_relative_error']<=.01 and change<=.02
        results['fluent_final_gates']={'passed':gates,'fine_middle_flow_change':change,'transient_time_convergence':'NOT_APPLICABLE_STEADY_BENCHMARK','target_structural_fluid_handoff':'BLOCKED'}
        if not gates:raise RuntimeError('Declared final Fluent refinement gates failed')
        for name,h in {**inputs['source_sha256'],**inputs['numerical']['source_sha256']}.items():
            if file_sha(ROOT/name)!=h:raise RuntimeError('Executed source changed during batch')
        results.update(status='COMPLETED_NUMERICAL_VERIFICATION',finished_at=utc());save();reg.finish(request_id,'COMPLETED',results)
        notify(request_id,'completed',f'Batch {request_id} completed:7local roles, MATLAB references,3structural meshes and3Fluent steady-slit meshes passed numerical checks. This is NOT target rupture, ROMP or fracture-recovery validation.');return results
    except Exception as e:
        results.update(status='OUTCOME_UNKNOWN' if isinstance(e,TimeoutError) else 'FAILED',error_category=type(e).__name__,error=str(e)[:1000],finished_at=utc());save();reg.finish(request_id,results['status'],results)
        notify(request_id,'failed',f'Batch {request_id}: {results["status"]} at a verification gate ({type(e).__name__}). Completed stages retained; no automatic solver retry. See dashboard and all_agents_result.json.');raise
