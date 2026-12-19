"""Bounded authenticated operations exposed by the existing loopback bridge."""
import json
from pathlib import Path
from uuid import UUID,uuid5,NAMESPACE_URL
from shc.architecture_state import BASE,Registry,sha,utc
from shc.desktop_health import api

ANALYSIS_DEPLOYMENT='81579cc0-8e2d-4fbc-867c-d3f428aa4c8d'

def evidence_search(query=''):
    if not isinstance(query,str) or len(query)>160:raise ValueError('Bounded evidence query required')
    from shc.evidence import PACKAGE,EvidenceBundle,scoped_file
    from shc.architecture_state import file_sha
    bundle=EvidenceBundle.model_validate_json((PACKAGE/'sources/accepted_evidence.json').read_text(encoding='utf-8'));papers={p.paper_id:p for p in bundle.papers};rows=[]
    for f in bundle.facts:
        p=papers[f.paper_id]
        if query.casefold() not in json.dumps(f.model_dump()).casefold() and query.casefold() not in p.title.casefold():continue
        rows.append({'fact':f.model_dump(),'paper':p.model_dump(),'source_integrity_verified':file_sha(scoped_file(p.full_text_path))==p.sha256,'target_transfer':'NOT_APPROVED'})
    return {'observed_at':utc(),'results':rows[:50],'authority':'Exact source locations, immutable source SHA256; reference data cannot approve a model'}

def analysis_result(request_id):
    UUID(request_id);folder=BASE/'reasoning'/request_id
    request=json.loads((folder/'request.json').read_text(encoding='utf-8'))
    latest=json.loads((folder/'latest.json').read_text(encoding='utf-8')) if (folder/'latest.json').is_file() else {}
    name=latest.get('result_file')
    if name and (Path(name).name!=name or not name.startswith('result-')):raise ValueError('Invalid stored result identity')
    result=json.loads((folder/name).read_text(encoding='utf-8')) if name else {}
    return {'request':request,'latest':latest,'result':result}

def snapshot():
    from shc.agent_status import batches
    reg=Registry();state=reg.snapshot();completed=[]
    for r in state['jobs']:
        path=BASE/'runs'/r['id']/'verification.json'
        if r['state']=='COMPLETED' and path.is_file():completed.append(json.loads(path.read_text(encoding='utf-8')))
    analyses=[]
    folders=sorted((BASE/'reasoning').glob('*'),key=lambda p:p.stat().st_mtime,reverse=True) if (BASE/'reasoning').exists() else []
    for folder in folders[:30]:
        if not (folder/'request.json').is_file():continue
        try:
            d=analysis_result(folder.name);r=d['result'];analyses.append({'request_id':folder.name,'input_sha':d['request']['input_sha'],'status':r.get('status','WORKING'),
                'proposals':len(r.get('proposals',[])),'stages':r.get('stages',{}),'pending_review':bool(r.get('pending_review')),'observed_at':d['latest'].get('observed_at')})
        except (ValueError,OSError):continue
    try:
        ds=api('/deployments/filter',{});workers=[{'name':d['name'],'status':d.get('status'),'last_polled':d.get('last_polled')} for d in ds if d['name'].startswith('architecture-f-')]
    except Exception:workers=[{'status':'UNVERIFIED','reason':'Prefect API unavailable'}]
    benchmark=json.loads((BASE/'LOCAL_MODEL_BENCHMARK.json').read_text(encoding='utf-8')) if (BASE/'LOCAL_MODEL_BENCHMARK.json').exists() else {}
    legacy=json.loads((BASE/'MATLAB_REGRESSION_REPORT.json').read_text(encoding='utf-8')) if (BASE/'MATLAB_REGRESSION_REPORT.json').is_file() else None
    return {**state,'analyses':analyses,'numerical_verification':completed[0] if completed else None,'workers':workers,'legacy_matlab_regression':legacy,'execution_batches':batches(),
        'local_model':{'name':benchmark.get('model',{}).get('name'),'qualified':benchmark.get('eligible_for_bounded_local_roles',False)},
        'physical_validation':'UNVERIFIED','rupture_transport_curing_recovery':'BLOCKED_TARGET_EVIDENCE_REQUIRED','Fluent_handoff':'BLOCKED',
        'standalone_codex_transfer':'UNSUPPORTED','view_contract':'Read-only projections of recorded events and actual Prefect/solver results'}

def submit_analysis(request_id,decision_id=None,transport=api):
    UUID(request_id)
    if decision_id:UUID(decision_id)
    reg=Registry();parameters={'request_id':request_id}
    if decision_id:
        request=analysis_result(request_id)['request'];reg.get_decision(decision_id,request_id,request['input_sha']);parameters['decision_id']=decision_id
    ident=str(uuid5(NAMESPACE_URL,'shc-architecture-analysis:'+sha(parameters)))
    with reg.db() as d:
        d.execute('BEGIN IMMEDIATE');old=d.execute('SELECT * FROM submissions WHERE id=?',(ident,)).fetchone()
        if old:return {**dict(old),'duplicate':True,'no_submission_replayed':True}
        d.execute('INSERT INTO submissions VALUES(?,?,?,?,?,?)',(ident,ANALYSIS_DEPLOYMENT,sha(parameters),'SUBMITTING',None,utc()))
    try:
        result=transport('/deployments/'+ANALYSIS_DEPLOYMENT+'/create_flow_run',{'parameters':parameters,'idempotency_key':ident,'tags':['architecture-f','local-only']})
        job=str(UUID(result['id']))
        with reg.db() as d:d.execute("UPDATE submissions SET state='QUEUED',job_id=? WHERE id=?",(job,ident))
        return {'submission_id':ident,'job_id':job,'state':'QUEUED','duplicate':False}
    except Exception:
        with reg.db() as d:d.execute("UPDATE submissions SET state='SUBMISSION_UNKNOWN' WHERE id=?",(ident,))
        raise RuntimeError('Submission outcome unknown; reconcile Prefect idempotency key before any retry')

def review(data):
    if set(data)!={'request_id','input_sha','decision','reason'}:raise ValueError('Exact limited review fields required')
    previous=analysis_result(data['request_id'])
    if data['input_sha']!=previous['request']['input_sha'] or not previous['result'].get('pending_review'):raise PermissionError('No matching pending review')
    ident=Registry().decision(data['request_id'],data['input_sha'],data['decision'],'LOCAL_OWNER',data['reason'])
    return {'decision_id':ident,'scope':'Verification intent only; no material law or solver automatically adopted','submission':submit_analysis(data['request_id'],ident)}
