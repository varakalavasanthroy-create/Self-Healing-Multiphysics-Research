"""Supervise missing project processes; never terminate live applications."""
import json,os,socket,subprocess,sys,urllib.request,datetime,msvcrt
from pathlib import Path
import psutil
ROOT=Path(__file__).resolve().parents[1]

def main():
    lock=(ROOT/'logs/watchdog.lock').open('a+b')
    lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0)
    try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    except OSError:return
    try:
        env=os.environ.copy();env.update(PREFECT_HOME=str(ROOT/'.prefect'),PREFECT_API_URL='http://127.0.0.1:4200/api',PREFECT_SERVER_ANALYTICS_ENABLED='false')
        server=[];worker=[];phone=[];dashboard=[];architecture=[]
        for p in psutil.process_iter(['pid','cmdline','cwd']):
            try:
                args=p.info['cmdline'] or []; cmd=' '.join(args)
                owned=str(ROOT).lower() in cmd.lower() or (p.info['cwd'] and Path(p.info['cwd']).resolve()==ROOT)
                if not owned:continue
                if 'server' in args and 'start' in args:server.append(p.pid)
                if any(a.replace('\\','/').endswith('scripts/serve.py') for a in args):worker.append(p.pid)
                if any(a.replace('\\','/').endswith('scripts/phone_service.py') for a in args):phone.append(p.pid)
                if any(a.replace('\\','/').endswith('scripts/phone_dashboard.py') for a in args):dashboard.append(p.pid)
                if any(a.replace('\\','/').endswith('scripts/serve_architecture.py') for a in args):architecture.append(p.pid)
            except (psutil.Error,OSError):continue
        try:
            with urllib.request.urlopen(env['PREFECT_API_URL']+'/health',timeout=5) as r:healthy=json.load(r) is True
        except Exception:healthy=False
        actions=[]
        def start(name,args):
            stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
            with (ROOT/f'logs/{name}-{stamp}.log').open('ab') as out:
                p=subprocess.Popen(args,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=out,creationflags=subprocess.CREATE_NO_WINDOW)
            actions.append({'started':name,'pid':p.pid})
        if not healthy and not server:
            # An occupied port may belong to another service: never interfere.
            with socket.socket() as probe:
                if probe.connect_ex(('127.0.0.1',4200))!=0:
                    start('prefect-server',[str(ROOT/'.venv/Scripts/prefect.exe'),'server','start','--host','127.0.0.1','--port','4200'])
        if healthy and not worker:
            start('prefect-worker',[str(ROOT/'.venv/Scripts/python.exe'),'-u',str(ROOT/'scripts/serve.py')])
        arch=ROOT/'research/architecture_f/v20261108_01'
        enabled=arch/'private/runtime.json'
        if healthy and not architecture and enabled.is_file():
            settings=json.loads(enabled.read_text(encoding='utf-8'))
            if settings.get('enabled') is True and (ROOT/'.venv-coordinator/Scripts/python.exe').is_file():
                start('prefect-architecture',[str(ROOT/'.venv/Scripts/python.exe'),'-u',str(ROOT/'scripts/serve_architecture.py')])
        monitor_python=ROOT/'.venv-monitor/Scripts/python.exe'
        if monitor_python.is_file() and (ROOT/'deployment/phone_research/v20261108_01/config.json').is_file():
            for role,pids,port,command in [
                ('phone-monitor',phone,20131,[str(monitor_python),'-u',str(ROOT/'scripts/phone_service.py')]),
                ('research-streamlit',dashboard,8501,[str(monitor_python),'-m','streamlit','run',str(ROOT/'scripts/phone_dashboard.py'),
                    '--server.address','127.0.0.1','--server.port','8501','--server.headless','true',
                    '--server.maxUploadSize','100','--browser.gatherUsageStats','false',
                    '--server.fileWatcherType','none'])]:
                if not pids:
                    with socket.socket() as probe:
                        if probe.connect_ex(('127.0.0.1',port))!=0:start(role,command)
        record={'time':datetime.datetime.now().astimezone().isoformat(),'apiHealthy':healthy,'serverPids':server,'workerPids':worker,
                'phoneMonitorPids':phone,'streamlitPids':dashboard,'architectureRunnerPids':architecture,'actions':actions}
        temp=ROOT/'reports/watchdog.tmp';temp.write_text(json.dumps(record,indent=2));temp.replace(ROOT/'reports/watchdog.json')
        # Monitoring failure must not prevent supervision of missing processes.
        try:
            from metrics_snapshot import collect
            metrics=ROOT/'reports/metrics.tmp';metrics.write_text(json.dumps(collect(),indent=2));metrics.replace(ROOT/'reports/metrics.json')
        except Exception as exc:
            record['metrics_error_type']=type(exc).__name__
            temp.write_text(json.dumps(record,indent=2));temp.replace(ROOT/'reports/watchdog.json')
    finally:
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1);lock.close()

if __name__=='__main__':main()
