"""Current source/permission review, genuinely immutable SQLite snapshot and MCP profile read."""
import asyncio,os,sys,shutil,sqlite3,tomllib,urllib.request,psutil
from common import *
class NoRemoteRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):raise PermissionError('Redirect not allowed in loopback-only audit')
def main():
 config=[]
 for row in load(TI/'TOOL_CONFIGURATION_INTEGRITY.json'):
  p=row['path'];config.append(dict(path=p,old_sha256=row['current_sha256'],current_sha256=sha(p),unchanged=sha(p)==row['current_sha256']))
 for p in [ROOT/'mcp/local_scientific_agents.py',ROOT/'mcp/research_database.py',ROOT/'shc/evidence.py']:
  config.append(dict(path=str(p),current_sha256=sha(p),purpose='Reviewed read-only profile or excluded write-capable retrieval constructor'))
 candidate=tomllib.loads((ROOT/'mcp/codex.candidate.toml').read_text())['mcp_servers'];disabled={n:candidate[n]['enabled'] is False for n in ['matlab','mechanical','fluent']}
 original=ROOT/'multiphysics/v20261115_02/campaign.sqlite';before=sha(original);sidecars={p.name:sha(p) for p in original.parent.glob('campaign.sqlite*') if p.is_file()};wal=original.with_name(original.name+'-wal')
 if wal.exists() and wal.stat().st_size:raise RuntimeError('Cannot byte-copy an active/nonempty WAL database; consistent snapshot required')
 folder=HERE/'readonly_database_snapshot';folder.mkdir(exist_ok=False);copy=folder/'campaign.sqlite';shutil.copy2(original,copy);listing=sorted(p.name for p in folder.iterdir())
 with sqlite3.connect(copy.as_uri()+'?mode=ro&immutable=1',uri=True) as c:
  c.execute('PRAGMA query_only=ON');counts={n:c.execute('SELECT count(*) FROM "'+n+'"').fetchone()[0] for n in ['cases','attempts']}
 unchanged=sha(copy)==before and sorted(p.name for p in folder.iterdir())==listing and sha(original)==before and sidecars=={p.name:sha(p) for p in original.parent.glob('campaign.sqlite*') if p.is_file()}
 if not unchanged:raise RuntimeError('Read-only SQLite snapshot or original sidecar changed')
 source=(ROOT/'shc/evidence.py').read_text();database=dict(original=str(original),sha256=before,snapshot_sha256=sha(copy),method='Copied sealed historical DB with no nonempty WAL; URI mode=ro&immutable=1 plus query_only',unchanged_original_snapshot_and_sidecars=unchanged,counts=counts,old_MCP_query_invoked=False,unsafe_constructor_evidence=all(x in source for x in ['CREATE TABLE IF NOT EXISTS','PRAGMA journal_mode=WAL']))
 requests=[];opener=urllib.request.build_opener(NoRemoteRedirect)
 old_run=load(TI/'WORKFLOW_DRY_RUN_RESULT.json')['prefect_run_id']
 for endpoint in ['/health','/flow_runs/'+old_run]:
  try:
   with opener.open('http://127.0.0.1:4200/api'+endpoint,timeout=3) as r:requests.append(dict(endpoint=endpoint,status_without_authorization_header=r.status))
  except Exception as e:requests.append(dict(endpoint=endpoint,error_type=type(e).__name__,error=str(e)[:150]))
 listeners=[dict(address=c.laddr.ip,port=c.laddr.port,pid=c.pid) for c in psutil.net_connections(kind='tcp') if c.status=='LISTEN' and c.laddr.port==4200]
 heavy=[p.info for p in psutil.process_iter(['pid','name']) if any(n in (p.info['name'] or '').lower() for n in ['ansys','fluent','matlab'])]
 save(HERE/'TOOLCHAIN_SECURITY_CHECK.json',dict(config=config,solver_MCP_candidates_disabled=disabled,SQLite=database,Prefect_loopback_checks=requests,Prefect_listeners=listeners,authentication_qualified=False,credential_values_read=False,proposed_workflow='MANUAL_READ_ONLY_DIAGNOSTIC_ONLY_NO_SOLVER_CALLABLES_NO_SCHEDULE',heavy_processes_observed=heavy,available_RAM_GiB=psutil.virtual_memory().available/1024**3,resource_lock_path=str(ROOT/'logs/heavy-solver.lock'),resource_lock_acquired=False,license_capacity='NOT_CHECKED_OUT_NO_NATIVE_SOLVE_PLANNED',global_settings_changed=False))
 print('SQLite',counts,'original/snapshot/sidecars unchanged; candidates disabled',disabled,'Prefect checks',requests)
async def profile():
 from mcp import ClientSession,StdioServerParameters
 from mcp.client.stdio import stdio_client
 env={k:v for k,v in os.environ.items() if k.upper() in {'WINDIR','SYSTEMROOT','PATH','TEMP','TMP','USERPROFILE','LOCALAPPDATA','APPDATA','PROGRAMFILES'}};env.update(PYTHONDONTWRITEBYTECODE='1',FASTMCP_CHECK_FOR_UPDATES='off',DO_NOT_TRACK='1')
 entry=ROOT/'mcp/local_scientific_agents.py';before=sha(entry)
 with (HERE/'MCP_PROFILE_STDERR.log').open('x',encoding='utf-8') as err:
  async with stdio_client(StdioServerParameters(command=sys.executable,args=['-B',str(entry)],env=env),errlog=err) as (r,w):
   async with ClientSession(r,w) as c:
    init=await c.initialize();tools=await c.list_tools();res=await c.call_tool('scientific_agent_profiles',{});d=res.model_dump(mode='json',by_alias=True)
    if d.get('isError',d.get('is_error',False)):raise RuntimeError('Profile tool rejected')
    save(HERE/'MCP_UTILIZATION.json',dict(server='shc_local_scientific_agents',source_path=str(entry),source_sha256=before,source_unchanged=before==sha(entry),protocol=init.protocol_version,available_tools=[t.name for t in tools.tools],tool_invoked='scientific_agent_profiles',returned_blocks=len(res.content),profile_values_not_copied=True,inference_or_delegation=False,solver_process=False,database_query=False,external_plugin_calls=0))
if __name__=='__main__':main();asyncio.run(asyncio.wait_for(profile(),timeout=35))
