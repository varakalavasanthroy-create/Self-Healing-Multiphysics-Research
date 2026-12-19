import json,subprocess,shutil,os,urllib.request,psutil
from pathlib import Path
from discover import *
def git(*args):
 q=subprocess.run(['git','--no-optional-locks','-c','core.fsmonitor=false','-C',str(ROOT),*args],capture_output=True,text=True)
 return dict(command=['git','--no-optional-locks','-c','core.fsmonitor=false','-C',str(ROOT),*args],returncode=q.returncode,stdout=redact(q.stdout),stderr=q.stderr[:400])
def main():
    data={name:git(*args) for name,args in {'branch':['branch','--show-current'],'status':['status','--porcelain=v1','--untracked-files=no'],'HEAD':['rev-parse','--verify','HEAD'],'remotes':['config','--get-regexp',r'^remote\..*\.url$'],'tracked':['ls-files'],'attributes':['ls-files','.gitattributes','*/.gitattributes']}.items()}
    # Do not put potentially credential-bearing remote URLs in output.
    remote=data['remotes'];remote['remote_count']=len(remote['stdout'].splitlines());remote['stdout']='[Remote URLs withheld; no remote changed]' if remote['stdout'] else ''
    save('GIT_READONLY_AUDIT.json',data)
    listeners=[]
    for c in psutil.net_connections(kind='tcp'):
        if c.status=='LISTEN' and c.laddr.port in {4200,5678,11434,8787}:listeners.append(dict(address=c.laddr.ip,port=c.laddr.port,pid=c.pid))
    matches=[]
    for p in psutil.process_iter(['pid','name']):
        if any(x in (p.info['name'] or '').lower() for x in ['matlab','ansys','fluent','ollama','openclaw','netbird']):matches.append(p.info)
    health={}
    for name,url in [('Prefect','http://127.0.0.1:4200/api/health')]:
        try:
            with urllib.request.urlopen(url,timeout=3) as r:health[name]=dict(status=r.status,body=r.read(100).decode(),url=url)
        except Exception as e:health[name]=dict(status='UNAVAILABLE',error_type=type(e).__name__)
    envpresence={k:bool(os.environ.get(k)) for k in ['PREFECT_API_AUTH_STRING','PREFECT_API_KEY']}
    save('LOCAL_SERVICE_READONLY_AUDIT.json',dict(listeners=listeners,process_names_only=matches,health=health,authentication_environment_presence_only=envpresence,settings_changed=False,secret_values_collected=False))
    # Size discovery is bounded to the relevant project, with environments/private caches excluded.
    large=[];risk_paths=[]
    for p in walk(ROOT,12):
        if 'restore-' in str(p) or 'private' in p.parts:continue
        if p.stat().st_size>=50*1024**2:large.append(dict(path=p.relative_to(ROOT).as_posix(),size=p.stat().st_size,suffix=p.suffix))
        if p.name in {'.env','credentials.json','token.json','auth.json'} or p.suffix=='.dpapi':risk_paths.append(p.relative_to(ROOT).as_posix())
    save('SOURCE_CONTROL_SIZE_AND_RISK_AUDIT.json',dict(large_file_count=len(large),largest_files=sorted(large,key=lambda r:r['size'],reverse=True)[:30],potential_secret_file_paths_only=risk_paths,secret_file_contents_read=False,ignore_file_sha256=sha(ROOT/'.gitignore'),scan_limit='Project only; no environments/reparse points/private trees/restore backups'))
    print(json.dumps(dict(branch=data['branch']['stdout'].strip(),HEAD_exists=data['HEAD']['returncode']==0,tracked_files=len(data['tracked']['stdout'].splitlines()),remote_count=remote['remote_count'],tracked_worktree_changes=len(data['status']['stdout'].splitlines()),large_files=len(large),local_listeners=listeners,credential_values_collected=False)))
if __name__=='__main__':main()
