"""Isolated desktop execution of MATLAB phases 1-18; never grants physical validation."""
import datetime
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid
import psutil

ROOT=Path(__file__).resolve().parents[1]


def main():
    executable=shutil.which('matlab')
    if not executable:raise RuntimeError('MATLAB unavailable')
    if psutil.virtual_memory().available<8*1024**3 or shutil.disk_usage(ROOT).free<20*1024**3:
        raise RuntimeError('Need 8 GiB free RAM and 20 GiB free disk')
    for marker in (ROOT/'results/matlab18').glob('*/state.json'):
        record=json.loads(marker.read_text())
        if record['status'] in ('RUNNING','AWAITING_REVIEW_TIMEOUT'):
            raise RuntimeError('An earlier run needs reconciliation before another attempt: '+str(marker))
    lock=(ROOT/'logs/analytical-import.lock').open('a+b')
    lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0)
    try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    except OSError:
        lock.close();raise RuntimeError('Another analytical job owns the local execution lock')
    output=ROOT/'results/matlab18'/str(uuid.uuid4());output.mkdir(parents=True)
    state=dict(run_id=output.name,status='RUNNING',started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
               scientific_validation='NOT_ESTABLISHED',operation='18-software-phases',pid=os.getpid())

    def persist():
        temp=output/'state.tmp';temp.write_text(json.dumps(state,indent=2));temp.replace(output/'state.json')

    def quote(path):return str(path).replace('\\','/').replace("'","''")

    try:
        persist()
        source=ROOT/'models/analytical-v1/engineering_enhancement'
        snapshot=output/'source_snapshot/engineering_enhancement'
        shutil.copytree(source,snapshot,ignore=shutil.ignore_patterns('__pycache__','results','execution','executions','generated_examples'))
        sources=list(source.rglob('*.m'))+list((ROOT/'matlab').rglob('*.m'))+list(snapshot.rglob('*.m'))
        sources += [Path(__file__),ROOT/'shc/phase18_results.py']
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
        (output/'source_hashes.json').write_text(json.dumps(hashes,indent=2))
        expression=f"addpath('{quote(ROOT/'matlab')}'); runDesktop18Phases('{quote(ROOT)}','{quote(output)}','{quote(snapshot)}');"
        env=os.environ.copy();env['OMP_NUM_THREADS']='1';env['MKL_NUM_THREADS']='1'
        with (output/'matlab.log').open('wb') as log:
            process=subprocess.Popen([executable,'-wait','-singleCompThread','-batch',expression],cwd=output,env=env,
                stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
            state['matlab_launcher_pid']=process.pid;persist()
            try:code=process.wait(timeout=3600)
            except subprocess.TimeoutExpired:
                state['status']='AWAITING_REVIEW_TIMEOUT';raise
        state['exit_code']=code
        if code:raise RuntimeError('MATLAB failed; inspect '+str(output/'matlab.log'))
        report=json.loads((output/'phase18_report.json').read_text())
        if report['status']!='ALL_18_SOFTWARE_PHASES_EXECUTED' or len(report['phases'])!=18:
            raise RuntimeError('Not all 18 software phases executed')
        sys.path.insert(0,str(ROOT))
        from shc.phase18_results import validate
        validate(output)
        if any(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=digest for p,digest in hashes.items()):
            raise RuntimeError('Source preservation failed')
        state['source_preservation']=True;state['status']='COMPLETED'
    except Exception as error:
        if state['status']!='AWAITING_REVIEW_TIMEOUT':state['status']='FAILED'
        state['error_type']=type(error).__name__
        raise
    finally:
        state['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();persist()
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1);lock.close()
        print(json.dumps(dict(output=str(output),**state),indent=2))
    return output


if __name__=='__main__':main()
