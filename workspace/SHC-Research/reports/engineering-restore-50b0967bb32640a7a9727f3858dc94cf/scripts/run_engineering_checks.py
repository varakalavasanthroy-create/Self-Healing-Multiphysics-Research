"""Fresh current-source MATLAB comparison/regression in an immutable execution folder."""
import argparse
import hashlib
import json
import msvcrt
from pathlib import Path
import shutil
import subprocess
import uuid
import psutil

ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'research/engineering/v20261106_01'

def main(regression=True):
    if psutil.virtual_memory().available < 8*1024**3:raise RuntimeError('8 GiB reserve unavailable')
    frozen=json.loads((PACKAGE/'BASELINE_MANIFEST.json').read_text())['files']
    def check():
        if any(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=v for p,v in frozen.items()):raise RuntimeError('Baseline preservation failed')
    check()
    output=PACKAGE/'analytical_checks'/('exec_'+uuid.uuid4().hex[:10]);output.mkdir(parents=True,exist_ok=False)
    lock=(ROOT/'logs/analytical-import.lock').open('a+b');lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0)
    try:
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        def q(p):return str(p).replace('\\','/').replace("'","''")
        expression=f"addpath('{q(PACKAGE)}');runEngineeringChecks('{q(ROOT)}','{q(PACKAGE)}','{q(output)}',{str(regression).lower()});"
        with (output/'matlab.log').open('wb') as log:
            proc=subprocess.run([shutil.which('matlab'),'-wait','-singleCompThread','-batch',expression],cwd=output,
                stdout=log,stderr=subprocess.STDOUT,timeout=1800,creationflags=subprocess.CREATE_NO_WINDOW)
        (output/'launcher.json').write_text(json.dumps(dict(exit_code=proc.returncode,regression=regression),indent=2))
        check()
        if proc.returncode:raise RuntimeError('MATLAB failed: '+str(output))
    finally:
        try:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
        except OSError:pass
        lock.close();print(output)
    return output

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--comparison-only',action='store_true');args=p.parse_args();main(not args.comparison_only)
