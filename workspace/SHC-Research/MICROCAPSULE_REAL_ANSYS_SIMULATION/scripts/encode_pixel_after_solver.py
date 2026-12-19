"""Wait for the owned engineering job, then encode existing diagnostic pixels.
Never retry or restart a simulation. A failed numerical diagnostic is preserved.
"""
import os,sys,json,time,hashlib,datetime,urllib.request
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback only')
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import fixed_resource_slot,matlab_batch,q,verify_baseline
@flow(name='shc-native-pixel-movie-after-owned-solver',retries=0)
def run():
    folder=BASE/'12_animation_videos/native_pixel_diagnostic_v1';receipt=folder/'ENCODING_STATUS.json'
    if receipt.exists():raise FileExistsError('Do not resubmit an existing encoding request')
    state={'prefect_id':str(get_run_context().flow_run.id),'source_case':'CFD01_L0_A07',
      'status':'WAITING_FOR_CURRENT_NUMERICAL_JOB','date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'simulation_jobs_submitted':0,'original_resolution_gate':'FAILED','numerical_prediction_accepted':False}
    def save():receipt.write_text(json.dumps(state,indent=2))
    save()
    try:
        rows=json.loads((folder/'FRAME_TO_DAT.json').read_text());h=json.loads((BASE/'08_fluent_cases/CFD01_L0_A07/history.json').read_text());unique=set()
        for row,r in zip(rows,h,strict=True):
            assert hashlib.sha256((BASE/row['dat']).read_bytes()).hexdigest()==row['dat_sha256']
            assert hashlib.sha256((BASE/row['native_png']).read_bytes()).hexdigest()==row['native_png_sha256']
            with np.load(BASE/r['npz']) as a:unique.add(hashlib.sha256(a['alpha'].tobytes()).hexdigest())
        assert len(unique)==31
        deadline=time.monotonic()+7500
        while time.monotonic()<deadline:
            with urllib.request.urlopen('http://127.0.0.1:4200/api/flow_runs/d474552b-fb2e-44c7-8c3a-2a255185bc13',timeout=10) as r:d=json.load(r)
            if d['state']['type'] in ['COMPLETED','FAILED','CRASHED','CANCELLED']:
                state['watched_numerical_job_terminal_state']=d['state']['type'];break
            time.sleep(10)
        else:raise TimeoutError('Numerical job still active; no parallel MATLAB launch')
        state['status']='ENCODING_EXISTING_DIAGNOSTIC_PIXELS';save();logs=BASE/'17_execution_logs/NATIVE_PIXEL_ENCODING_01';logs.mkdir(exist_ok=False)
        with fixed_resource_slot('heavy-solver.lock'):
            verify_baseline();matlab_batch(f"addpath('{q(BASE/'13_matlab_validation')}');encodePixelReplay('{q(BASE)}');",logs)
        result=json.loads((folder/'VIDEO_VERIFICATION.json').read_text());assert result['encoding_passed']
        state.update(status='COMPLETED_DIAGNOSTIC_VIDEO_ONLY',video=result['video'],baseline_files_unchanged=verify_baseline());save();return state
    except Exception as e:state.update(status='FAILED',reason=str(e)[:700]);save();raise
if __name__=='__main__':run()
