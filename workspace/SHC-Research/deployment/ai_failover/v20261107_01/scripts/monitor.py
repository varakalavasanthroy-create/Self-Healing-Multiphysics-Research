"""Local metadata dashboard and durable transition notification outbox.

No model routing, shell/job submission, solver retry, or public network listener.
"""
import datetime as dt, hashlib, hmac, http.server, json, re, threading, time, urllib.request, urllib.error
from common import BASE, PRIVATE, ROOT, save, secrets
from transition_state import Transitions
import psutil

STATE=Transitions(PRIVATE/'transitions.sqlite')

def health(url):
    try:
        with urllib.request.urlopen(url,timeout=3) as r:return r.status==200
    except Exception:return False

def snapshot():
    with STATE.db() as c:
        row=c.execute('SELECT payload,n8n_status,gmail_status,created FROM outbox ORDER BY id DESC LIMIT 1').fetchone()
        failure=c.execute("SELECT value FROM metadata WHERE key='last_failure'").fetchone()
    names=[]
    for p in psutil.process_iter(['name']):
        if p.info['name']:names.append(p.info['name'].lower())
    primary=BASE/'reports/primary-readiness.json'
    primary_status=json.loads(primary.read_text()) if primary.exists() else 'CODEX SIGN-IN REQUIRED — no verified primary connection'
    data={'observed_at':dt.datetime.now(dt.timezone.utc).isoformat(),
      'primary_ai':primary_status,
      'fallback_ai':'LOCAL OLLAMA AVAILABLE' if health('http://127.0.0.1:11434/api/tags') else 'OFFLINE',
      'router':'HEALTHY' if health('http://127.0.0.1:20128/api/monitoring/health') else 'UNHEALTHY',
      'last_failure':({'details':json.loads(failure[0]).get('failure'),
          'simulation':bool(json.loads(failure[0]).get('simulation')),
          'component':json.loads(failure[0]).get('component')} if failure else None),
      'prefect_state':'HEALTHY' if health('http://127.0.0.1:4200/api/health') else 'UNHEALTHY',
      'ansys_state':'PROCESS PRESENT — solve state unverified' if any('ansys' in n or n.startswith('fluent') for n in names) else 'IDLE / NOT DETECTED',
      'matlab_state':'PROCESS PRESENT — calculation state unverified' if 'matlab.exe' in names else 'IDLE / NOT DETECTED',
      'n8n_state':'HEALTHY' if health('http://127.0.0.1:5678/healthz') else 'UNHEALTHY',
      'last_notification':({'event':json.loads(row[0]),'n8n':row[1],'gmail':row[2],'created':row[3]} if row else None),
      'startup':'LOGIN REQUIRED; unattended reboot has not been tested',
      'scientific_validation':'TARGET MATERIAL VALIDATION REMAINS OPEN'}
    save('status.json',data)
    return data

def ingest(event, simulation=False):
    if simulation:event['simulation']=True
    return STATE.observe(event)

def forward():
    s=secrets()
    with STATE.db() as c:rows=c.execute("SELECT id,payload FROM outbox WHERE n8n_status='pending' ORDER BY id LIMIT 20").fetchall()
    for ident,payload in rows:
        # Claim before sending. Ambiguous timeout is NOT blindly retried (email duplication prevention).
        with STATE.db() as c:
            n=c.execute("UPDATE outbox SET n8n_status='delivery_uncertain' WHERE id=? AND n8n_status='pending'",(ident,)).rowcount
        if not n:continue
        try:
            req=urllib.request.Request('http://127.0.0.1:5678/webhook/shc-ai-transitions',data=payload.encode(),
                headers={'Content-Type':'application/json','Authorization':'Bearer '+s['SHC_EVENT_SECRET']})
            with urllib.request.urlopen(req,timeout=20) as r:
                reply=json.load(r)
                status='accepted' if r.status==200 and reply.get('accepted') else 'rejected'
            with STATE.db() as c:
                c.execute('UPDATE outbox SET n8n_status=? WHERE id=?',(status,ident))
                message=reply.get('message_id')
                if reply.get('gmail_status')=='SENT' and isinstance(message,str) and re.fullmatch('[A-Za-z0-9_-]{8,128}',message):
                    c.execute('UPDATE outbox SET gmail_status=? WHERE id=?',('SENT:'+message,ident))
        except urllib.error.URLError as exc:
            # A refused TCP connection is proven not delivered. Retry on a later poll.
            if isinstance(exc.reason,ConnectionRefusedError):
                with STATE.db() as c:c.execute("UPDATE outbox SET n8n_status='pending' WHERE id=?",(ident,))
        except Exception:
            # Keep uncertain; operator checks n8n execution history before any retry.
            pass

