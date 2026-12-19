"""Loopback phone bridge, verified metadata monitor and durable notification pump."""
from __future__ import annotations
import base64
import hashlib
import hmac
import http.server
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import threading
import time
from uuid import UUID
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
AI=ROOT/'deployment/ai_failover/v20261107_01';sys.path.insert(0,str(AI/'scripts'))
from common import secrets,dpapi
from run_research_agent import invoke_once
from shc.desktop_health import BASE,collect,all_critical_healthy,critical_state,utc,age_seconds
from shc.phone_jobs import PhoneLedger
from shc.reference_ingest import ReferenceStore,DASHBOARD_LIMIT,TELEGRAM_LIMIT


def configuration():return json.loads((BASE/'config.json').read_text())
def ledger():return PhoneLedger(BASE/'private/phone.sqlite',configuration())
def references():return ReferenceStore(BASE/'private/phone.sqlite',BASE/'private/references')


def cache_openclaw():
    while True:
        try:
            proc=invoke_once(['openclaw','gateway','call','health','--json','--timeout','10000'],25)
            data=json.loads(proc.stdout) if proc.returncode==0 else {}
            # A CLI/bridge timeout is an unconfirmed probe, not proof of an outage.
            error_text=(proc.stderr or '').casefold()
            state='HEALTHY' if data.get('ok') is True else 'UNREACHABLE' if any(s in error_text for s in ['econnrefused','connection refused']) else 'UNKNOWN_TIMEOUT' if proc.returncode==124 or 'timed out' in error_text or 'too long' in error_text else 'UNKNOWN_COMMAND_ERROR'
            report={'status':state,
                    'observed_at':utc(),'source':'Supported OpenClaw gateway health RPC',
                    'duration_ms':data.get('durationMs'),'exit_code':proc.returncode}
            path=BASE/'private/openclaw-health.json';tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(report));tmp.replace(path)
        except Exception:pass
        time.sleep(30)


def send_notification(row,db):
    cfg=configuration()
    if not cfg.get('telegram_delivery_enabled'):return
    with db.db() as d:
        owner=d.execute('SELECT sender,chat FROM receipts WHERE id=?',(row['receipt_id'],)).fetchone() if row['receipt_id'] else None
        if row['receipt_id'] is None and len(cfg.get('authorized_users',[]))==1 and len(cfg.get('authorized_chats',[]))==1:
            owner={'sender':cfg['authorized_users'][0],'chat':cfg['authorized_chats'][0]}
        if not owner:return
        if owner['chat']=='LOCAL_OWNER':
            d.execute("UPDATE notifications SET state='LOCAL_DASHBOARD_ONLY' WHERE id=?",(row['id'],));return
        db.authorize(owner['sender'],owner['chat'])
        if d.execute("UPDATE notifications SET state='SENDING_UNCONFIRMED' WHERE id=? AND state='PENDING'",(row['id'],)).rowcount!=1:return
    # Existing supported channel owns all Telegram communication; never getUpdates.
    proc=invoke_once(['openclaw','message','send','--channel','telegram','--account','default','--target',owner['chat'],
        '--message',row['text'],'--json'],90)
    # Native diagnostics may contain private message material; retain only DPAPI-wrapped receipts.
    receipt_dir=BASE/'private/notification-receipts';receipt_dir.mkdir(exist_ok=True)
    receipt_file=receipt_dir/(str(row['id'])+'-'+str(__import__('uuid').uuid4())+'.dpapi')
    receipt_file.write_bytes(dpapi(json.dumps({'observed_at':utc(),'exit_code':proc.returncode,
        'stdout':proc.stdout,'stderr':proc.stderr}).encode(),True))
    try:
        result=json.loads(proc.stdout)
        payload=result.get('result',result.get('payload',result))
        message=payload.get('messageId',payload.get('message_id'))
        verified=proc.returncode==0 and message is not None
    except Exception:verified=False;message=None
    with db.db() as d:
        d.execute('UPDATE notifications SET state=?,message_id=? WHERE id=?',
            ('SENT_VERIFIED' if verified else 'DELIVERY_UNKNOWN',str(message) if verified else None,row['id']))


def notification_pump():
    """Native CLI startup/delivery must not block health or Prefect observations."""
    while True:
        try:
            db=ledger()
            with db.db() as d:rows=[dict(r) for r in d.execute("SELECT * FROM notifications WHERE state='PENDING' ORDER BY id LIMIT 10")]
            for row in rows:send_notification(row,db)
        except Exception as error:
            (BASE/'private/delivery-error.json').write_text(json.dumps({'observed_at':utc(),'error_category':type(error).__name__}))
        time.sleep(2)


