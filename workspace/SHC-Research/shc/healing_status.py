"""Read-only projections of native recorded results and actual Prefect state."""
import json,urllib.request,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'simulation_capsule_healing/v20261109_01'
def read_record(path):
    try:return json.loads(path.read_text())
    except (OSError,ValueError):return None
def snapshot():
    if not (BASE/'input_manifest.json').is_file():return {'status':'NOT_STARTED','runs':[]}
    manifest=json.loads((BASE/'input_manifest.json').read_text());rows=[]
    for file in sorted((BASE/'fluent').glob('*/execution.json')):
        d=read_record(file)
        if not isinstance(d,dict) or not {'execution_id','inputs','started','status'}.issubset(d):
            rows.append({'run':file.parent.name,'native_record':'OBSERVATION_UNAVAILABLE','Prefect_state':'UNVERIFIED'});continue
        name=d['execution_id'];job=BASE/'logs'/f'{name}_prefect.json';prefect_id=None;prefect_state='UNVERIFIED'
        if job.is_file():
            prefect_id=json.loads(job.read_text())['flow_run_id']
            try:
                with urllib.request.urlopen('http://127.0.0.1:4200/api/flow_runs/'+prefect_id,timeout=2) as r:prefect_state=json.load(r).get('state',{}).get('type','UNVERIFIED')
            except Exception:prefect_state='UNAVAILABLE'
        comparison=file.parent/'comparison.json';checks=read_record(comparison) or {}
        rows.append({'run':name,'Prefect_ID':prefect_id,'Prefect_state':prefect_state,'native_record':d['status'],'record_age_s':round(max(0,time.time()-d['started']-d.get('elapsed_s',0)),1),'physical_time_s':d.get('time_s'),
          'completed_steps':d.get('steps_completed',0),'requested_steps':d['inputs']['steps'],'numerical_acceptance':checks.get('status','UNVERIFIED'),'liquid_balance_relative':checks.get('mass_balance_relative'),
          'warning':d.get('reason','Synthetic fixture; physical validation NOT ESTABLISHED')})
    stages=dict(manifest['statuses'])
    if any(r['Prefect_state']=='RUNNING' for r in rows):stages['capillary']='IN_PROGRESS: native recorded benchmark; numerical acceptance remains open'
    elif any(r['native_record'].startswith('EXECUTED') for r in rows):stages['capillary']='EXECUTED: inspect analytical, mesh and time acceptance before promotion'
    campaign={};available=sorted((BASE/'validation').glob('refinement_campaign_*.json'));cp=available[-1] if available else None
    if cp:
        saved=json.loads(cp.read_text());campaign={k:saved.get(k) for k in ['status','purpose','common_final_time_s','mesh_front_relative_change','dt_front_relative_change','reason']}
        job=BASE/'logs'/(cp.stem+'_prefect.json')
        if job.is_file():
            identifier=json.loads(job.read_text())['flow_run_id'];campaign['Prefect_ID']=identifier
            try:
                with urllib.request.urlopen('http://127.0.0.1:4200/api/flow_runs/'+identifier,timeout=2) as r:campaign['Prefect_state']=json.load(r).get('state',{}).get('type','UNVERIFIED')
            except Exception:campaign['Prefect_state']='UNAVAILABLE'
        if campaign.get('Prefect_state')=='RUNNING':stages['capillary']='IN_PROGRESS: actual Prefect refinement campaign; experimental validation remains open'
    post=read_record(BASE/'validation/postprocess_campaign_03.json') or {}
    return {'status':'RECORDED_EXECUTION','execution_id':manifest['execution_id'],'stages':stages,'runs':rows,'campaign':campaign,'postprocessing':{k:post.get(k) for k in ['status','Prefect_ID','video','reason']},'physical_validation':'NOT_ESTABLISHED'}
