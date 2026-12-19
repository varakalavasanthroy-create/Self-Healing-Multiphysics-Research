"""Real Prefect success/failure/worker-stop; network/heartbeat faults labelled simulated."""
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys
import time
from uuid import uuid4
import psutil
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.desktop_health import BASE,api,job,collect,owned_runner_pids,utc
from shc.phone_jobs import PhoneLedger
from shc.heartbeat_policy import HeartbeatPolicy,recovery

def main():
    cfg=json.loads((BASE/'config.json').read_text())
    cfg.update(authorized_users=['1234567'],authorized_chats=['1234567'],telegram_delivery_enabled=False)
    folder=BASE/'private/tests'/('lifecycle-'+uuid4().hex);folder.mkdir(parents=True)
    ledger=PhoneLedger(folder/'phone.sqlite',cfg);results=[]
    def receive(number):
        return ledger.receive({'schema_version':1,'channel':'telegram','account':'CONTROLLED_LOCAL_TEST',
            'sender_id':'1234567','chat_id':'1234567','message_id':str(number),'content':'/research health','has_media':False})
    def wait(ident,target):
        start=time.monotonic()
        while time.monotonic()-start<90:
            status=job(ident);ledger.observe_jobs()
            if status['state']==target:return status
            if status['state'] in {'FAILED','CRASHED','CANCELLED'} and status['state']!=target:raise RuntimeError('Unexpected terminal Prefect state '+status['state'])
            time.sleep(1)
        raise TimeoutError('Controlled Prefect lifecycle test did not settle')
    receive(1);success=ledger.submit_one();status=wait(success['job_id'],'COMPLETED')
    results.append({'test':'Real successful Prefect health job','job_id':status['job_id'],'state':status['state'],'start_time':status['start_time'],'end_time':status['end_time'],'passed':bool(status['start_time'] and status['end_time'])})
    receive(2)
    def controlled_failure(path,body):
        body={**body,'parameters':{'controlled_failure':True},'tags':body['tags']+['CONTROLLED_FAILURE_TEST_NO_SOLVER']}
        return api(path,body)
    failed=ledger.submit_one(controlled_failure);status=wait(failed['job_id'],'FAILED')
    results.append({'test':'Real controlled Prefect task failure','job_id':status['job_id'],'state':status['state'],'passed':status['state']=='FAILED'})
    active=api('/flow_runs/filter',{'flow_runs':{'state':{'type':{'any_':['RUNNING','PENDING','CANCELLING']}}}})
    if active:raise RuntimeError('Do not stop a runner while any active job exists')
    stopped=owned_runner_pids()
    if not stopped:raise RuntimeError('Expected existing serving runner not found')
    try:
        for pid in stopped:
            try:psutil.Process(pid).terminate()
            except psutil.NoSuchProcess:pass
        psutil.wait_procs([psutil.Process(pid) for pid in stopped if psutil.pid_exists(pid)],timeout=10)
        observation=collect()
        receive(3);queued=ledger.submit_one();queued_state=job(queued['job_id'])
        results.append({'test':'Real stopped owned Prefect runner; server remains available','stopped_pids':stopped,
            'worker_status':observation['prefect_workers']['status'],'job_id':queued['job_id'],'queued_state':queued_state['state'],
            'start_time_while_stopped':queued_state['start_time'],
            'passed':observation['prefect_workers']['status']=='STOPPED_VERIFIED_LOCAL' and queued_state['start_time'] is None})
    finally:
        proc=subprocess.run([sys.executable,'scripts/watchdog.py'],cwd=ROOT,capture_output=True,text=True,timeout=30)
        if proc.returncode:raise RuntimeError('Existing watchdog recovery failed')
    recovered=wait(queued['job_id'],'COMPLETED')
    results.append({'test':'Actual existing watchdog recovery and queued-job completion','job_id':queued['job_id'],'state':recovered['state'],'passed':recovered['state']=='COMPLETED'})
    receive(4)
    calls=[]
    def disconnected(*args):calls.append(True);raise TimeoutError('CONTROLLED CLIENT NETWORK DISCONNECTION; institutional network unchanged')
    unknown=ledger.submit_one(disconnected);ledger.submit_one(disconnected)
    results.append({'test':'SIMULATED client network disconnection','state':unknown['state'],'requests':len(calls),'passed':unknown['state']=='SUBMISSION_UNKNOWN' and len(calls)==1})
    policy=HeartbeatPolicy();now=dt.datetime.now(dt.timezone.utc);miss=policy.missed(now-dt.timedelta(seconds=241),now)
    blocked=False
    try:policy.validate_destination('https://hc-ping.com/controlled-test-not-sent')
    except PermissionError:blocked=True
    results.append({'test':'SIMULATED missed external heartbeat and verified recovery logic; zero external traffic',
        'miss':miss,'it_gate_blocked':blocked,'recovery_requires_health':recovery('MISSED',True) and not recovery('MISSED',False),
        'passed':miss['state']=='MISSED' and not miss['alert_eligible'] and blocked})
    report={'observed_at':utc(),'scope':'Real local Prefect jobs/worker recovery; no Telegram sends or engineering simulation; injected network/heartbeat tests explicitly labelled',
        'results':results,'phone_event_states':ledger.snapshot(),'passed':all(r['passed'] for r in results)}
    (BASE/'LIFECYCLE_ACCEPTANCE.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))

if __name__=='__main__':main()
