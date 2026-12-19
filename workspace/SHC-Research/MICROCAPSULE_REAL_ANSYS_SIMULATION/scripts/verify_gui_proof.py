"""Independent, read-only four-artifact and encoded-frame provenance checks.

Waits for the owned native GUI replay, closes only that session to release its
existing Prefect resource slot, then runs MATLAB video decoding in the same slot.
No solver iterations, field re-rendering or changes to historical evidence.
"""
import csv,datetime,hashlib,json,os,re,sys,time
from pathlib import Path
import numpy as np
from PIL import Image
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api')
os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback only')
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import fixed_resource_slot,matlab_batch,q,verify_baseline
OUT=BASE/'18_fluent_gui_replay/proof_20261110_01'
SESSION=BASE/'18_fluent_gui_replay/v20261110_02'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,d):p.write_text(json.dumps(d,indent=2,allow_nan=False),encoding='utf-8')
@flow(name='shc-native-gui-and-encoded-frame-proof',retries=0)
def run():
    OUT.mkdir(exist_ok=False);log=OUT/'matlab_logs';log.mkdir()
    state={'prefect_flow_id':str(get_run_context().flow_run.id),'status':'VERIFYING_STATIC_EVIDENCE','date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    save(OUT/'EXECUTION.json',state);verify_baseline()
    case=BASE/'08_fluent_cases/CFD01_L0_A07/final.cas.h5'
    transcript=BASE/'08_fluent_cases/CFD01_L0_A07/native.trn'
    manifest=BASE/'12_animation_videos/CFD01_L0_A07/native_frame_to_time.json'
    video=manifest.parent/'fluent_capsule_release_straight_NATIVE_DIAGNOSTIC.mp4'
    rows=json.loads(manifest.read_text());hist=json.loads((case.parent/'history.json').read_text())
    unique_fields=set();proof=[]
    for i,(r,h) in enumerate(zip(rows,hist,strict=True)):
        dat=BASE/r['source_data'];native=BASE/r['native_png'];labelled=BASE/r['frame']
        assert sha(dat)==r['source_data_sha256']==h['data_sha256']
        assert sha(native)==r['native_png_sha256']
        assert r['step']==h['step'] and r['physical_time_s']==h['physical_time_s']
        with np.load(BASE/h['npz']) as a:unique_fields.add(hashlib.sha256(a['alpha'].tobytes()).hexdigest())
        # Only text annotation rows may differ from the native Fluent PNG.
        a=np.asarray(Image.open(native).convert('RGB'));b=np.asarray(Image.open(labelled).convert('RGB'))
        assert a.shape==b.shape==(1080,1920,3)
        field_equal=bool(np.array_equal(a[115:985],b[115:985]))
        assert field_equal,'Native field pixels changed by annotation'
        proof.append({'video_frame_1based':i+1,'step':r['step'],'physical_time_s':r['physical_time_s'],
            'source_dat':r['source_data'],'source_dat_sha256':sha(dat),'native_png':r['native_png'],
            'native_png_sha256':sha(native),'encoded_source_png':r['frame'],'encoded_source_png_sha256':sha(labelled),
            'native_field_pixels_unchanged':field_equal})
    matches=[(float(t),int(s)) for t,s in re.findall(r'Flow time\s*=\s*([0-9.eE+\-]+)s,\s*time step\s*=\s*(\d+)',transcript.read_text(errors='replace'))]
    assert len(rows)==31 and len(unique_fields)==31 and len(matches)>=1200
    assert matches[-1][1]==1200 and abs(matches[-1][0]-30e-6)<1e-14
    with (OUT/'FRAME_TO_SOLUTION_PROOF.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=proof[0].keys());writer.writeheader();writer.writerows(proof)
    static={'case':str(case),'case_sha256':sha(case),'transcript':str(transcript),'transcript_sha256':sha(transcript),
        'transcript_time_step_records':len(matches),'last_transcript_time_s':matches[-1][0],
        'saved_dat_states':len(rows),'distinct_nonzero_times':len({r['physical_time_s'] for r in rows if r['physical_time_s']>0}),
        'distinct_vof_arrays':len(unique_fields),'video':str(video),'video_sha256':sha(video),
        'native_field_pixels_unchanged_in_all_labelled_pngs':True,'scope':'Artifact and traceability verification only'}
    save(OUT/'STATIC_PROOF.json',static)
    state['status']='WAITING_FOR_NATIVE_GUI_REPLAY';save(OUT/'EXECUTION.json',state)
    deadline=time.monotonic()+1800
    while time.monotonic()<deadline:
        s=json.loads((SESSION/'SESSION.json').read_text())
        complete={r['step'] for r in s['records']}=={r['step'] for r in hist}
        receipt=SESSION/'COMMAND_RECEIPT.json'
        if complete and receipt.exists() and json.loads(receipt.read_text())['status']=='COMPLETED':break
        if s['status']=='SESSION_ENDED_OR_FAILED':raise RuntimeError('GUI replay failed')
        time.sleep(2)
    else:raise TimeoutError('Native replay did not complete; evidence preserved')
    save(SESSION/'CLOSE.json',{'reason':'Completed native DAT replay; sequential MATLAB frame decoding follows'})
    deadline=time.monotonic()+120
    while time.monotonic()<deadline:
        s=json.loads((SESSION/'SESSION.json').read_text())
        if s.get('original_case_data_unchanged') and s['status']=='INSPECTION_SESSION_CLOSED':break
        time.sleep(1)
    else:raise TimeoutError('Owned GUI did not close; no MATLAB launch')
    save(OUT/'NATIVE_GUI_REPLAY_PROOF.json',{'session':str(SESSION),'prefect_id':s['prefect_flow_id'],
        'records':s['records'],'distinct_saved_states_read':len({r['step'] for r in s['records']}),
        'maximum_vof_readback_error':max(r['alpha_max_absolute_error'] for r in s['records']),
        'solver_iterations_requested':s['solver_iterations_requested'],'original_case_data_unchanged':s['original_case_data_unchanged']})
    state['status']='DECODING_VIDEO_FRAMES_IN_MATLAB';save(OUT/'EXECUTION.json',state)
    with fixed_resource_slot('heavy-solver.lock'):
        matlab_batch(f"addpath('{q(BASE/'13_matlab_validation')}');verifyNativeVideoFrames('{q(BASE)}','{q(OUT)}');",log)
    pixels=json.loads((OUT/'VIDEO_PIXEL_VERIFICATION.json').read_text());assert pixels['passed']
    state.update(status='FOUR_ARTIFACT_AND_NATIVE_GUI_TRACEABILITY_VERIFIED',video_pixel_verification=pixels,
        historical_baseline_files_unchanged=verify_baseline(),numerical_convergence='NOT_ESTABLISHED',physical_validation='NOT_ESTABLISHED')
    save(OUT/'EXECUTION.json',state)
    return state
if __name__=='__main__':run()
