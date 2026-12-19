"""Verified observations for local UI/Telegram; ports/processes are not job states."""
from __future__ import annotations
import datetime as dt
import json
from pathlib import Path
import shutil
import urllib.request
import urllib.error
from uuid import UUID
import psutil

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'deployment/phone_research/v20261108_01'
API='http://127.0.0.1:4200/api'


def utc():return dt.datetime.now(dt.timezone.utc).isoformat()


def api(path,body=None,method=None,timeout=5):
    if not path.startswith('/') or '..' in path:raise ValueError('Fixed Prefect API path required')
    req=urllib.request.Request(API+path,data=None if body is None else json.dumps(body,allow_nan=False).encode(),
                              headers={'Content-Type':'application/json'},method=method)
    with urllib.request.urlopen(req,timeout=timeout) as r:return json.load(r)


def age_seconds(timestamp,now=None):
    if not timestamp:return None
    try:
        t=dt.datetime.fromisoformat(timestamp.replace('Z','+00:00'))
        value=((now or dt.datetime.now(dt.timezone.utc))-t).total_seconds()
        return value if value>=-5 else None
    except (ValueError,TypeError):return None


def worker_state(deployments,now=None):
    relevant=[d for d in deployments if d.get('name') in {'evidence-first-elastic-baseline','phone-health-verification','synthetic-verification','reference-scientific-review'}]
    rows=[]
    for d in relevant:
        age=age_seconds(d.get('last_polled'),now)
        ready=d.get('status')=='READY' and age is not None and age<=60
        rows.append({'name':d['name'],'status':'READY_VERIFIED' if ready else 'STALE_OR_STOPPED',
            'evidence':'Prefect deployment poll timestamp and API readiness','last_polled':d.get('last_polled'),'age_seconds':age})
    return {'status':'READY_VERIFIED' if rows and all(r['status']=='READY_VERIFIED' for r in rows) else 'STALE_OR_STOPPED',
            'deployments':rows,'scope':'Existing Prefect serve runner; no work-pool worker is invented'}


def owned_runner_pids():
    expected=str(ROOT/'scripts/serve.py').replace('\\','/').casefold();ids=[]
    for process in psutil.process_iter(['cmdline','cwd']):
        try:
            if any(a.replace('\\','/').casefold()==expected for a in (process.info['cmdline'] or [])) and process.info['cwd'] and Path(process.info['cwd']).resolve()==ROOT:
                ids.append(process.pid)
        except (psutil.Error,OSError):pass
    return ids


def service(url,expected=None):
    try:
        with urllib.request.urlopen(url,timeout=3) as r:
            data=json.load(r)
            ok=r.status==200 and (expected(data) if expected else isinstance(data,dict))
        return {'status':'HEALTHY' if ok else 'INVALID_RESPONSE','observed_at':utc()}
    except Exception as e:return {'status':'UNREACHABLE','error_category':type(e).__name__,'observed_at':utc()}


def job(job_id):
    UUID(job_id)
    r=api('/flow_runs/'+job_id)
    tasks=api('/task_runs/filter',{'task_runs':{'flow_run_id':{'any_':[job_id]}}})
    return {'job_id':r['id'],'name':r.get('name'),'state':r.get('state_type'),
        'state_name':r.get('state_name'),'state_timestamp':r.get('state',{}).get('timestamp'),
        'start_time':r.get('start_time'),'end_time':r.get('end_time'),
        'deployment_id':r.get('deployment_id'),
        'stages':[{'name':t['name'],'state':t.get('state_type'),'start_time':t.get('start_time'),'end_time':t.get('end_time')} for t in tasks],
        'simulation_state':'Derived from Prefect run/task evidence; process presence is never a completion or running proof'}


