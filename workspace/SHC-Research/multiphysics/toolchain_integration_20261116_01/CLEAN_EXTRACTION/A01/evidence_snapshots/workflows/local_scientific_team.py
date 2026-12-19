"""Four skill-backed local reviewers, optional owner-approved fixed solver subflow."""
import asyncio,hashlib,hmac,json,os,sys,uuid
from pathlib import Path
from prefect import flow,task
from prefect.cache_policies import NO_CACHE
from prefect.context import get_run_context
from shc.local_scientific_team import ROOT,BASE,load_manifest,digest
from shc.local_reasoning import propose
from shc.architecture_state import utc,sha
from workflows.evidence_research import fixed_resource_slot,verify_baseline

def write_status(folder,data):
    data['observed_at']=utc();(folder/'result.json').write_text(json.dumps(data,indent=2))
    # Secret-free projection for the existing isolated OpenClaw account.
    public=Path('C:/Users/Public/SHC-Research-AI/workspace/local-scientific-agents-status.json')
    projection={k:data.get(k) for k in ['run_id','prefect_run_id','observed_at','status','role_states','verification_case_id','verification_state']}
    tmp=public.with_suffix('.tmp');tmp.write_text(json.dumps(projection,indent=2));tmp.replace(public)

async def mcp_contexts():
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
    env={k:v for k,v in os.environ.items() if k.upper() in {'WINDIR','SYSTEMROOT','PATH','TEMP','TMP','USERPROFILE','LOCALAPPDATA','APPDATA','PROGRAMFILES'}}
    env['FASTMCP_CHECK_FOR_UPDATES']='off'
    async with stdio_client(StdioServerParameters(command=str(ROOT/'.venv/Scripts/python.exe'),args=[str(ROOT/'mcp/local_scientific_agents.py')],env=env)) as (r,w):
        async with ClientSession(r,w) as session:
            init=await session.initialize();tool_list=await session.list_tools();contexts={}
            if {t.name for t in tool_list.tools}!={'scientific_role_context','scientific_agent_profiles','scientific_evidence_search','scientific_run_status'}:raise PermissionError('Unexpected MCP tool exposure')
            for role in ['science','matlab','structural','fluent']:
                response=await session.call_tool('scientific_role_context',{'role':role})
                if response.is_error:raise RuntimeError('MCP context rejected for '+role)
                blocks=[b.text for b in response.content if b.type=='text']
                if len(blocks)!=1:raise ValueError('Ambiguous MCP context response')
                contexts[role]=json.loads(blocks[0])
            return {'protocol':init.protocol_version,'tools':[t.name for t in tool_list.tools],'contexts':contexts}

@task(retries=0,cache_policy=NO_CACHE)
def native_mcp_diagnostics(run_id):
    from scripts.mcp_probe import probe
    result={}
    calls={'matlab':{'name':'detect_matlab_toolboxes','arguments':{}},
           'mechanical':{'name':'check_mechanical_installed','arguments':{}},
           'fluent':{'name':'find_api','arguments':{'query':'surface tension','top_k':3,'compact':True}}}
    with fixed_resource_slot('local-team-mcp-diagnostics.lock'):
        for name,call in calls.items():
            source=json.loads((ROOT/f'mcp/{name}-probe.json').read_text())
            d=asyncio.run(asyncio.wait_for(probe(source['command'],source['args'],call),timeout=140))
            (BASE/'runs'/run_id/(name+'-native-mcp.json')).write_text(json.dumps(d,indent=2))
            if d['call'].get('isError'):raise RuntimeError(name+' read-only MCP diagnostic failed')
            result[name]={'protocol':d['protocol'],'tool':call['name'],'status':'EXECUTED_READ_ONLY_DIAGNOSTIC','tool_count':len(d['tools'])}
    return result

@task(retries=0,cache_policy=NO_CACHE)
def local_skill_review(run_id,role,context):
    profile=context['profile'];guidance=' '.join(x['guidance_excerpt'] for x in context['skills'])
    problem=('Audit the existing self-healing composite evidence and approved verification fixtures. '+profile['question']+' Reviewed procedural guidance: '+guidance)[:1450]
    payload={'problem':problem,'evidence':context['evidence'],'delegation_depth':0}
    with fixed_resource_slot('local-team-inference.lock'):
        result=propose(profile['reasoning_role'],payload,backend='qualified_local')
    result['profile_role']=role;result['skill_sha256']={s['name']:s['sha256'] for s in context['skills']};result['mcp_context_sha256']=sha(context)
    (BASE/'runs'/run_id/(role+'-local-proposal.json')).write_text(json.dumps(result,indent=2))
    if result.get('status')!='PROPOSAL_SCHEMA_VERIFIED':raise RuntimeError('Local role did not pass its bounded contract: '+role)
    return result

