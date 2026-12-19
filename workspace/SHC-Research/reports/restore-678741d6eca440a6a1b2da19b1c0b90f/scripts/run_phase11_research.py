"""Execute only versioned Phase11 preparation/inference checks on this desktop."""
import datetime
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import shutil
import subprocess
import uuid
import psutil

ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'research/phase11/v20261106_desktop_02'


def main():
    if psutil.virtual_memory().available<8*1024**3:raise RuntimeError('Insufficient free memory reserve')
    exe=shutil.which('matlab')
    if not exe:raise RuntimeError('MATLAB unavailable; historical R2025a evidence is not new execution')
    lock=(ROOT/'logs/analytical-import.lock').open('a+b');lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0)
    try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    except OSError:lock.close();raise RuntimeError('Another analytical run is active')
    output=PACKAGE/'executions'/('exec_'+str(uuid.uuid4()));output.mkdir(parents=True)
    context=json.loads((PACKAGE/'RUN_CONTEXT.json').read_text())
    state=dict(status='RUNNING',execution_id=context['execution_id'],started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
               input_configuration=context['input_configuration'],target_calibration='OPEN',phase12_entry=False)
    try:
        frozen=json.loads((PACKAGE/'BASELINE_MANIFEST.json').read_text())['files']
        if any(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=digest for p,digest in frozen.items()):
            raise ValueError('Baseline changed before execution')
        def q(path):return str(path).replace('\\','/').replace("'","''")
        expression=f"addpath('{q(PACKAGE)}'); runPhase11Research('{q(ROOT)}','{q(PACKAGE)}','{q(output)}');"
        with (output/'matlab.log').open('wb') as log:
            proc=subprocess.Popen([exe,'-wait','-singleCompThread','-batch',expression],cwd=output,
                stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
            state['matlab_launcher_pid']=proc.pid
            (output/'state.json').write_text(json.dumps(state,indent=2))
            try:code=proc.wait(timeout=1800)
            except subprocess.TimeoutExpired:
                state['status']='AWAITING_REVIEW_TIMEOUT';raise
        state['exit_code']=code
        if code:raise RuntimeError('Phase11 MATLAB check failed; inspect '+str(output))
        if any(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=digest for p,digest in frozen.items()):
            raise ValueError('Baseline preservation failed')
        state['status']='COMPLETED_PREPARATION_ONLY';state['baseline_preservation']=True
    except Exception as error:
        if state['status']!='AWAITING_REVIEW_TIMEOUT':state['status']='FAILED'
        state['error_type']=type(error).__name__;raise
    finally:
        state['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
        (output/'state.json').write_text(json.dumps(state,indent=2))
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1);lock.close()
        print(json.dumps(dict(output=str(output),**state),indent=2))
    return output


if __name__=='__main__':main()