def collect():
    services={'ollama':service('http://127.0.0.1:11434/api/tags',lambda d:isinstance(d.get('models'),list)),
        'prefect_server':service(API+'/health',lambda d:d is True),
        'n8n':service('http://127.0.0.1:5678/healthz',lambda d:d.get('status')=='ok'),
        'grafana':service('http://127.0.0.1:3000/api/health',lambda d:d.get('database')=='ok')}
    try:workers=worker_state(api('/deployments/filter',{}))
    except Exception as e:workers={'status':'UNKNOWN','error_category':type(e).__name__,'deployments':[]}
    workers['owned_local_runner_pids']=owned_runner_pids()
    if workers['status']!='UNKNOWN' and not workers['owned_local_runner_pids']:
        workers['status']='STOPPED_VERIFIED_LOCAL'
        workers['evidence']='Expected local serving process absent; API poll timestamp retained for grace-period visibility'
    cached=BASE/'private/openclaw-health.json'
    if cached.exists():
        try:
            oc=json.loads(cached.read_text());age=age_seconds(oc.get('observed_at'))
            if age is None or age>90:oc={'status':'STALE','observed_at':oc.get('observed_at')}
        except Exception:oc={'status':'UNKNOWN'}
    else:oc={'status':'NOT_YET_OBSERVED'}
    services['openclaw']=oc
    active=[];matlab_stages=[];ansys_stages=[]
    try:
        runs=api('/flow_runs/filter',{'flow_runs':{'state':{'type':{'any_':['RUNNING','PENDING','SCHEDULED','CANCELLING','PAUSED']}}},'limit':30})
        active=[{'job_id':r['id'],'name':r['name'],'state':r.get('state_type'),'start_time':r.get('start_time')} for r in runs]
        for run in runs:
            if run.get('state_type')!='RUNNING':continue
            for task in api('/task_runs/filter',{'task_runs':{'flow_run_id':{'any_':[run['id']]},'state':{'type':{'any_':['RUNNING']}}},'limit':30}):
                stage={'job_id':run['id'],'task':task['name'],'state':task.get('state_type'),'start_time':task.get('start_time'),
                    'scope':'Verified Prefect stage; solver numerical progress requires actual case output'}
                if task['name'].startswith(('analytical_baseline','independent_comparison')):matlab_stages.append(stage)
                if task['name'].startswith(('structural_mesh','solve')):ansys_stages.append(stage)
    except Exception:pass
    names=[]
    for p in psutil.process_iter(['name']):
        try:names.append((p.info['name'] or '').lower())
        except psutil.Error:pass
    ram=psutil.virtual_memory().available;disk=shutil.disk_usage(ROOT).free
    return {'schema_version':1,'observed_at':utc(),'services':services,'prefect_workers':workers,
        'jobs':active,'matlab':{'process_observed':'matlab.exe' in names,'prefect_stages':matlab_stages,'calculation_state':'Consult authoritative job/task evidence; process observation alone is unverified'},
        'ansys':{'process_observed':any(n in {'ansys261.exe','ansys251.exe','fl2610.exe','fluent.exe'} for n in names),
                 'prefect_stages':ansys_stages,'simulation_state':'Consult authoritative job/task evidence; process observation alone is unverified'},
        'available_ram_bytes':ram,'free_disk_bytes':disk,'resource_ready':ram>=8*1024**3 and disk>=20*1024**3,
        'external_heartbeat':'DISABLED_PENDING_COLLEGE_IT_APPROVAL',
        'evidence_scope':'Service responses and Prefect API states; no claim based solely on TCP/process presence'}


def all_critical_healthy(snapshot):
    return all(snapshot.get('services',{}).get(n,{}).get('status')=='HEALTHY'
               for n in ['openclaw','ollama','prefect_server','n8n']) and snapshot.get('prefect_workers',{}).get('status')=='READY_VERIFIED'

def critical_state(snapshot):
    if all_critical_healthy(snapshot):return 'HEALTHY'
    states=[snapshot.get('services',{}).get(n,{}).get('status') for n in ['openclaw','ollama','prefect_server','n8n']]
    if any(s in {'UNREACHABLE','INVALID_RESPONSE'} for s in states) or snapshot.get('prefect_workers',{}).get('status') in {'STOPPED_VERIFIED_LOCAL','STALE_OR_STOPPED'}:
        return 'UNHEALTHY'
    return 'UNKNOWN'