def monitor():
    db=ledger();last_heartbeat=0
    while True:
        try:
            db.config=configuration()
            db.submit_one();db.observe_jobs()
            snapshot=collect();snapshot['phone']=db.snapshot();snapshot['references']=references().snapshot()
            if time.monotonic()-last_heartbeat>=60:
                from shc.external_heartbeat import send
                settings=configuration().get('external_heartbeat',{})
                try:
                    url=secrets().get('SHC_EXTERNAL_HEARTBEAT_URL') if settings.get('enabled') is True else None
                    external=send(snapshot,settings,url)
                except Exception as error:external={'state':'UNCONFIRMED','external_request_sent':'UNKNOWN','error_category':type(error).__name__}
                (BASE/'private/external-heartbeat.json').write_text(json.dumps(external));last_heartbeat=time.monotonic()
            snapshot['telegram']={'delivery_enabled':configuration().get('telegram_delivery_enabled',False),
                'owner_configured':bool(configuration().get('authorized_users')),
                'plugin_runtime_verified':configuration().get('plugin_runtime_verified',False),
                'live_inbound_verification':'VERIFIED' if configuration().get('ingress_live_verified') is True else 'AWAITING_LIVE_PHONE_MESSAGE_TEST'}
            health_state=critical_state(snapshot);healthy=health_state=='HEALTHY'
            with db.db() as d:
                previous=d.execute("SELECT value FROM monitor_metadata WHERE key='critical_health'").fetchone()
                if health_state!='UNKNOWN':
                    d.execute("INSERT INTO monitor_metadata VALUES('critical_health',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",(json.dumps({'healthy':healthy,'confirmed_failure':health_state=='UNHEALTHY','observed_at':snapshot['observed_at']}),))
                if previous and json.loads(previous[0]).get('confirmed_failure') is True and healthy:
                    if len(configuration().get('authorized_users',[]))==1:
                        key='desktop-recovered:'+snapshot['observed_at']
                        d.execute('INSERT OR IGNORE INTO notifications(receipt_id,event_key,text,created) VALUES(?,?,?,?)',
                            (None,key,'Desktop service health recovered. OpenClaw, Ollama, Prefect API, fresh worker polling and n8n health have now been verified.',utc()))
            path=BASE/'private/status.json';tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(snapshot,indent=2));tmp.replace(path)
        except Exception as e:
            (BASE/'private/monitor-error.json').write_text(json.dumps({'observed_at':utc(),'error_category':type(e).__name__}))
        time.sleep(3)


