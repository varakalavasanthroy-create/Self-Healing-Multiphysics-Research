from common import *
import psutil,subprocess,datetime
def solve(folder):
    import msvcrt
    with (ROOT/'logs/heavy-solver.lock').open('a+b') as lock:
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try:
            heavy=[p.info for p in psutil.process_iter(['pid','name']) if any(s in (p.info['name'] or '').lower() for s in ['ansys','fluent','matlab'])]
            if heavy:raise RuntimeError('BLOCKED_EXISTING_PROCESS:'+str(heavy))
            if psutil.virtual_memory().available<8*1024**3:raise RuntimeError('BLOCKED_RAM')
            cmd=['C:/Program Files/ANSYS Inc/v261/ansys/bin/winx64/ANSYS261.exe','-b','-smp','-np','2','-m','1024','-j','crack','-i','crack.inp','-o','solver.out']
            state=dict(command=cmd,cwd=str(folder),input_sha256=sha(folder/'crack.inp'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
            with (folder/'launcher.log').open('xb') as f:
                p=subprocess.Popen(cmd,cwd=folder,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW);state['pid']=p.pid;save(folder/'execution.json',state)
                try:rc=p.wait(timeout=180)
                except subprocess.TimeoutExpired:state['status']='DEADLINE_NO_PROCESS_TERMINATED';save(folder/'execution.json',state);raise
            text=(folder/'crack.err').read_text(errors='replace') if (folder/'crack.err').exists() else ''
            state.update(exit_code=rc,errors=text.count('*** ERROR ***'),warnings=text.count('*** WARNING ***'),status='SOLVED_NOT_QUALIFIED')
            save(folder/'execution.json',state)
            if rc or state['errors']:raise RuntimeError('NATIVE_FAILURE_STOP_EXPANSION')
        finally:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
