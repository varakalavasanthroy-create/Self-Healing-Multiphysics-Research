"""Approved deterministic postprocessing dependency, no LLM and no solver launch.

Waits for the actual current Prefect campaign. It does NOT run the untested
finite adapter, invent rupture data, or authorize a target material law.
"""
import os,sys,json,time,urllib.request,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'scripts'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
from prefect import flow
from prefect.context import get_run_context
from shc.healing_gates import finite_fixture_admission
from shc.phone_jobs import PhoneLedger
from workflows.evidence_research import verify_baseline
BASE=ROOT/'simulation_capsule_healing/v20261109_01';ID='e57b011e-6e18-4ae5-8401-6a25a6a5bcbb'
def notify(key,message):
    cfg=json.loads((ROOT/'deployment/phone_research/v20261108_01/config.json').read_text())
    PhoneLedger(ROOT/'deployment/phone_research/v20261108_01/private/phone.sqlite',cfg).enqueue(None,key,message)
@flow(name='shc-capillary-verified-results-render-and-backup',retries=0,persist_result=True)
def run():
    target=BASE/'validation/postprocess_campaign_03.json'
    with target.open('x') as f:json.dump({'status':'RESERVED'},f)
    state={'execution_id':'capsule_healing_20261109_01','date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'Prefect_ID':str(get_run_context().flow_run.id),'upstream_prefect_id':ID,'status':'WAITING_FOR_NUMERICAL_CAMPAIGN','solver_iterations_requested':0,'physical_validation':'NOT_ESTABLISHED'}
    def save():
        tmp=target.with_suffix('.tmp');tmp.write_text(json.dumps(state,indent=2));tmp.replace(target)
    save();deadline=time.monotonic()+48*3600
    try:
        while time.monotonic()<deadline:
            with urllib.request.urlopen('http://127.0.0.1:4200/api/flow_runs/'+ID,timeout=10) as response:status=json.load(response)['state']['type']
            if status=='COMPLETED':break
            if status not in {'RUNNING','PENDING','SCHEDULED'}:raise RuntimeError('Upstream numerical campaign ended '+status)
            time.sleep(30)
        else:raise TimeoutError('Upstream48h wait limit reached; no native operation replayed')
        report=json.loads((BASE/'validation/refinement_campaign_03.json').read_text());finite_fixture_admission(report,status);verify_baseline()
        state['numerical_gate']='VERIFIED_NUMERICALLY_SYNTHETIC_CAPILLARY';state['status']='RENDERING_ACTUAL_FINE_FIELDS';save()
        from render_healing_fields import render
        folder=Path(render('time_fine_03'))
        # Encoding uses an installed MATLAB license but performs only PNG->MP4.
        import psutil
        until=time.monotonic()+300;stable=0
        while time.monotonic()<until:
            stable=stable+1 if psutil.virtual_memory().available>=10*1024**3 else 0
            if stable>=3:break
            time.sleep(3)
        if stable<3:raise RuntimeError('Numerics verified, video encoding lacks10GiB headroom')
        from encode_healing_video import run as encode
        encoded=encode(folder.name)
        state.update(status='EXECUTED_NUMERICAL_BENCHMARK_MEDIA',video=str(folder/'computed_capillary.mp4'),gif=str(folder/'preview.gif'),encoding_verification=encoded,remaining={'fracture':'BLOCKED target shell/interface calibration','finite_release':'PROPOSED adapter; native setup qualification not yet executed','curing':'BLOCKED approved catalyst and kinetics','recovery':'BLOCKED compatible healed-region data'})
        save()
        notify('capsule-healing:capillary-refinement-complete:'+ID,'Capillary mesh/time verification completed under synthetic fixture assumptions. Finest actual Fluent fields rendered to MP4/GIF in '+folder.name+'. This is numerical verification, NOT experimental PMMA/DCPD validation. Capsule rupture, target curing and mechanical recovery remain blocked. No public result link was created.')
        from backup_healing_packet import run as backup
        backup();state['backup_completed']=True;save();return state
    except Exception as e:
        state.update(status='FAILED_OR_BLOCKED_POSTPROCESSING',error_type=type(e).__name__,reason=str(e)[:1000]);save()
        notify('capsule-healing:capillary-postprocessing-failed:'+ID,'Capillary follow-on workflow stopped: '+type(e).__name__+'. '+str(e)[:450]+' Existing results remain saved; no solver replay or capsule/fracture/cure calculation was started. Check the private desktop dashboard and execution reports.')
        raise
if __name__=='__main__':run()