def approve_fixed_numeric_scope(ident):
    from workflows.all_agents import execution_manifest,authorize
    from shc.architecture_state import BASE as ARCH
    inputs=execution_manifest(ident);target=ARCH/'private/batch-approvals'/(ident+'.json');target.parent.mkdir(exist_ok=True)
    if target.is_file():return authorize(ident,inputs)
    sys.path.insert(0,str(ROOT/'deployment/ai_failover/v20261107_01/scripts'));from common import dpapi
    key=dpapi((ARCH/'private/owner-review-key.dpapi').read_bytes())
    record={'request_id':ident,'input_sha256':sha(inputs),'scope':'VERIFICATION_ONLY','created_at':utc(),
        'reason':'Owner explicitly requested local scientific, MATLAB, structural and Fluent agents. Fixed synthetic verification only; no generated code, target material law or experimental validation is approved.'}
    record['hmac_sha256']=hmac.new(key,json.dumps(record,sort_keys=True).encode(),hashlib.sha256).hexdigest()
    with target.open('x',encoding='utf-8') as out:json.dump(record,out,indent=2)
    return authorize(ident,inputs)

@flow(name='shc-skill-backed-local-scientific-team',retries=0,persist_result=True)
def local_scientific_team(run_id:str,execute_fixed_benchmarks:bool=False):
    uuid.UUID(run_id)
    if os.environ.get('PREFECT_API_URL')!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback Prefect required')
    if type(execute_fixed_benchmarks) is not bool:raise ValueError('Explicit owner Boolean required')
    folder=BASE/'runs'/run_id;folder.mkdir(parents=True,exist_ok=False)
    state={'execution_id':'local_scientific_agents_20261109_01','run_id':run_id,'prefect_run_id':str(get_run_context().flow_run.id),
        'status':'RUNNING','role_states':{},'cloud_requests':False,'scheduler':'Prefect only','physical_validation':'NOT_ESTABLISHED'}
    write_status(folder,state)
    sources=[Path(__file__),ROOT/'shc/local_scientific_team.py',ROOT/'mcp/local_scientific_agents.py',BASE/'AGENT_PROFILES.json']
    pins={p.relative_to(ROOT).as_posix():digest(p) for p in sources};(folder/'SOURCE_MANIFEST.json').write_text(json.dumps(pins,indent=2))
    try:
        verify_baseline();load_manifest();exchange=asyncio.run(asyncio.wait_for(mcp_contexts(),timeout=90))
        (folder/'MCP_CONTEXT_EXCHANGE.json').write_text(json.dumps(exchange,indent=2));state['mcp_protocol']=exchange['protocol']
        state['native_mcp_diagnostics']=native_mcp_diagnostics(run_id);write_status(folder,state)
        for role,context in exchange['contexts'].items():
            state['role_states'][role]='RUNNING';write_status(folder,state)
            local_skill_review(run_id,role,context);state['role_states'][role]='EXECUTED_PROPOSAL_REQUIRES_SCIENTIFIC_REVIEW';write_status(folder,state)
        if execute_fixed_benchmarks:
            approve_fixed_numeric_scope(run_id);state['verification_case_id']=run_id;state['verification_state']='RUNNING_FIXED_VERIFICATION';write_status(folder,state)
            from workflows.all_agents import all_agents
            numeric=all_agents(run_id);(folder/'FIXED_NUMERICAL_RESULT.json').write_text(json.dumps(numeric,indent=2));state['verification_state']=numeric['status']
        if any(digest(ROOT/p)!=h for p,h in pins.items()):raise RuntimeError('Pinned source changed during execution')
        load_manifest();verify_baseline();state['status']='COMPLETED_LOCAL_TEAM_VERIFICATION_ONLY' if execute_fixed_benchmarks else 'COMPLETED_LOCAL_PROPOSALS_REQUIRES_REVIEW'
        write_status(folder,state);return state
    except Exception as e:
        state.update(status='FAILED',error_type=type(e).__name__,reason=str(e)[:700],no_automatic_replay=True);write_status(folder,state);raise
