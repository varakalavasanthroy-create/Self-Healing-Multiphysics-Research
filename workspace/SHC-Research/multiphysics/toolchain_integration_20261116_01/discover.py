"""Bounded local discovery. Never starts a server or prints secret values."""
from pathlib import Path
import os,json,re,hashlib,tomllib,ast,sys,importlib.metadata,stat,zipfile
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];PARENT=ROOT.parent;USER=Path.home()
EXCLUDE={'.git','node_modules','__pycache__','.pytest_cache','backups','logs','sessions','attachments','PORTABLE_CLEAN_REPLAY','.prefect','results','08_results','00_original_workspace','models','.sandbox-secrets','auth.json','auth.lock','state_5.sqlite'}
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def save(name,data): (HERE/name).write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')
def linked(p):
 try:return p.is_symlink() or bool(p.stat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)
 except (AttributeError,OSError):return p.is_symlink()
def walk(root,depth=12):
 if not root.exists():return
 for base,dirs,files in os.walk(root,followlinks=False):
  p=Path(base);d=len(p.relative_to(root).parts)
  dirs[:]=[n for n in dirs if n not in EXCLUDE and not n.startswith(('.venv','toolchain_integration')) and not linked(p/n) and d<depth]
  for n in files:
   p=Path(base)/n
   if not linked(p):yield p
def redact(v,key=''):
 if re.search(r'password|secret|token|api.?key|authorization|credential|auth_string',key,re.I):return '[REDACTED; presence only]'
 if isinstance(v,dict):return {k:redact(x,k) for k,x in v.items()}
 if isinstance(v,list):return [redact(x) for x in v]
 if isinstance(v,str):
  v=re.sub(r'(?i)(https?://)[^/@\s]+:[^/@\s]+@',r'\1[REDACTED]@',v)
  v=re.sub(r'(?i)((?:token|password|key|secret)=)[^&\s]+',r'\1[REDACTED]',v)
  v=re.sub(r'\b\d{8,12}:[A-Za-z0-9_-]{25,}\b','[REDACTED_BOT_TOKEN]',v)
 return v
def parse(p):
 try:
  t=p.read_text(encoding='utf-8-sig',errors='replace')
  return tomllib.loads(t) if p.suffix=='.toml' else json.loads(t)
 except Exception:return None
def distribution_inventory(env):
 sp=env/'Lib/site-packages'
 if not sp.exists():return []
 want=re.compile(r'^(mcp|fastmcp|prefect|langgraph|langchain|ansys.*|numpy|scipy|sympy|pandas|matplotlib|pytest|pydantic|gmsh|pyvista|salib|mlflow|streamlit|zotero.*)$',re.I)
 return [dict(name=d.metadata.get('Name'),version=d.version,path=str(d.locate_file('')),environment=str(env),requirements=d.requires or []) for d in importlib.metadata.distributions(path=[str(sp)]) if want.match(d.metadata.get('Name',''))]
