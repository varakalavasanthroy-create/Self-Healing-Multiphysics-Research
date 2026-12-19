"""Controlled quota -> actual local fallback -> supported cooldown -> primary retry.
The provider configuration stays unchanged throughout the wait. No real cloud call.
"""
import datetime, http.server, json, threading, time, uuid
import openclaw_failure_simulation as sim
from common import BASE, save

def main():
    ident='shc-simulator-'+uuid.uuid4().hex[:8]
    server=http.server.ThreadingHTTPServer(('127.0.0.1',20131),sim.Fixture)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    provider=json.loads((BASE/'config/openclaw-local.json').read_text())['models']['providers']['shc-omniroute']
    provider.update(baseUrl='http://127.0.0.1:20131/v1',models=[{'id':'SIMULATED-PRIMARY','name':'CONTROLLED cooldown fixture',
        'contextWindow':16384,'maxTokens':256,'reasoning':False,'input':['text']}])
    created=False;owned_agent=False
    try:
        setup=[]
        setup.append(sim.cli(['config','set','models.providers.'+ident,json.dumps(provider),'--strict-json','--expect-current-absent']))
        if setup[-1]['exit_code']:raise RuntimeError('Fresh controlled provider could not be registered')
        created=True
        existing=sim.cli(['config','get','agents.entries.shc-failover-test','--json'])
        if existing['exit_code']:
            created_agent=sim.cli(['agents','add','shc-failover-test','--workspace','C:/Users/Public/SHC-Research-AI/workspace',
                '--model',ident+'/SIMULATED-PRIMARY','--non-interactive','--json'])
            if created_agent['exit_code']:raise RuntimeError('Isolated fixture agent unavailable')
        else:
            actor=json.loads(existing['stdout'])
            if actor.get('workspace','').replace('\\','/').lower()!='c:/users/public/shc-research-ai/workspace':
                raise RuntimeError('Existing fixture name belongs to a different workspace; preserving it')
        owned_agent=True
        policy=sim.cli(['config','set','agents.entries.shc-failover-test.tools',json.dumps({'allow':['session_status'],
            'deny':['exec','write','edit','browser','process','nodes','cron','sessions_spawn','read']}),'--strict-json'])
        if policy['exit_code']:raise RuntimeError('Fixture read-only policy could not be applied')
        # This task's existing fixture agent retains its original native history and denied tools.
        setup.append(sim.cli(['config','set','agents.entries.shc-failover-test.model',
            json.dumps({'primary':ident+'/SIMULATED-PRIMARY','fallbacks':['shc-omniroute/shc-local']}),'--strict-json']))
        if setup[-1]['exit_code']:raise RuntimeError('Controlled agent model could not be set')
        def turn():return sim.cli(['agent','--agent','shc-failover-test','--session-id',str(uuid.uuid4()),
            '--json','--timeout','120','--message','Reply SHC_LOCAL_FALLBACK_OK only. Do not use tools.'],150)
        sim.MODE='quota';first=turn();sim.MODE='recovered'
        start=time.monotonic();deadline=datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(seconds=660)
        progress={'test_class':'CONTROLLED FIXTURE; REAL OPENCLAW FAILOVER; UNCHANGED CONFIG DURING COOLDOWN',
            'provider':ident,'fallback_turn':first,'primary_retry_not_before':deadline.isoformat(),'stage':'waiting_supported_cooldown'}
        save('openclaw-cooldown-progress.json',progress)
        # Short waits permit progress reporting by the surrounding Codex task.
        while time.monotonic()-start<660:time.sleep(max(0,min(30,660-(time.monotonic()-start))))
        second=turn()
        save('openclaw-cooldown-recovery-test.json',{**progress,'stage':'finished','recovery_turn':second,
            'fixture_requests':sim.REQUESTS,'provider_config_changed_during_wait':False})
        print('Controlled OpenClaw cooldown recovery result saved; inspect native executionTrace for success.')
    finally:
        if created:
            cleanup=[]
            if owned_agent:
                cleanup.append(sim.cli(['config','set','agents.entries.shc-failover-test.model',
                    json.dumps({'primary':'shc-omniroute/shc-local','fallbacks':[]}),'--strict-json']))
            cleanup.append(sim.cli(['config','unset','models.providers.'+ident]))
            save('cooldown-test-cleanup.json',{'results':cleanup,'fixture_agent_retained_for_raw_history':True,
                'retired_model':'strict local model requested' if owned_agent else 'preexisting agent unchanged',
                'cleanup_verified':all(x['exit_code']==0 for x in cleanup)})
        server.shutdown();server.server_close()

if __name__=='__main__':main()
