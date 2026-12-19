import json
import msvcrt
from pathlib import Path
import shutil
import subprocess
import uuid
import psutil

PACKAGE=Path(__file__).resolve().parents[1];ROOT=PACKAGE.parents[2]
if psutil.virtual_memory().available<8*1024**3:raise RuntimeError('8GiB reserve unavailable')
out=PACKAGE/'reports'/('matlab_literature_'+uuid.uuid4().hex[:8]);out.mkdir()
lock=(ROOT/'logs/analytical-import.lock').open('a+b');lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0)
def q(p):return str(p).replace('\\','/').replace("'","''")
try:
    msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    expr=f"addpath('{q(PACKAGE/'scripts')}');runLiteratureImages('{q(PACKAGE)}','{q(out)}');"
    with (out/'matlab.log').open('wb') as log:
        result=subprocess.run([shutil.which('matlab'),'-wait','-singleCompThread','-batch',expr],cwd=out,stdout=log,stderr=subprocess.STDOUT,timeout=600,creationflags=subprocess.CREATE_NO_WINDOW)
    (out/'launcher.json').write_text(json.dumps(dict(exit_code=result.returncode),indent=2))
    if result.returncode:raise RuntimeError('MATLAB failed: '+str(out))
finally:
    try:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
    except OSError:pass
    lock.close();print(out)
