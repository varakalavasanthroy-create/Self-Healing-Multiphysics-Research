"""Authorized, idempotent phone receipts and confirmed Prefect submissions."""
from __future__ import annotations
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import uuid
from shc.desktop_health import api,utc,job,age_seconds


class PhoneLedger:
    def __init__(self,path,config):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True);self.config=config
        with self.db() as d:d.executescript('''
          CREATE TABLE IF NOT EXISTS receipts(id TEXT PRIMARY KEY,source_key TEXT UNIQUE NOT NULL,sender TEXT NOT NULL,chat TEXT NOT NULL,message_id TEXT NOT NULL,content TEXT NOT NULL,state TEXT NOT NULL,workflow TEXT,job_id TEXT UNIQUE,error TEXT,created TEXT NOT NULL,reference_id TEXT);
          CREATE TABLE IF NOT EXISTS notifications(id INTEGER PRIMARY KEY,receipt_id TEXT,event_key TEXT UNIQUE NOT NULL,text TEXT NOT NULL,state TEXT NOT NULL DEFAULT 'PENDING',message_id TEXT,created TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS phone_events(id INTEGER PRIMARY KEY,receipt_id TEXT,state TEXT NOT NULL,detail TEXT NOT NULL,created TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS monitor_metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL);
        ''')

    @contextmanager
    def db(self):
        d=sqlite3.connect(self.path,timeout=15);d.row_factory=sqlite3.Row
        try:
            d.execute('PRAGMA journal_mode=WAL')
            with d:yield d
        finally:d.close()

    def authorize(self,sender,chat):
        if (str(sender) not in self.config.get('authorized_users',[]) or
            str(chat) not in self.config.get('authorized_chats',[]) or
            not re.fullmatch(r'[1-9][0-9]{3,19}',str(sender)) or not re.fullmatch(r'[1-9][0-9]{3,19}',str(chat))):
            raise PermissionError('Telegram sender/private chat not explicitly authorized')

    def receive(self,event):
        if set(event)-{'schema_version','channel','account','sender_id','chat_id','message_id','content','has_media'}:raise ValueError('Unsupported ingress fields')
        if event.get('schema_version')!=1 or event.get('channel')!='telegram':raise ValueError('Supported Telegram channel identity required')
        sender,chat=str(event.get('sender_id','')),str(event.get('chat_id',''));self.authorize(sender,chat)
        message=str(event.get('message_id',''));account=event.get('account','default');text=event.get('content','')
        if not re.fullmatch(r'[0-9]{1,20}',message) or not isinstance(account,str) or not 1<=len(account)<=60:raise ValueError('Stable provider message identity required')
        if not isinstance(text,str) or len(text)>4096:raise ValueError('Instruction too large')
        if type(event.get('has_media',False)) is not bool:raise ValueError('Invalid media flag')
        key=hashlib.sha256(json.dumps(['telegram',account,sender,chat,message]).encode()).hexdigest()
        workflow=None
        if not event.get('has_media'):
            workflow={'/research health':'health','/research baseline':'baseline','/research analyze':'architecture_analysis'}.get(text.strip().lower())
        state='RECEIVED' if workflow else 'REQUIRES_APPROVAL'
        with self.db() as d:
            d.execute('BEGIN IMMEDIATE')
            old=d.execute('SELECT * FROM receipts WHERE source_key=?',(key,)).fetchone()
            if old:
                if old['content']!=text:raise ValueError('Provider message identity changed; no job replay')
                return {**dict(old),'duplicate':True}
            ident=str(uuid.uuid4())
            d.execute('INSERT INTO receipts VALUES(?,?,?,?,?,?,?,?,?,?,?,NULL)',(ident,key,sender,chat,message,text,state,workflow,None,None,utc()))
            d.execute('INSERT INTO phone_events(receipt_id,state,detail,created) VALUES(?,?,?,?)',(ident,state,'Authorized instruction stored; no Prefect job confirmed yet',utc()))
            return {'id':ident,'state':state,'workflow':workflow,'job_id':None,'duplicate':False}

    def enqueue(self,receipt_id,key,text):
        if not isinstance(text,str) or not 1<=len(text)<=3500:raise ValueError('Bounded notification required')
        with self.db() as d:
            d.execute('INSERT OR IGNORE INTO notifications(receipt_id,event_key,text,created) VALUES(?,?,?,?)',(receipt_id,key,text,utc()))

    def attachment_problem(self,sender,chat,message_id,index):
        self.authorize(sender,chat)
        with self.db() as d:
            row=d.execute('SELECT id FROM receipts WHERE sender=? AND chat=? AND message_id=? ORDER BY created LIMIT 1',
                (str(sender),str(chat),str(message_id))).fetchone()
        if row:self.enqueue(row['id'],f'file-problem:{chat}:{message_id}:{index}',
            'Attachment storage/content validation failed or remains unconfirmed. No file-received claim or simulation was made. Review the restricted upload/status page or use a supported PDF/PNG/JPEG.')

    def receive_reference(self,reference,sender,chat,message_id):
        self.authorize(sender,chat)
        ident=reference.get('reference_id',reference.get('id'));uuid.UUID(ident)
        if reference.get('status')!='STORED_AND_CONTENT_VERIFIED':raise ValueError('Verified storage required before analysis acknowledgment')
        key='reference:'+ident
        with self.db() as d:
            d.execute('BEGIN IMMEDIATE')
            old=d.execute('SELECT * FROM receipts WHERE source_key=?',(key,)).fetchone()
            if old:return {**dict(old),'duplicate':True}
            receipt=str(uuid.uuid4())
            d.execute('INSERT INTO receipts VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(receipt,key,str(sender),str(chat),str(message_id),
                'Analyze stored reference '+ident,'RECEIVED','reference_review',None,None,utc(),ident))
            return {'id':receipt,'reference_id':ident,'state':'RECEIVED','duplicate':False}

    def receive_desktop_reference(self,reference):
        ident=reference.get('reference_id',reference.get('id'));uuid.UUID(ident)
        if reference.get('status')!='STORED_AND_CONTENT_VERIFIED':raise ValueError('Verified reference required')
        with self.db() as d:
            d.execute('BEGIN IMMEDIATE');key='desktop-reference:'+ident
            old=d.execute('SELECT * FROM receipts WHERE source_key=?',(key,)).fetchone()
            if old:return dict(old)
            receipt=str(uuid.uuid4())
            d.execute('INSERT INTO receipts VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(receipt,key,'LOCAL_OWNER','LOCAL_OWNER','0',
                'Review uploaded reference '+ident,'RECEIVED','reference_review',None,None,utc(),ident))
            return {'id':receipt,'reference_id':ident,'state':'RECEIVED'}

    def submit_one(self,transport=api):
        with self.db() as d:
            d.execute('BEGIN IMMEDIATE')
            r=d.execute("SELECT * FROM receipts WHERE state='RECEIVED' ORDER BY created LIMIT 1").fetchone()
            if not r:return None
            r=dict(r);d.execute("UPDATE receipts SET state='SUBMITTING' WHERE id=?",(r['id'],))
        # Intent committed before network IO; ambiguous outcomes are never replayed.
        try:
            deployment=self.config.get('approved_deployments',{}).get(r['workflow'])
            uuid.UUID(deployment)
            parameters={'request_id':r['id']} if r['workflow'] in {'baseline','architecture_analysis'} else {'reference_id':r['reference_id']} if r['workflow']=='reference_review' else {}
            body={'parameters':parameters,'idempotency_key':'shc-telegram:'+r['source_key'],
                  'tags':['shc-phone','receipt:'+r['id']]}
            reply=transport('/deployments/'+deployment+'/create_flow_run',body)
            job_id=str(uuid.UUID(reply['id']))
            with self.db() as d:
                d.execute("UPDATE receipts SET state='QUEUED',job_id=? WHERE id=? AND state='SUBMITTING'",(job_id,r['id']))
                d.execute('INSERT INTO phone_events(receipt_id,state,detail,created) VALUES(?,?,?,?)',(r['id'],'QUEUED','Prefect confirmed job '+job_id,utc()))
                d.execute('INSERT OR REPLACE INTO monitor_metadata VALUES(?,?)',('job-observed:'+job_id,utc()))
            self.enqueue(r['id'],'queued:'+job_id,f'Job queued after Prefect confirmation. Job ID: {job_id}. Queued does not mean running.')
            return {'receipt_id':r['id'],'job_id':job_id,'state':'QUEUED'}
        except Exception as e:
            with self.db() as d:
                d.execute("UPDATE receipts SET state='SUBMISSION_UNKNOWN',error=? WHERE id=?",(type(e).__name__,r['id']))
                d.execute('INSERT INTO phone_events(receipt_id,state,detail,created) VALUES(?,?,?,?)',(r['id'],'SUBMISSION_UNKNOWN','Reconcile Prefect receipt tag before retry; no job ID confirmed',utc()))
            self.enqueue(r['id'],'submission-unknown:'+r['id'],'Instruction received, but Prefect submission is unconfirmed. No job ID or running simulation is claimed. Review required.')
            return {'receipt_id':r['id'],'state':'SUBMISSION_UNKNOWN'}

    def observe_jobs(self,reader=job):
        with self.db() as d:rows=[dict(r) for r in d.execute("SELECT * FROM receipts WHERE job_id IS NOT NULL AND state NOT IN ('COMPLETED','FAILED','CRASHED','CANCELLED')")]
        for r in rows:
            try:current=reader(r['job_id'])
            except Exception:continue
            ident=r['job_id'];state=current['state']
            if current.get('start_time'):
                self.enqueue(r['id'],'started:'+ident,f'Job {ident} actually started at {current["start_time"]} (Prefect evidence).')
            for stage in current.get('stages',[]):
                if stage.get('start_time'):
                    self.enqueue(r['id'],f'stage:{ident}:{stage["name"]}:started',f'Job {ident}: stage {stage["name"]} started (Prefect task evidence).')
                if stage.get('end_time'):
                    self.enqueue(r['id'],f'stage:{ident}:{stage["name"]}:{stage["state"]}',f'Job {ident}: stage {stage["name"]} ended as {stage["state"]}.')
            if state in {'COMPLETED','FAILED','CRASHED','CANCELLED','PAUSED'}:
                label='REQUIRES_APPROVAL' if state=='PAUSED' else state
                if state=='COMPLETED' and r['workflow']=='reference_review':label='REFERENCE ANALYSIS ENDED; SCIENTIFIC REVIEW/ADDITIONAL INFORMATION REQUIRED; NO SIMULATION ADOPTED'
                if state=='COMPLETED' and r['workflow']=='architecture_analysis':label='LOCAL ANALYSIS ENDED; inspect evidence and approval gates on the dashboard; no new simulation adopted'
                self.enqueue(r['id'],'terminal:'+ident+':'+state,f'Job {ident}: {label}. Source: Prefect API. Numerical completion does not imply physical validation.')
                if state=='COMPLETED' and r['workflow']=='reference_review' and r.get('reference_id'):
                    with self.db() as d:
                        proposal=d.execute('SELECT result FROM reference_proposals WHERE reference_id=?',(r['reference_id'],)).fetchone()
                    if proposal:
                        result=json.loads(proposal[0]);reviewer=result.get('proposal',{}).get('proposal',{})
                        gaps=[g.replace('<','‹').replace('>','›')[:250] for g in reviewer.get('gaps',[])[:2] if isinstance(g,str)]
                        resolved=[d['doi'] for d in result.get('doi_checks',[]) if d.get('status')=='DOCUMENT_DOI_VERIFIED_TITLE_MATCH']
                        text=f'Reference {r["reference_id"]}: source-backed extraction available. Verified document DOI: '+(', '.join(resolved) or 'not established')+'. '
                        text+='Reviewer flags (unreviewed): '+(' | '.join(gaps) or 'Scientific review/additional evidence required')+'. No material law or simulation was adopted.'
                        self.enqueue(r['id'],'reference-review:'+r['reference_id'],text[:1800])
            with self.db() as d:
                d.execute('INSERT OR REPLACE INTO monitor_metadata VALUES(?,?)',('job-observed:'+ident,utc()))
                if r['state']!=state:
                    d.execute('UPDATE receipts SET state=? WHERE id=?',(state,r['id']))
                    d.execute('INSERT INTO phone_events(receipt_id,state,detail,created) VALUES(?,?,?,?)',(r['id'],state,'Prefect state observed',utc()))

    def authorized_job(self,sender,chat,job_id):
        self.authorize(sender,chat);uuid.UUID(job_id)
        with self.db() as d:r=d.execute('SELECT * FROM receipts WHERE job_id=? AND sender=? AND chat=?',(job_id,str(sender),str(chat))).fetchone()
        if not r:raise PermissionError('Job is not owned by this authorized account')
        return job(job_id)

    def snapshot(self):
        with self.db() as d:
            receipts=[{k:r[k] for k in ['id','state','workflow','job_id','created']} for r in d.execute('SELECT * FROM receipts ORDER BY created DESC LIMIT 50')]
            for r in receipts:
                if r['job_id']:
                    observed=d.execute('SELECT value FROM monitor_metadata WHERE key=?',('job-observed:'+r['job_id'],)).fetchone()
                    r['last_prefect_observed_at']=observed[0] if observed else None
                    age=age_seconds(r['last_prefect_observed_at'])
                    if r['state'] in {'RUNNING','SCHEDULED','PENDING','QUEUED'} and (age is None or age>60):
                        r['last_known_state']=r['state'];r['state']='UNKNOWN_STALE_PREFECT_OBSERVATION'
            notifications=[{k:r[k] for k in ['event_key','state','message_id','created']} for r in d.execute('SELECT * FROM notifications ORDER BY id DESC LIMIT 20')]
        return {'receipts':receipts,'notifications':notifications}
