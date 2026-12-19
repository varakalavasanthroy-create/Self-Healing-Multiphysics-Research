"""Controlled approved local-runtime restart; no engineering processes are touched."""
import json, msvcrt, os, psutil, time, urllib.request
from common import PRIVATE, save
from supervisor import main

def api(path,body=None):
    req=urllib.request.Request('http://127.0.0.1:11434'+path,
        data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=120) as r:return json.load(r)

def run():
    initial=api('/api/ps')
    for model in initial['models']:api('/api/generate',{'model':model['name'],'keep_alive':0})
    lock=(PRIVATE/'supervisor.lock').open('a+b');lock.seek(0)
    msvcrt.locking(lock.fileno(),msvcrt.LK_LOCK,1)
    stopped=[];directory=os.path.normcase('C:/Users/Admin/AppData/Local/Programs/Ollama')
    try:
        for wanted in ['ollama app.exe','ollama.exe']:
            for p in psutil.process_iter(['pid','name','exe','cmdline']):
                try:
                    if (p.info['name'] or '').lower()!=wanted:continue
                    if os.path.normcase(os.path.dirname(p.info['exe'] or ''))!=directory:continue
                    if wanted=='ollama.exe' and 'serve' not in (p.info['cmdline'] or []):continue
                    p.terminate();stopped.append({'pid':p.pid,'name':wanted})
                    try:p.wait(5)
                    except psutil.TimeoutExpired:raise RuntimeError('Ollama did not stop; no force kill attempted.')
                except psutil.NoSuchProcess:pass
    finally:
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1);lock.close()
    main()
    for _ in range(30):
        try:version=api('/api/version');break
        except Exception:time.sleep(1)
    else:raise RuntimeError('Ollama runtime did not recover')
    # No keep_alive is supplied: this verifies the supervised daemon's default unload policy.
    response=api('/api/chat',{'model':'shc-gemma4:16k','messages':[{'role':'user','content':'Reply SHC_OLLAMA_RESTART_OK only.'}],
        'stream':False,'think':False,'options':{'num_predict':40,'temperature':0}})
    unloaded=api('/api/ps')
    save('ollama-restart-test.json',{'stopped_only_approved_ollama_processes':stopped,'version':version,
        'response':response,'idle_models':unloaded,'default_unload_pass':unloaded['models']==[],
        'prefect_healthy':json.load(urllib.request.urlopen('http://127.0.0.1:4200/api/health',timeout=5))})
    print('Ollama restarted through supervisor; default demand-unload:',not unloaded['models'])

if __name__=='__main__':run()