def poll():
    while True:
        try:
            p=PRIVATE/'routing-events.jsonl'
            # Local audit log contains metadata only. Durable fingerprints suppress replays after restart.
            if p.exists():
                cursor=PRIVATE/'routing-cursor.json'
                offset=json.loads(cursor.read_text()).get('offset',0) if cursor.exists() else 0
                if offset>p.stat().st_size:offset=0
                with p.open('rb') as f:
                    f.seek(offset)
                    while True:
                        line=f.readline()
                        if not line or not line.endswith(b'\n'):break
                        try:ingest(json.loads(line))
                        except (ValueError,TypeError):pass
                        offset=f.tell()
                tmp=cursor.with_suffix('.tmp');tmp.write_text(json.dumps({'offset':offset}));tmp.replace(cursor)
            forward();snapshot()
        except Exception as e:save('monitor-error.json',{'error_type':type(e).__name__})
        time.sleep(15)

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,status,body,kind='application/json'):
        raw=body.encode() if isinstance(body,str) else json.dumps(body).encode()
        self.send_response(status);self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(raw)));self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        if self.path=='/health':return self.reply(200,{'status':'ok'})
        if self.path=='/status':return self.reply(200,snapshot())
        if self.path=='/':return self.reply(200,(BASE/'config/status.html').read_text('utf-8'),'text/html; charset=utf-8')
        self.reply(404,{'error':'not found'})
    def do_POST(self):
        if self.path=='/notification-result':
            expected='Bearer '+secrets()['SHC_EVENT_SECRET']
            if not hmac.compare_digest(self.headers.get('Authorization',''),expected):return self.reply(401,{'error':'invalid authorization'})
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<8192:raise ValueError()
                data=json.loads(self.rfile.read(length));ident=int(data['transition_id']);message=data['message_id']
                if ident<1 or not isinstance(message,str) or not re.fullmatch('[A-Za-z0-9_-]{8,128}',message):raise ValueError()
            except (ValueError,KeyError,TypeError):return self.reply(400,{'error':'invalid delivery receipt'})
            with STATE.db() as c:
                row=c.execute('SELECT gmail_status FROM outbox WHERE id=?',(ident,)).fetchone()
                if not row:return self.reply(404,{'error':'unknown transition'})
                if row[0].startswith('SENT:') and row[0]!='SENT:'+message:return self.reply(409,{'error':'different receipt already recorded; investigate duplicate email'})
                c.execute('UPDATE outbox SET gmail_status=? WHERE id=?',('SENT:'+message,ident))
            return self.reply(200,{'accepted':True,'gmail_status':'SENT'})
        # Explicitly labelled tests only. Production evidence comes from the native local audit log.
        if self.path!='/simulation-events':return self.reply(404,{'error':'not found'})
        length=int(self.headers.get('Content-Length','0'))
        if length<=0 or length>16384:return self.reply(413,{'error':'invalid body size'})
        raw=self.rfile.read(length);expected=hmac.new(secrets()['SHC_EVENT_SECRET'].encode(),raw,hashlib.sha256).hexdigest()
        if not hmac.compare_digest(self.headers.get('X-SHC-Signature',''),expected):return self.reply(401,{'error':'invalid signature'})
        try:result=ingest(json.loads(raw),True)
        except (ValueError,TypeError):return self.reply(400,{'error':'invalid event'})
        self.reply(200,{'accepted':True,'transition':result})

if __name__=='__main__':
    from openclaw_events import follow
    threading.Thread(target=follow,args=(ingest,),daemon=True).start()
    threading.Thread(target=poll,daemon=True).start()
    http.server.ThreadingHTTPServer(('127.0.0.1',20130),Handler).serve_forever()
