"""Reviewed local STDIO servers only. No solver servers, shell tools or DB queries."""
import asyncio,json,os,sys,time
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
async def one(name,entry,call):
    env={k:v for k,v in os.environ.items() if k.upper() in {'WINDIR','SYSTEMROOT','PATH','TEMP','TMP','USERPROFILE','LOCALAPPDATA','APPDATA','PROGRAMFILES'}}
    env.update(PYTHONDONTWRITEBYTECODE='1',FASTMCP_CHECK_FOR_UPDATES='off',DO_NOT_TRACK='1')
    row=dict(name=name,source=str(entry),command=[sys.executable,'-B',str(entry)],scope='INITIALIZE_LIST_TOOLS'+('_READ_ALLOWLISTED_TOOL' if call else ''),starts_solver=False,external_services=False)
    try:
        with (HERE/(name+'_MCP_STDERR.log')).open('x',encoding='utf-8') as err:
            async with stdio_client(StdioServerParameters(command=sys.executable,args=['-B',str(entry)],env=env),errlog=err) as (r,w):
                async with ClientSession(r,w) as client:
                    init=await client.initialize();tools=await client.list_tools()
                    row.update(protocol=str(init.protocol_version),tools=[t.name for t in tools.tools],schemas=[t.model_dump(mode='json',by_alias=True) for t in tools.tools])
                    if call:
                        response=await client.call_tool(call[0],call[1]);raw=response.model_dump(mode='json',by_alias=True)
                        row.update(tool_called=call[0],call_is_error=raw.get('isError',raw.get('is_error',False)),returned_content_blocks=len(response.content))
                        # Do not package context/profile/private material. Verify response scope only.
                        if row['call_is_error']:raise RuntimeError('Read-only tool returned an error')
                    row['status']='TESTED_READ_ONLY' if call else 'TESTED_PROTOCOL_ONLY'
    except Exception as e:row.update(status='BROKEN_OR_UNAVAILABLE',error_type=type(e).__name__,error=str(e)[:500])
    return row
async def main():
    rows=[]
    for name,file,call in [
        ('shc_evidence','restricted_files.py',('read_research_evidence',{'path':'docs/BLOCKERS.md'})),
        ('shc_scientific_database','research_database.py',None),
        ('shc_local_scientific_agents','local_scientific_agents.py',('scientific_agent_profiles',{}))]:
        try:r=await asyncio.wait_for(one(name,ROOT/'mcp'/file,call),timeout=35)
        except TimeoutError:r=dict(name=name,status='UNAVAILABLE_TIMEOUT',error='35s reviewed protocol/read-only check timed out')
        rows.append(r);(HERE/'LOCAL_MCP_PROBE_RESULTS.json').write_text(json.dumps(rows,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in r.items() if k not in {'schemas'}}),flush=True)
if __name__=='__main__':asyncio.run(main())
