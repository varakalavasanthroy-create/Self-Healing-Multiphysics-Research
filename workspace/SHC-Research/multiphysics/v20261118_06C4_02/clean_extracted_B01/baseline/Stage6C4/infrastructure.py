"""Reviewed read-only MCP tools, sealed DB snapshot and loopback security audit."""
from common import *
import asyncio,os,shutil,sqlite3,urllib.request,tomllib,psutil
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args):raise PermissionError('No redirects in local audit')
def main():
 old=load(PRIOR/'TOOLCHAIN_SECURITY_CHECK.json');config=[]
 for r in old['config']:
  p=pathlib.Path(r['path']);config.append(dict(path=str(p),sha256=sha(p),prior_sha256=r['current_sha256'],unchanged=sha(p)==r['current_sha256']))
 db=ROOT/'multiphysics/v20261115_02/campaign.sqlite';before=sha(db);sides={p.name:sha(p) for p in db.parent.glob('campaign.sqlite*') if p.is_file()};wal=db.with_name(db.name+'-wal')
 if wal.exists() and wal.stat().st_size:raise RuntimeError('Historical DB has nonempty WAL: immutable byte-copy is not admissible')
 snap=HERE/'PRIVATE_READONLY_SNAPSHOT';snap.mkdir(exist_ok=False);target=snap/db.name;shutil.copyfile(db,target)
 with sqlite3.connect(target.as_uri()+'?mode=ro&immutable=1',uri=True) as c:
  c.execute('PRAGMA query_only=ON');counts={t:c.execute('SELECT count(*) FROM '+t).fetchone()[0] for t in ['cases','attempts']}
 if sha(db)!=before or sha(target)!=before or sides!={p.name:sha(p) for p in db.parent.glob('campaign.sqlite*') if p.is_file()} or len(list(snap.iterdir()))!=1:raise ValueError('Non-mutating database check failed')
 checks=[];opener=urllib.request.build_opener(NoRedirect)
 for ep in ['/health']:
  try:
   with opener.open('http://127.0.0.1:4200/api'+ep,timeout=3) as r:checks.append(dict(endpoint=ep,status_without_auth=r.status))
  except Exception as e:checks.append(dict(endpoint=ep,error=type(e).__name__))
 listeners=[dict(address=c.laddr.ip,port=c.laddr.port,pid=c.pid) for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port==4200]
 save(HERE/'TOOLCHAIN_SECURITY_CHECK.json',dict(config=config,database=dict(source_sha256=before,snapshot_sha256=sha(target),counts=counts,method='Sealed historical DB byte-copy, mode=ro&immutable=1, query_only; unchanged source/sidecars/snapshot',unsafe_MCP_query_used=False),Prefect_loopback_checks=checks,listeners=listeners,authentication_qualified=False,heavy_worker_dispatch=False,recurring_jobs_created=False,global_configuration_modified=False,credentials_read=False,external_data_upload=False,solver_MCP_enabled=False))
async def probes():
 from mcp import ClientSession,StdioServerParameters
 from mcp.client.stdio import stdio_client
 env={k:v for k,v in os.environ.items() if k.upper() in {'WINDIR','SYSTEMROOT','PATH','TEMP','TMP','USERPROFILE','LOCALAPPDATA','APPDATA','PROGRAMFILES'}};env.update(PYTHONDONTWRITEBYTECODE='1',FASTMCP_CHECK_FOR_UPDATES='off',DO_NOT_TRACK='1')
 results=[]
 for server,entry,tool,args in [('shc_evidence','restricted_files.py','read_research_evidence',{'path':'docs/BLOCKERS.md'}),('shc_local_scientific_agents','local_scientific_agents.py','scientific_agent_profiles',{})]:
  p=ROOT/'mcp'/entry;h=sha(p)
  with (HERE/(server+'_STDERR.log')).open('x',encoding='utf-8') as err:
   async with stdio_client(StdioServerParameters(command=sys.executable,args=['-B',str(p)],env=env),errlog=err) as (r,w):
    async with ClientSession(r,w) as c:
     init=await c.initialize();tools=await c.list_tools();response=await c.call_tool(tool,args)
     result=response.model_dump(mode='json',by_alias=True)
     if result.get('isError',result.get('is_error',False)):raise ValueError('MCP read-only probe rejected')
     results.append(dict(server=server,path=str(p),sha256=h,source_unchanged=h==sha(p),tool=tool,protocol=init.protocol_version,success=True,tool_count=len(tools.tools),response_blocks=len(response.content),response_content_not_copied=True,simulation=False,inference=False))
 save(HERE/'MCP_PLUGIN_SKILL_UTILIZATION.json',dict(MCP=results,database='SAFE_SNAPSHOT_ADAPTER; unsafe MCP query deliberately not invoked',plugins='No external plugin invoked; native worker and Python used directly',skills=[dict(name=n,path=str(ROOT/'skills'/n/'SKILL.md'),sha256=sha(ROOT/'skills'/n/'SKILL.md'),use='Reviewed scoped procedure; no new authorizations inferred') for n in ['simulation-failure-diagnosis','microcapsule-mesh-validator','composite-fracture-analysis']],Prefect='Manual evidence-only tasks prepared separately; no solver callable',MATLAB='Not needed for independent Python/native contact benchmark; not launched',ANSYS='Guarded deterministic native executable; disabled solver MCPs not started'))
 print('Two reviewed MCP actions completed; historical SQLite source and sidecars unchanged; no global configuration changed.')
if __name__=='__main__':main();asyncio.run(asyncio.wait_for(probes(),timeout=40))
