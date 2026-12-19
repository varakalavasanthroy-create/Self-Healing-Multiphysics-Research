"""One bounded Scheduled Task tick. Start missing owned services; never kill simulations."""
import datetime, json, msvcrt, os, socket, subprocess, sys, urllib.request
from common import BASE, PRIVATE, ROOT, save
import psutil

def healthy(url):
    try:
        with urllib.request.urlopen(url,timeout=4) as r:return r.status==200
    except Exception:return False

def occupied(port):
    with socket.socket() as s:
        return s.connect_ex(('127.0.0.1',port))==0

def main():
    lock=(PRIVATE/'supervisor.lock').open('a+b');lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0)
    try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    except OSError:lock.close();return
    try:
        processes=[]
        for p in psutil.process_iter(['pid','cmdline']):
            try:processes.append((p.pid,p.info['cmdline'] or []))
            except psutil.Error:continue
        def owns(marker):return any(any(marker.lower() in a.lower() for a in args) for _,args in processes)
        actions=[]
        def start(name,args,env=None):
            stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
            with (PRIVATE/f'{name}-{stamp}.log').open('ab') as out:
                p=subprocess.Popen(args,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=out,creationflags=subprocess.CREATE_NO_WINDOW)
            actions.append({'service':name,'pid':p.pid})
        # Ollama is available continuously; its models remain demand loaded.
        if not healthy('http://127.0.0.1:11434/api/tags') and not occupied(11434):
            if not any('serve' in a and any(x.lower().endswith('ollama.exe') for x in a) for _,a in processes):
                env=os.environ.copy();env.update(OLLAMA_HOST='127.0.0.1:11434',OLLAMA_KEEP_ALIVE='0',OLLAMA_CONTEXT_LENGTH='16384',OLLAMA_NUM_PARALLEL='1',OLLAMA_MAX_LOADED_MODELS='1',OLLAMA_NO_CLOUD='1')
                start('ollama',[str(os.environ.get('LOCALAPPDATA','C:/Users/Admin/AppData/Local'))+'/Programs/Ollama/ollama.exe','serve'],env)
        if not healthy('http://127.0.0.1:20128/api/monitoring/health') and not occupied(20128):
            if not owns(str(BASE/'vendor/omniroute-main/.next/standalone/server.js')):
                start('router-launcher',[sys.executable,str(BASE/'scripts/launch_router.py')])
        if not healthy('http://127.0.0.1:20130/health') and not occupied(20130):
            if not owns(str(BASE/'scripts/monitor.py')):
                start('ai-monitor',[sys.executable,str(BASE/'scripts/monitor.py')])
        # The packaged OpenClaw installation owns its gateway lifecycle. Reuse its
        # existing recovery task only if its session host is absent.
        names={p.info['name'].lower() for p in psutil.process_iter(['name']) if p.info['name']}
        if 'openclaw-session-host.exe' not in names:
            task='OpenClaw Gateway OpenClawFoundation.OpenClawGateway_rfcbke2p71se2 S-1-5-21-627035054-1549562132-3777703618-1001'
            result=subprocess.run(['schtasks.exe','/Run','/TN',task],capture_output=True,timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW)
            actions.append({'service':'existing-openclaw-recovery-task','exit_code':result.returncode})
        # Existing Prefect watchdog stays independent; existing n8n task owns its restart loop.
        save('supervisor-status.json',{'observed_at':datetime.datetime.now().astimezone().isoformat(),'actions':actions,
            'login_required':True,'unattended_boot_tested':False,'hung_process_policy':'report only; never terminate an in-flight operation'})
    finally:
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1);lock.close()

if __name__=='__main__':main()
