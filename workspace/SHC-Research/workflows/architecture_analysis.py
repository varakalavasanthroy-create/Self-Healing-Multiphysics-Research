"""Prefect owns analysis dispatch; the isolated coordinator only proposes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile
from uuid import UUID
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from prefect import flow,task
from prefect.cache_policies import NO_CACHE
from shc.architecture_state import BASE,Registry,sha,file_sha,utc
from workflows.cubic_proof import manifest

@task(retries=0,cache_policy=NO_CACHE)
def architecture_local_roles(request_id,decision_id=None):
    UUID(request_id)
    if decision_id:UUID(decision_id)
    folder=BASE/'reasoning'/request_id;folder.mkdir(parents=True,exist_ok=True)
    # Read the already verified exact-source bundle in the science environment.
    from shc.evidence import PACKAGE,EvidenceBundle,scoped_file
    source=PACKAGE/'sources/accepted_evidence.json';bundle=EvidenceBundle.model_validate_json(source.read_text(encoding='utf-8'));papers={p.paper_id:p for p in bundle.papers};rows=[]
    for p in bundle.papers:
        if file_sha(scoped_file(p.full_text_path))!=p.sha256:raise ValueError('Immutable source changed')
    for fact in bundle.facts:
        p=papers[fact.paper_id];rows.append({'evidence_id':fact.fact_id,'paper_id':fact.paper_id,
            'source_location':p.doi+'; '+str(fact.location.model_dump())[:700]+'; SHA256 '+p.sha256,
            'fact':('UNAPPROVED TARGET TRANSFER. '+fact.location.quote)[:1200]})
    body={'request_id':request_id,'problem':'Audit the PMMA-shell/DCPD-core epoxy research evidence. Check the corrected cubic geometry and homogeneous elastic verification fixture. Identify missing experimental rupture, wetting, catalyst, fracture recovery and structural-to-fluid handoff evidence. Propose only; never execute, approve material laws, or treat numerical agreement as experimental validation.',
        'evidence':rows,'bundle_sha256':file_sha(source),'specification_sha256':file_sha(BASE/'ELASTIC_PROOF_SPECIFICATION.md'),
        'numeric_manifest_sha256':sha(manifest()),'backend':'qualified_local'}
    request={**body,'input_sha':sha(body)};path=folder/'request.json'
    paths=[Path(__file__),ROOT/'scripts/architecture_reasoning.py',ROOT/'shc/reasoning_graph.py',ROOT/'shc/local_reasoning.py',ROOT/'shc/architecture_state.py',
        ROOT/'research/evidence_workflow/v20261108_01/integrations/hermes_coordinator.py',BASE/'COORDINATOR_REQUIREMENTS.lock.txt',BASE/'COORDINATOR_SQLITE_RUNTIME.json']
    sources={p.relative_to(ROOT).as_posix():file_sha(p) for p in paths};source_path=folder/'coordinator_source_manifest.json'
    if source_path.exists():
        if json.loads(source_path.read_text(encoding='utf-8'))!=sources:raise PermissionError('Coordinator source/runtime changed; keep the previous checkpoint read-only and create a new reviewed version')
    elif path.exists():raise PermissionError('An older graph lacks this source-pinning contract; no silent checkpoint migration')
    else:
        source_path.write_text(json.dumps(sources,indent=2),encoding='utf-8')
        with zipfile.ZipFile(folder/'EXECUTED_COORDINATOR_SOURCE.zip','x',compression=zipfile.ZIP_DEFLATED) as archive:
            for p in paths:archive.write(p,p.relative_to(ROOT).as_posix())
    if path.exists():
        previous=json.loads(path.read_text(encoding='utf-8'))
        if previous!=request:raise ValueError('An existing analysis identity is immutable; create a new reviewed request')
    else:path.write_text(json.dumps(request,indent=2),encoding='utf-8')
    env=os.environ.copy();env.update(LANGSMITH_TRACING='false',LANGCHAIN_TRACING_V2='false',PYTHONUTF8='1')
    # No cloud-provider credentials are inherited by the local inference process.
    for key in list(env):
        if key.endswith(('_API_KEY','_API_TOKEN')) or key in {'LANGSMITH_API_KEY','OPENAI_BASE_URL'}:env.pop(key)
    command=[str(ROOT/'.venv-coordinator/Scripts/python.exe'),'-X','utf8',str(ROOT/'scripts/architecture_reasoning.py'),request_id]
    if decision_id:command+=['--decision-id',decision_id]
    Registry().event(request_id,'Prefect.local_analysis','WORKING',{'activity':'STARTED','cloud_requests_allowed':False})
    with (folder/('launch-'+str(__import__('uuid').uuid4())+'.log')).open('wb') as out:
        child=subprocess.Popen(command,cwd=ROOT,env=env,stdout=out,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        try:code=child.wait(timeout=1100)
        except subprocess.TimeoutExpired:
            child.terminate();child.wait(timeout=15)
            Registry().event(request_id,'Prefect.local_analysis','BLOCKED',{'activity':'OUTCOME_UNKNOWN','no_automatic_replay':True});raise
    if code:raise RuntimeError('Local coordinator failed; inspect preserved launch log; no automatic retry')
    if any(file_sha(ROOT/name)!=digest for name,digest in sources.items()):raise RuntimeError('Coordinator source changed during inference; result requires explicit review')
    latest=json.loads((folder/'latest.json').read_text(encoding='utf-8'));result=json.loads((folder/latest['result_file']).read_text(encoding='utf-8'))
    Registry().event(request_id,'Prefect.local_analysis',result['status'],{'activity':'COMPLETED','proposal_count':len(result.get('proposals',[])),'pending_review':bool(result.get('pending_review')),'solvers_submitted':False})
    # Reuse the durable native-channel outbox. No bot token or cloud key enters a role.
    from shc.phone_jobs import PhoneLedger
    phone=ROOT/'deployment/phone_research/v20261108_01'
    config=json.loads((phone/'config.json').read_text(encoding='utf-8'))
    notice='REQUIRES_REVIEW' if result.get('pending_review') else result['status']
    PhoneLedger(phone/'private/phone.sqlite',config).enqueue(None,'architecture-analysis:'+request_id+':'+notice,
        f'Local scientific analysis {request_id}: {notice}; {len(result.get("proposals",[]))}/7 bounded role proposals recorded. No new simulation or target material law was adopted. Review evidence and numerical results on the desktop dashboard.')
    return {'request_id':request_id,'status':result['status'],'result_file':str(folder/latest['result_file']),'proposal_count':len(result.get('proposals',[])),'requires_approval':bool(result.get('pending_review')),'no_solver_submitted':True}

@flow(name='shc-architecture-f-local-scientific-analysis',retries=0,persist_result=True)
def architecture_analysis(request_id:str,decision_id:str|None=None):
    if os.environ.get('PREFECT_API_URL')!='http://127.0.0.1:4200/api':raise RuntimeError('Private Prefect required')
    return architecture_local_roles(request_id,decision_id)
