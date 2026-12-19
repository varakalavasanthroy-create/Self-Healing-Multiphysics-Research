"""Real OpenClaw gateway/agent fallback against a loopback quota-response fixture.

No real cloud provider is contacted. Production research agent is unchanged.
"""
import argparse, datetime, http.server, json, subprocess, threading, time, uuid
from common import BASE, PRIVATE, secrets, save

MODE='quota'; REQUESTS=[]
class Fixture(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        data={'object':'list','data':[{'id':'SIMULATED-PRIMARY','object':'model'}]};self.respond(200,data)
    def respond(self,status,data):
        raw=json.dumps(data).encode();self.send_response(status)
        self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)))
        if status==429:self.send_header('Retry-After','2')
        self.end_headers();self.wfile.write(raw)
    def do_POST(self):
        n=int(self.headers.get('Content-Length','0'))
        if n>1024*1024:return self.respond(413,{'error':'too large'})
        self.rfile.read(n)
        if self.headers.get('Authorization')!='Bearer '+secrets()['ROUTER_API_KEY']:
            return self.respond(401,{'error':{'code':'invalid_api_key','message':'SIMULATION: missing local test authorization'}})
        REQUESTS.append({'mode':MODE,'time':datetime.datetime.now(datetime.timezone.utc).isoformat()})
        if MODE=='quota':
            return self.respond(429,{'error':{'code':'insufficient_quota','type':'insufficient_quota',
                'message':'CONTROLLED SIMULATION ONLY: provider quota exhausted; no real subscription used.'}})
        if MODE=='auth':
            return self.respond(401,{'error':{'code':'invalid_api_key','message':'CONTROLLED SIMULATION ONLY: authentication failed'}})
        # OpenAI-compatible streaming success fixture, needed by the actual agent runtime.
        self.send_response(200);self.send_header('Content-Type','text/event-stream');self.end_headers()
        chunk={'id':'SHC_SIMULATION','object':'chat.completion.chunk','created':int(time.time()),'model':'SIMULATED-PRIMARY',
            'choices':[{'index':0,'delta':{'role':'assistant','content':'SHC_SIMULATED_PRIMARY_RECOVERED'},'finish_reason':None}]}
        self.wfile.write(('data: '+json.dumps(chunk)+'\n\n').encode())
        chunk['choices']=[{'index':0,'delta':{},'finish_reason':'stop'}]
        self.wfile.write(('data: '+json.dumps(chunk)+'\n\ndata: [DONE]\n\n').encode());self.wfile.flush()

def cli(args,timeout=150):
    p=subprocess.run(['openclaw']+args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout)
    return {'exit_code':p.returncode,'stdout':p.stdout,'stderr':p.stderr}

def main():
    global MODE
    parser=argparse.ArgumentParser();parser.add_argument('--recovery-only',action='store_true');args=parser.parse_args()
    if args.recovery_only:MODE='recovered'
    server=http.server.ThreadingHTTPServer(('127.0.0.1',20131),Fixture)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    provider=json.loads((BASE/'config/openclaw-local.json').read_text())['models']['providers']['shc-omniroute']
    provider.update(baseUrl='http://127.0.0.1:20131/v1',models=[{'id':'SIMULATED-PRIMARY','name':'CONTROLLED quota fixture',
        'contextWindow':16384,'maxTokens':256,'reasoning':False,'input':['text']}])
    setup=[]
    try:
        setup.append(cli(['config','set','models.providers.shc-simulator',json.dumps(provider),'--strict-json','--expect-current-absent']))
        setup.append(cli(['agents','add','shc-failover-test','--workspace','C:/Users/Public/SHC-Research-AI/workspace',
            '--model','shc-simulator/SIMULATED-PRIMARY','--non-interactive','--json']))
        setup.append(cli(['config','set','agents.entries.shc-failover-test.model',json.dumps({'primary':'shc-simulator/SIMULATED-PRIMARY','fallbacks':['shc-omniroute/shc-local']}),'--strict-json']))
        setup.append(cli(['config','set','agents.entries.shc-failover-test.tools',json.dumps({'allow':[],'deny':['exec','write','edit','browser','process','nodes','cron','sessions_spawn','read']}),'--strict-json']))
        if any(x['exit_code'] for x in setup):raise RuntimeError('Simulation profile setup failed')
        def turn():return cli(['agent','--agent','shc-failover-test','--session-id',str(uuid.uuid4()),'--json','--timeout','120',
            '--message','Reply SHC_LOCAL_FALLBACK_OK only. Do not use tools.'],150)
        first=turn();MODE='recovered'
        if args.recovery_only:second=first
        else:time.sleep(3);second=turn()
        logs=cli(['logs','--json','--limit','250','--max-bytes','250000','--timeout','10000'],30)
        # Raw gateway logs may include unrelated operational content; keep them private.
        (PRIVATE/'openclaw-simulation-logs.jsonl').write_text(logs['stdout'],encoding='utf-8')
        save('openclaw-native-recovery-test.json' if args.recovery_only else 'openclaw-native-fallback-test.json',{'test_class':'CONTROLLED PRIMARY QUOTA SIMULATION; REAL OPENCLAW + OMNIROUTE + OLLAMA',
            'primary_is_real':False,'fixture_requests':REQUESTS,'fallback_turn':first,'recovery_turn':second,'setup':setup})
        print('OpenClaw controlled fallback and recovery attempts recorded. Inspect executionTrace to determine actual outcomes.')
    finally:
        cleanup=[cli(['config','unset','agents.entries.shc-failover-test']),cli(['config','unset','models.providers.shc-simulator'])]
        save('openclaw-simulation-cleanup.json',{'results':cleanup,'native_agent_history_retained':True})
        server.shutdown();server.server_close()

if __name__=='__main__':
    raise SystemExit('Archived first-attempt harness. Use openclaw_cooldown_recovery_test.py; this module supplies its loopback fixture helpers.')