def current_snapshot():
    p=BASE/'private/status.json'
    if not p.exists():return {'status':'STARTING','observed_at':utc()}
    d=json.loads(p.read_text());age=age_seconds(d.get('observed_at'))
    if age is None or age>45:d['monitor_status']='STALE'
    else:d['monitor_status']='CURRENT'
    return d


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,status,data,kind='application/json'):
        raw=data.encode() if isinstance(data,str) else json.dumps(data,allow_nan=False).encode()
        self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(raw)))
        self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(raw)

    def authenticated(self,upload=False):
        name='SHC_PHONE_UPLOAD_SECRET' if upload else 'SHC_PHONE_BRIDGE_SECRET'
        expected='Bearer '+secrets()[name]
        return hmac.compare_digest(self.headers.get('Authorization',''),expected)

    def do_GET(self):
        if self.path=='/health':return self.reply(200,{'status':'ok','scope':'Phone bridge HTTP handler only'})
        if self.path=='/metrics':
            d=current_snapshot();lines=[]
            for name,value in d.get('services',{}).items():lines.append(f'shc_service_verified_healthy{{service="{name}"}} {int(value.get("status")=="HEALTHY")}')
            lines.append('shc_prefect_worker_verified_ready '+str(int(d.get('prefect_workers',{}).get('status')=='READY_VERIFIED')))
            for key in ['available_ram_bytes','free_disk_bytes']:lines.append('shc_'+key+' '+str(d.get(key,0)))
            return self.reply(200,'\n'.join(lines)+'\n','text/plain; version=0.0.4')
        if not (self.authenticated() or self.authenticated(upload=True)):return self.reply(401,{'error':'Unauthorized'})
        if self.path.startswith('/architecture/'):
            try:
                from shc.architecture_api import snapshot,evidence_search,analysis_result
                from urllib.parse import urlsplit,parse_qs
                path=urlsplit(self.path)
                if path.path=='/architecture/status':return self.reply(200,snapshot())
                if path.path=='/architecture/evidence':return self.reply(200,evidence_search(parse_qs(path.query).get('q',[''])[0]))
                if path.path.startswith('/architecture/analysis/'):return self.reply(200,analysis_result(path.path.removeprefix('/architecture/analysis/')))
                return self.reply(404,{'error':'Unknown bounded architecture operation'})
            except (ValueError,OSError,KeyError):return self.reply(400,{'error':'Invalid architecture reference'})
        if self.path=='/system':return self.reply(200,current_snapshot())
        if self.path.startswith('/reference/'):
            try:return self.reply(200,references().details(self.path.removeprefix('/reference/')))
            except (ValueError,KeyError):return self.reply(404,{'error':'Unknown reference'})
        return self.reply(404,{'error':'Not found'})

    def do_POST(self):
        if self.path=='/architecture/review':
            try:
                from shc.architecture_state import BASE as ARCH
                expected='Bearer '+dpapi((ARCH/'private/owner-review-key.dpapi').read_bytes()).decode()
                if not hmac.compare_digest(self.headers.get('Authorization',''),expected):return self.reply(403,{'error':'Owner-only scientific review credential required'})
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=3000:raise ValueError('Bounded review required')
                from shc.architecture_api import review
                return self.reply(200,review(json.loads(self.rfile.read(length))))
            except PermissionError:return self.reply(403,{'error':'Hash-bound pending review required'})
            except (ValueError,OSError,KeyError):return self.reply(400,{'error':'Invalid scientific review'})
            except Exception as error:return self.reply(503,{'error':'Review submission unconfirmed','error_category':type(error).__name__})
        upload=self.path=='/desktop-upload'
        if self.path=='/architecture/analyze':upload=True
        if not self.authenticated(upload):return self.reply(401,{'error':'Unauthorized'})
        try:
            length=int(self.headers.get('Content-Length','0'))
            limit=140*1024**2 if upload else 29*1024**2
            if not 0<length<=limit:raise ValueError('Request size limit exceeded')
            data=json.loads(self.rfile.read(length))
            if self.path=='/architecture/analyze':
                if set(data)!={'request_id'}:raise ValueError('Fixed analysis operation only')
                from shc.architecture_api import submit_analysis
                return self.reply(202,submit_analysis(data['request_id']))
            if self.path=='/instruction':
                result=ledger().receive(data)
                if result['duplicate']:return self.reply(200,{**result,'acknowledgement':'Previously received; no duplicate submission'})
                return self.reply(202,{**result,'acknowledgement':'Instruction received and stored. Prefect job is not yet confirmed.' if result['state']=='RECEIVED' else 'Instruction received. Scientific approval is required; no simulation was submitted.'})
            if self.path=='/attachment-problem':
                if set(data)!={'sender_id','chat_id','message_id','attachment_index'}:raise ValueError('Invalid attachment failure identity')
                if not re.fullmatch('[0-9]{1,20}',str(data['message_id'])) or type(data['attachment_index']) is not int or not 0<=data['attachment_index']<10:raise ValueError('Invalid attachment failure identity')
                ledger().attachment_problem(data['sender_id'],data['chat_id'],data['message_id'],data['attachment_index'])
                return self.reply(200,{'status':'FAILURE_NOTICE_RECORDED_IF_ORIGINAL_RECEIPT_EXISTS'})
            if self.path=='/job':
                if set(data)!={'sender_id','chat_id','job_id'}:raise ValueError('Invalid job request')
                return self.reply(200,ledger().authorized_job(data['sender_id'],data['chat_id'],data['job_id']))
            if self.path in {'/attachment','/desktop-upload'}:
                required={'filename','data_base64','receipt_key'} if upload else {'filename','data_base64','sender_id','chat_id','message_id','attachment_index'}
                if set(data)!=required:raise ValueError('Unexpected attachment fields')
                if not upload:
                    ledger().authorize(data['sender_id'],data['chat_id'])
                    if type(data['attachment_index']) is not int or not 0<=data['attachment_index']<10:raise ValueError('Attachment index outside limit')
                    if not re.fullmatch('[0-9]{1,20}',str(data['message_id'])):raise ValueError('Provider message identity required')
                    receipt_key='telegram:'+str(data['sender_id'])+':'+str(data['chat_id'])+':'+str(data['message_id'])+':'+str(data['attachment_index'])
                else:receipt_key='desktop:'+str(UUID(data['receipt_key']))
                raw=base64.b64decode(data['data_base64'],validate=True)
                result=references().receive(data['filename'],raw,'desktop_upload' if upload else 'telegram',receipt_key)
                if not upload:
                    receipt=ledger().receive_reference(result,data['sender_id'],data['chat_id'],data['message_id'])
                    ident=result.get('reference_id',result.get('id'))
                    ledger().enqueue(receipt['id'],'file-received:'+ident,f'File received after verified storage. Reference ID: {ident}. SHA256: {result["sha256"]}. Analysis job submission will be confirmed separately.')
                else:result['analysis_receipt']=ledger().receive_desktop_reference(result)
                return self.reply(200,result)
            return self.reply(404,{'error':'Not found'})
        except PermissionError:return self.reply(403,{'error':'Sender/private-chat authorization failed'})
        except (ValueError,KeyError,TypeError):
            if self.path=='/attachment':
                try:ledger().attachment_problem(data.get('sender_id'),data.get('chat_id'),data.get('message_id'),data.get('attachment_index'))
                except Exception:pass
            return self.reply(400,{'error':'Invalid input, unsafe attachment or unsupported request'})
        except Exception as e:return self.reply(503,{'error':'Operation not confirmed','error_category':type(e).__name__})


if __name__=='__main__':
    BASE.joinpath('private').mkdir(parents=True,exist_ok=True)
    references();ledger()
    server=http.server.ThreadingHTTPServer(('127.0.0.1',20131),Handler)
    threading.Thread(target=cache_openclaw,daemon=True).start();threading.Thread(target=monitor,daemon=True).start()
    threading.Thread(target=notification_pump,daemon=True).start()
    server.serve_forever()
