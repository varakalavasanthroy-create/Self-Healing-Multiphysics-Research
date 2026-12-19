"""Actual Qwen tool selection -> strictly gated STDIO MCP call; no solvers."""
import asyncio,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
from prefect import flow,task
from prefect.cache_policies import NO_CACHE
from prefect.context import get_run_context
from shc.local_scientific_team import BASE,digest
from shc.local_reasoning import ollama,qualified_identity,admission
from shc.local_mcp_tool_gate import validate_call
from shc.architecture_state import utc,sha
from workflows.evidence_research import fixed_resource_slot

async def check():
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
    env={k:v for k,v in os.environ.items() if k.upper() in {'WINDIR','SYSTEMROOT','PATH','TEMP','TMP','USERPROFILE','LOCALAPPDATA','APPDATA','PROGRAMFILES'}}
    env['FASTMCP_CHECK_FOR_UPDATES']='off';results=[]
    async with stdio_client(StdioServerParameters(command=str(ROOT/'.venv/Scripts/python.exe'),args=[str(ROOT/'mcp/local_scientific_agents.py')],env=env)) as (r,w):
        async with ClientSession(r,w) as session:
            await session.initialize();listing=await session.list_tools()
            tools=[{'type':'function','function':{'name':t.name,'description':t.description,'parameters':t.input_schema}} for t in listing.tools if t.name in {'scientific_role_context','scientific_agent_profiles'}]
            for role in ['science','matlab','structural','fluent']:
                response=ollama('/api/chat',{'model':'qwen3:4b','stream':False,'think':False,'keep_alive':0,'tools':tools,
                  'messages':[{'role':'system','content':'You may request only read-only local scientific MCP context. Do not execute code or submit jobs.'},
                              {'role':'user','content':f'Call scientific_role_context with role exactly "{role}". Do not list profiles first. Return only that single tool call.'}],
                  'options':{'temperature':0,'num_ctx':4096,'num_predict':256}},timeout=90)
                call=validate_call(response.get('message',{}),role)
                result=await session.call_tool(call['name'],call['arguments'])
                if result.is_error:raise RuntimeError('Native MCP rejected model-requested context')
                content=json.loads(next(b.text for b in result.content if b.type=='text'))
                if content['role']!=role:raise RuntimeError('Wrong MCP role context returned')
                results.append({'role':role,'model_requested_tool':call,'mcp_dispatch_succeeded':True,'context_sha256':sha(content),
                    'eval_count':response.get('eval_count'),'done_reason':response.get('done_reason')})
    return results

@task(retries=0,cache_policy=NO_CACHE)
def qualification():
    path=BASE/'READONLY_TOOL_QUALIFICATION.json'
    if path.exists():raise FileExistsError('Qualification evidence already exists; preserve it')
    record={'execution_id':'local_scientific_agents_20261109_01','observed_at':utc(),'prefect_run_id':str(get_run_context().task_run.flow_run_id),
        'scope':'Two-tool catalog; one scientific_role_context call per explicit role request. Not a general tool-agent qualification; no numerical job submission.',
        'source_sha256':digest(Path(__file__)),'status':'RUNNING','cloud_requests':False}
    try:
        with fixed_resource_slot('readonly-mcp-qualification.lock'):
            admission();record['model']=qualified_identity();record['calls']=asyncio.run(asyncio.wait_for(check(),timeout=420))
        record['status']='PASSED_NARROW_READONLY_CONTEXT_CALLS'
    except Exception as e:record.update(status='FAILED',error_type=type(e).__name__,reason=str(e)[:700]);raise
    finally:record['finished_at']=utc();path.write_text(json.dumps(record,indent=2))
    return record

@flow(name='shc-local-readonly-mcp-tool-qualification',retries=0)
def run():return qualification()
if __name__=='__main__':run()
