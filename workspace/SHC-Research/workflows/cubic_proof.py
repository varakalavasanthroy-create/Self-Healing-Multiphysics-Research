"""Fixed Architecture F proof; only Prefect dispatches MATLAB/Mechanical APDL."""
import importlib.util
import json
import os
import shutil
from pathlib import Path
import sys
from uuid import UUID
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from prefect import flow,task
from prefect.cache_policies import NO_CACHE
from prefect.context import get_run_context
from shc.architecture_state import BASE,Registry,file_sha,utc
from shc.evidence import PACKAGE,EvidenceBundle,EvidenceStore
from workflows.evidence_research import fixed_resource_slot,matlab_batch,q


def adapter():
    spec=importlib.util.spec_from_file_location('architecture_f_fixed_cube',BASE/'adapters/cube_solver.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module


def manifest():
    paths=[Path(__file__),ROOT/'shc/rve_geometry.py',ROOT/'shc/cube_mesh.py',ROOT/'shc/architecture_state.py',
        BASE/'ELASTIC_PROOF_SPECIFICATION.md',PACKAGE/'sources/accepted_evidence.json',
        BASE/'adapters/cube_solver.py',BASE/'adapters/architectureFGeometry.m',BASE/'adapters/testArchitectureFGeometry.m',BASE/'adapters/runArchitectureFBaseline.m']
    return {'operation':'architecture_f_cubic_homogeneous_patch_v1','fixture':adapter().fixture(),
        'source_sha256':{p.relative_to(ROOT).as_posix():file_sha(p) for p in paths},'mesh_levels':[0,1,2]}


@task(retries=0,cache_policy=NO_CACHE)
def architecture_verify_evidence(case_id):
    bundle=EvidenceBundle.model_validate_json((PACKAGE/'sources/accepted_evidence.json').read_text(encoding='utf-8'))
    db=EvidenceStore(PACKAGE/'research.sqlite')
    for paper in bundle.papers:db.add_paper(paper)
    for fact in bundle.facts:db.add_fact(fact)
    if len(bundle.papers)<3 or len(bundle.facts)<3:raise ValueError('Existing three verified full-text sources required')
    reg=Registry()
    for p in bundle.papers:reg.evidence({'reference_id':'SOURCE:'+p.paper_id,'source_path':p.full_text_path,'source_sha256':p.sha256,
        'location':'DOI '+p.doi+'; exact quotations in existing accepted evidence bundle','unit':'1','provenance':'PUBLISHED','validation':'UNVERIFIED'})
    reg.event(case_id,'paper_evidence','WORKING',{'activity':'COMPLETED','papers':len(bundle.papers),'facts':len(bundle.facts),'target_transfer':'NOT_APPROVED'})
    return {'papers':len(bundle.papers),'facts':len(bundle.facts),'fact_ids':[f.fact_id for f in bundle.facts]}


@task(retries=0,cache_policy=NO_CACHE)
def architecture_matlab(case_id,recover_case_id=None):
    parent=BASE/'runs'/case_id;reg=Registry();reg.event(case_id,'MATLAB','WORKING',{'activity':'STARTED'})
    if recover_case_id:
        UUID(recover_case_id);old=BASE/'runs'/recover_case_id
        if not (old/'OWNED_EXPORT_ABORT.json').is_file():raise ValueError('Only the documented exporter failure is recoverable')
        previous=json.loads((old/'input_manifest.json').read_text(encoding='utf-8'))
        for name,h in previous['source_sha256'].items():
            if name.endswith('.m') or name.endswith('ELASTIC_PROOF_SPECIFICATION.md'):
                if file_sha(ROOT/name)!=h:raise ValueError('Completed MATLAB calculation source changed')
        a=json.loads((old/'input.json').read_text(encoding='utf-8'));b=json.loads((parent/'input.json').read_text(encoding='utf-8'))
        a.pop('case_id');b.pop('case_id')
        if a!=b:raise ValueError('Completed MATLAB fixture changed')
        shutil.copytree(old/'matlab',parent/'matlab')
        (parent/'MATLAB_REUSE.json').write_text(json.dumps({'original_execution_id':recover_case_id,'new_matlab_launched':False,'source_report_sha256':file_sha(old/'matlab/matlab_baseline.json')},indent=2),encoding='utf-8')
    else:
        with fixed_resource_slot('analytical-import.lock'):
            expression=f"addpath('{q(BASE/'adapters')}');runArchitectureFBaseline('{q(parent/'input.json')}','{q(parent/'matlab')}');"
            matlab_batch(expression,parent)
    report=json.loads((parent/'matlab/matlab_baseline.json').read_text(encoding='utf-8'))
    if report['tests_passed']!=report['tests_total']:raise RuntimeError('Actual MATLAB tests failed')
    reg.event(case_id,'MATLAB','WORKING',{'activity':'COMPLETED','actual_version':report['matlab_version'],'tests':report['tests_passed']})
    return report


@task(retries=0,cache_policy=NO_CACHE)
def architecture_cube_mesh(case_id,level,recover_case_id=None):
    reg=Registry();reg.event(case_id,'Mechanical_APDL.mesh_'+str(level),'WORKING',{'activity':'STARTED','mesh_level':level})
    with fixed_resource_slot('heavy-solver.lock'):
        if recover_case_id and level==0:
            UUID(recover_case_id)
            result=adapter().recover_mesh(BASE/'runs'/case_id/'mesh_0',BASE/'runs'/recover_case_id/'mesh_0',level)
        else:result=adapter().solve(BASE/'runs'/case_id/('mesh_'+str(level)),level)
    reg.event(case_id,'Mechanical_APDL.mesh_'+str(level),'WORKING',{'activity':'COMPLETED','rst_extracted':True,'source':'Actual solver and in-process DPF'})
    return result


@task(retries=0,cache_policy=NO_CACHE)
def architecture_compare(case_id):
    report=adapter().compare(BASE/'runs'/case_id)
    Registry().event(case_id,'comparison','WORKING',{'activity':'COMPLETED','numerical_passed':report['passed'],'physical_validation':'UNVERIFIED','gci':report['gci']})
    return report


@flow(name='shc-architecture-f-cubic-elastic-proof',retries=0,persist_result=True)
def cubic_proof(request_id:str,recover_case_id:str|None=None):
    UUID(request_id)
    if recover_case_id:UUID(recover_case_id)
    if os.environ.get('PREFECT_API_URL')!='http://127.0.0.1:4200/api':raise RuntimeError('Existing private Prefect server required')
    reg=Registry();inputs=manifest();old=reg.reserve(request_id,inputs,str(get_run_context().flow_run.id))
    if old:return {'cached_or_already_owned':True,'case_id':old['id'],'state':old['state'],'no_solver_replayed':True}
    parent=BASE/'runs'/request_id;parent.mkdir(parents=True,exist_ok=False)
    c=adapter().fixture();c['case_id']=request_id
    (parent/'input.json').write_text(json.dumps(c,indent=2),encoding='utf-8');(parent/'input_manifest.json').write_text(json.dumps(inputs,indent=2),encoding='utf-8')
    reg.claim('proof:'+request_id,'desktop',kind='ANSYS');reg.transition_claim('proof:'+request_id,'desktop',1,'RUNNING')
    try:
        evidence=architecture_verify_evidence(request_id)
        architecture_matlab(request_id,recover_case_id)
        for level in (0,1,2):architecture_cube_mesh(request_id,level,recover_case_id)
        result=architecture_compare(request_id)
        for name,h in inputs['source_sha256'].items():
            if file_sha(ROOT/name)!=h:raise RuntimeError('Executed source changed during solve')
        result.update(prefect_run_id=str(get_run_context().flow_run.id),evidence=evidence,input_manifest_sha256=file_sha(parent/'input_manifest.json'))
        (parent/'verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        reg.finish(request_id,'COMPLETED',result);reg.transition_claim('proof:'+request_id,'desktop',1,'COMPLETED')
        reg.event(request_id,'physical_validation','UNVERIFIED',{'reason':'No target experiments or heterogeneous liquid-core validation'})
        reg.event(request_id,'Fluent_handoff','BLOCKED',{'reason':'No verified rupture opening, wetting/finite release or deformation transfer'})
        return result
    except Exception as error:
        status='OUTCOME_UNKNOWN' if isinstance(error,TimeoutError) else 'FAILED'
        result={'case_id':request_id,'error_category':type(error).__name__,'error':str(error)[:1200],'no_automatic_retry':True,'observed_at':utc()}
        (parent/'failure.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        reg.finish(request_id,status,result);reg.transition_claim('proof:'+request_id,'desktop',1,status)
        reg.event(request_id,'proof','FAILED',{'activity':'STOPPED','error_category':type(error).__name__,'raw_output_preserved':True});raise
