"""Fixed MATLAB video postprocessing, separately guarded from numerical jobs."""
import os,sys,json,re,msvcrt,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Approved loopback Prefect API required; cloud/remote dispatch forbidden')
from prefect import flow
from workflows.evidence_research import matlab_batch,q
from shc.core import resources
import psutil
BASE=ROOT/'simulation_capsule_healing/v20261109_01'
@flow(name='shc-native-field-video-encode',retries=0)
def run(name):
    if not re.fullmatch('[a-z0-9_]{1,60}',name):raise ValueError('Invalid artifact ID')
    folder=BASE/'animations'/name
    if not (folder/'frame_manifest.json').is_file():raise ValueError('Native frame manifest required')
    # This is bounded encoding of existing PNG files, not a concurrent engineering
    # solve. Reserve a 10GiB headroom check; refuse another live MATLAB session.
    resources(ROOT,min_ram_gib=10,min_disk_gib=20)
    if any((p.info['name'] or '').lower()=='matlab.exe' for p in psutil.process_iter(['name'])):raise RuntimeError('Existing MATLAB session; encode later')
    lock=(ROOT/'logs/healing-video.lock').open('a+b');lock.write(b'0');lock.flush();lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    try:
        launch=BASE/'logs'/('encode_'+name);launch.mkdir(exist_ok=False)
        (launch/'purpose.json').write_text(json.dumps({'date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'purpose':'Bounded postprocessing only; no MATLAB numerical or ANSYS solver launch','available_ram_GiB':psutil.virtual_memory().available/1024**3},indent=2))
        matlab_batch(f"addpath('{q(BASE/'postprocessing')}');encodeActualFrames('{q(folder)}');",launch)
        return json.loads((folder/'mp4_verification.json').read_text())
    finally:
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1);lock.close()
if __name__=='__main__':run(sys.argv[1])