def main():
 paths=list(walk(PARENT));files=[p for p in paths if p.suffix.lower() in {'.py','.toml','.json','.yaml','.yml','.md','.ps1','.bat','.cmd','.js','.ts'}]
 configs=[p for p in files if p.name.lower() in {'mcp.json','.mcp.json','mcp_config.json','config.toml','codex.candidate.toml'} or ('mcp' in p.name.lower() and p.suffix in {'.toml','.yaml','.yml'})]
 userconfigs=[USER/'.codex/config.toml',USER/'.claude.json',USER/'.claude/settings.json',USER/'.claude/mcp.json',USER/'.cursor/mcp.json',USER/'AppData/Roaming/Code/User/mcp.json',USER/'AppData/Roaming/Code/User/settings.json',USER/'.openclaw/openclaw.json',USER/'.hermes/config.yaml']
 configs+= [p for p in userconfigs if p.is_file() and not linked(p)]
 seen=set();servers=[];config_meta=[]
 for p in configs:
  if str(p) in seen:continue
  seen.add(str(p));obj=parse(p);config_meta.append(dict(path=str(p),sha256=sha(p),parseable=obj is not None,top_level_keys=list(obj or {})))
  if not isinstance(obj,dict):continue
  tables=obj.get('mcp_servers',obj.get('mcpServers',obj.get('servers',{})))
  if 'mcp' in obj and isinstance(obj['mcp'],dict):tables=obj['mcp'].get('servers',tables)
  if not isinstance(tables,dict):continue
  for name,c in tables.items():
   if not isinstance(c,dict):continue
   command=c.get('command');args=c.get('args',[]);url=c.get('url',c.get('serverUrl'))
   local=[]
   for v in [command]+args:
    if isinstance(v,str) and (Path(v).is_absolute() or re.match(r'^[A-Za-z]:',v)) and Path(v).exists():local.append(v)
   servers.append(dict(server_name=name,configuration_source=str(p),configuration_sha256=sha(p),transport=c.get('type','streamable-http' if url else 'stdio'),startup_command=redact([command]+args) if command else None,url=redact(url),installation_paths=local,enabled=c.get('enabled',True),environment_variable_names=list(c.get('env',{})),status='CONFIGURED' if '.candidate.' not in p.name else 'UNVERIFIED_CANDIDATE',current_session_connection='NOT_PROVEN',last_verified='CONFIGURATION_ONLY_2026-11-16',config_scope='USER_CODEX' if p==USER/'.codex/config.toml' else 'PROJECT_OR_OTHER_CLIENT'))
 # Unconfigured project-owned implementations (not tests or vendor examples).
 implementations=[]
 for p in files:
  if p.suffix!='.py' or not (p.parent==ROOT/'mcp'):continue
  t=p.read_text(errors='replace')
  if 'FastMCP' not in t and 'mcp.server' not in t:continue
  tools=re.findall(r'@(?:\w+\.)?(?:tool|resource)\([^)]*\)\s*(?:async\s+)?def\s+(\w+)',t)
  implementations.append(dict(path=str(p),sha256=sha(p),supported_tools=tools,source_read=True,provenance='LOCAL_SOURCE_IMPLEMENTATION_NOT_OPERATIONAL_CLAIM'))
 # Review actual skill files; content hashes deduplicate published/project copies.
 skillpaths=[p for p in paths if p.name=='SKILL.md']
 for r in [USER/'.codex/skills',USER/'.codex/plugins/cache',USER/'.agents/skills',USER/'.claude/skills',USER/'.cursor/skills']:
  skillpaths += [p for p in walk(r,10) if p.name=='SKILL.md']
 skills=[]
 for p in sorted(set(skillpaths)):
  t=p.read_text(encoding='utf-8-sig',errors='replace');nm=re.search(r'^name:\s*["\']?([^\n"\']+)',t,re.M);desc=re.search(r'^description:\s*(.*)',t,re.M)
  skills.append(dict(name=nm[1].strip() if nm else p.parent.name,instructions_path=str(p),sha256=sha(p),purpose=(desc[1] if desc else next((a for a in t.splitlines() if a.strip() and not a.startswith('#')),''))[:500],full_text_read=True,lines=len(t.splitlines()),behavior_flags={k:bool(re.search(v,t,re.I)) for k,v in {'external_access':r'https?://|network|download|upload|web search','process_execution':r'subprocess|execute|solver|run.*command|bash|powershell','file_modification':r'write|create|edit|delete|install|overwrite','approval_rule':r'permission|approval|confirm','verification':r'verif|test|validat|regression'}.items()},review_status='DISCOVERED_CONTENT_SCANNED_NOT_YET_ADMITTED',local_application='Codex/project agent workflow',required_software='See actual instruction file; not inferred from directory name'))
 # Plugin manifests are distinct from distributions and source-only archives.
 manifests=[]
 for r in [USER/'.codex/plugins/cache',ROOT/'integrations',ROOT/'deployment',USER/'.vscode/extensions']:
  for p in walk(r,10):
   if p.name=='plugin.json' and p.parent.name in {'.codex-plugin','.claude-plugin'} or p.name=='openclaw.plugin.json' or p.name=='package.json' and r==USER/'.vscode/extensions' and p.parent.parent==r:
    o=parse(p)
    if isinstance(o,dict):manifests.append(dict(name=o.get('name',p.parent.name),type='VS_CODE_EXTENSION' if r==USER/'.vscode/extensions' else 'OPENCLAW_PLUGIN' if p.name=='openclaw.plugin.json' else 'CODEX_CLAUDE_PLUGIN_PACKAGE',path=str(p.parent),manifest_path=str(p),version=o.get('version'),description=o.get('description'),sha256=sha(p),manifest_fields=list(o),connection_status='LOCAL_PACKAGE_FOUND_CONNECTION_UNVERIFIED'))
 envs=list(ROOT.glob('.venv*'));packages=[x for e in envs for x in distribution_inventory(e)]
 docs=[str(p) for p in paths if p.name=='AGENTS.md']+[str(USER/'.codex/AGENTS.md'),str(USER/'.codex/RTK.md')]
 archive=[]
 for folder in [PARENT/'ansys mcp',PARENT/'mcp',PARENT/'prefect',PARENT/'scienrific agent skills']:
  for p in folder.glob('*.zip'):
   with zipfile.ZipFile(p) as z:
    names=z.namelist();m=[n for n in names if n.endswith(('SKILL.md','plugin.json','pyproject.toml','package.json'))]
   archive.append(dict(path=str(p),size=p.stat().st_size,status='ARCHIVE_ONLY_NOT_INSTALLED',entry_count=len(names),manifest_examples=m[:8]))
 locations=[str(p) for p in paths if p.is_file() and p.name in {'campaign.sqlite','pyproject.toml','prefect.yaml','prefect.yml','deployments.yaml','langgraph.json'}]
 save('DISCOVERY_RAW.json',dict(scan_roots=[str(PARENT)]+[str(p) for p in userconfigs],reparse_points_followed=False,file_count=len(paths),configuration_files=config_meta,mcp_configuration_records=servers,project_MCP_implementations=implementations,plugin_manifests=manifests,skills=skills,python_packages=packages,archives=archive,agent_instruction_paths=docs,relevant_project_metadata=locations))
 print(json.dumps(dict(files_considered=len(paths),MCP_configuration_records=len(servers),project_MCP_implementations=implementations,plugins=len(manifests),skill_definitions=len(skills),python_distributions=len(packages),config_sources=config_meta,MCP_names=[s['server_name'] for s in servers],plugin_names=[s['name'] for s in manifests],skill_names=[s['name'] for s in skills]),indent=2))
if __name__=='__main__':main()
