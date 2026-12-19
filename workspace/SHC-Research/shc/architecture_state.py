"""Local-WAL evidence/job authority for the incremental Architecture F layer.

No arbitrary SQL, server paths, shell commands or solver text are accepted by
the public data contracts. Prefect remains the only numerical scheduler.
"""
from contextlib import contextmanager
import ctypes
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import uuid
from pydantic import BaseModel,ConfigDict,Field

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'research/architecture_f/v20261108_01'
STATUSES={'WORKING','FAILED','BLOCKED','DEFERRED','UNVERIFIED'}


def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False,ensure_ascii=True)
def sha(value):return hashlib.sha256(canonical(value).encode()).hexdigest()
def file_sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def local_database(path):
    raw=str(path)
    if raw.startswith(('\\\\','//')):raise ValueError('WAL must not use a network share')
    p=Path(path).resolve()
    if os.name=='nt' and ctypes.windll.kernel32.GetDriveTypeW(str(p.anchor))!=3:
        raise ValueError('SQLite requires a fixed local drive; remote/removable DB paths rejected')
    return p


class EvidenceReference(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    reference_id:str=Field(pattern=r'^[A-Za-z0-9_.:-]{1,120}$')
    source_path:str=Field(min_length=1,max_length=400)
    source_sha256:str=Field(pattern=r'^[0-9a-f]{64}$')
    location:str=Field(min_length=1,max_length=500)
    unit:str=Field(pattern=r'^(1|m|m2|m3|Pa|s|Pa\*s|N/m|J/m2|N|J|K|kg/m3)$')
    provenance:str=Field(pattern=r'^(MEASURED|PUBLISHED|DERIVED|ASSUMED|SYNTHETIC|UNKNOWN)$')
    validation:str=Field(pattern=r'^(CODE_VERIFIED|NUMERICALLY_VERIFIED|EXPERIMENTALLY_VALIDATED|UNVERIFIED)$')


class Registry:
    def __init__(self,path=None):
        self.path=local_database(path or BASE/'private/registry.sqlite');self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.db() as d:d.executescript('''
          CREATE TABLE IF NOT EXISTS evidence(id TEXT PRIMARY KEY,data TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,input_sha TEXT UNIQUE NOT NULL,inputs TEXT NOT NULL,state TEXT NOT NULL,prefect_id TEXT,result TEXT,created TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY,case_id TEXT,stage TEXT NOT NULL,status TEXT NOT NULL,detail TEXT NOT NULL,created TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS decisions(id TEXT PRIMARY KEY,graph_id TEXT NOT NULL,input_sha TEXT NOT NULL,decision TEXT NOT NULL,actor TEXT NOT NULL,reason TEXT NOT NULL,created TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS submissions(id TEXT PRIMARY KEY,deployment_id TEXT NOT NULL,input_sha TEXT NOT NULL,state TEXT NOT NULL,job_id TEXT,created TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS execution_claims(task_id TEXT PRIMARY KEY,owner TEXT,state TEXT NOT NULL,epoch INTEGER NOT NULL,updated TEXT NOT NULL);
          CREATE TRIGGER IF NOT EXISTS preserve_evidence_update BEFORE UPDATE ON evidence BEGIN SELECT RAISE(ABORT,'Immutable evidence'); END;
          CREATE TRIGGER IF NOT EXISTS preserve_evidence_delete BEFORE DELETE ON evidence BEGIN SELECT RAISE(ABORT,'Immutable evidence'); END;
          CREATE TRIGGER IF NOT EXISTS preserve_decisions_update BEFORE UPDATE ON decisions BEGIN SELECT RAISE(ABORT,'Immutable decisions'); END;
          CREATE TRIGGER IF NOT EXISTS preserve_decisions_delete BEFORE DELETE ON decisions BEGIN SELECT RAISE(ABORT,'Immutable decisions'); END;
          CREATE TRIGGER IF NOT EXISTS preserve_events_update BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT,'Immutable events'); END;
          CREATE TRIGGER IF NOT EXISTS preserve_events_delete BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT,'Immutable events'); END;
        ''')

    @contextmanager
    def db(self):
        d=sqlite3.connect(self.path,timeout=15);d.row_factory=sqlite3.Row
        try:
            d.execute('PRAGMA journal_mode=WAL');d.execute('PRAGMA foreign_keys=ON')
            with d:yield d
        finally:d.close()

    def evidence(self,reference):
        ref=EvidenceReference.model_validate(reference)
        if Path(ref.source_path).is_absolute() or '..' in Path(ref.source_path).parts or ref.source_path.startswith(('\\','/')):
            raise ValueError('Project-relative evidence source required')
        path=(ROOT/ref.source_path).resolve()
        if not path.is_relative_to(ROOT) or file_sha(path)!=ref.source_sha256:raise ValueError('Evidence source/identity changed')
        text=canonical(ref.model_dump())
        with self.db() as d:
            old=d.execute('SELECT data FROM evidence WHERE id=?',(ref.reference_id,)).fetchone()
            if old and old[0]!=text:raise ValueError('Immutable source reference changed')
            d.execute('INSERT OR IGNORE INTO evidence VALUES(?,?)',(ref.reference_id,text))

    def event(self,case_id,stage,status,detail):
        if status not in STATUSES:raise ValueError('Explicit stage classification required')
        with self.db() as d:d.execute('INSERT INTO events(case_id,stage,status,detail,created) VALUES(?,?,?,?,?)',(case_id,stage,status,canonical(detail),utc()))

    def reserve(self,case_id,inputs,prefect_id):
        uuid.UUID(case_id);digest=sha(inputs)
        with self.db() as d:
            d.execute('BEGIN IMMEDIATE');same=d.execute('SELECT * FROM jobs WHERE id=?',(case_id,)).fetchone()
            if same and same['input_sha']!=digest:raise ValueError('Case identity reused with changed inputs')
            old=same or d.execute('SELECT * FROM jobs WHERE input_sha=?',(digest,)).fetchone()
            if old:return dict(old)
            d.execute('INSERT INTO jobs VALUES(?,?,?,?,?,?,?)',(case_id,digest,canonical(inputs),'RUNNING',prefect_id,None,utc()))
        return None

    def finish(self,case_id,state,result):
        if state not in {'COMPLETED','FAILED','OUTCOME_UNKNOWN'}:raise ValueError('Invalid durable job state')
        with self.db() as d:d.execute('UPDATE jobs SET state=?,result=? WHERE id=?',(state,canonical(result),case_id))

    def decision(self,graph_id,input_sha,decision,actor,reason):
        uuid.UUID(graph_id)
        if not re.fullmatch('[0-9a-f]{64}',input_sha) or decision not in {'APPROVE_VERIFICATION_ONLY','REJECT'}:
            raise ValueError('Hash-bound limited decision required')
        if actor not in {'AUTHORIZED_TASK_OPERATOR','LOCAL_OWNER','CONTROLLED_TEST_OPERATOR'}:raise ValueError('Unsupported decision authority')
        if not 5<=len(reason)<=800:raise ValueError('Bounded reason required')
        ident=str(uuid.uuid4())
        with self.db() as d:d.execute('INSERT INTO decisions VALUES(?,?,?,?,?,?,?)',(ident,graph_id,input_sha,decision,actor,reason,utc()))
        return ident

    def get_decision(self,ident,graph_id,input_sha):
        with self.db() as d:r=d.execute('SELECT * FROM decisions WHERE id=? AND graph_id=? AND input_sha=?',(ident,graph_id,input_sha)).fetchone()
        if not r:raise PermissionError('Approval is missing or bound to another source/input hash')
        return dict(r)

    def claim(self,task_id,worker,laptop_online=False,kind='MATLAB'):
        if worker not in {'desktop','laptop'} or kind not in {'MATLAB','ANSYS'}:raise ValueError('Reviewed execution host/type required')
        if kind=='ANSYS' and worker!='desktop':raise PermissionError('ANSYS is desktop-only')
        selected='laptop' if kind=='MATLAB' and laptop_online else 'desktop'
        if worker!=selected:raise PermissionError('Only the selected pre-start host may claim')
        with self.db() as d:
            d.execute('BEGIN IMMEDIATE');old=d.execute('SELECT * FROM execution_claims WHERE task_id=?',(task_id,)).fetchone()
            if old:raise RuntimeError('Existing ownership, including UNKNOWN, prohibits automatic rerun')
            d.execute('INSERT INTO execution_claims VALUES(?,?,?,?,?)',(task_id,worker,'CLAIMED',1,utc()))
        return {'task_id':task_id,'owner':worker,'state':'CLAIMED','epoch':1}

    def transition_claim(self,task_id,worker,epoch,state):
        if state not in {'RUNNING','COMPLETED','FAILED','OUTCOME_UNKNOWN'}:raise ValueError('Invalid execution state')
        with self.db() as d:
            d.execute('BEGIN IMMEDIATE');r=d.execute('SELECT * FROM execution_claims WHERE task_id=?',(task_id,)).fetchone()
            if not r or r['owner']!=worker or r['epoch']!=epoch:raise PermissionError('Stale/wrong execution owner')
            allowed={'CLAIMED':{'RUNNING','OUTCOME_UNKNOWN','FAILED'},'RUNNING':{'COMPLETED','FAILED','OUTCOME_UNKNOWN'},'OUTCOME_UNKNOWN':{'COMPLETED','FAILED'}}
            if state not in allowed.get(r['state'],set()):raise ValueError('Illegal execution transition')
            d.execute('UPDATE execution_claims SET state=?,updated=? WHERE task_id=?',(state,utc(),task_id))

    def snapshot(self):
        with self.db() as d:
            jobs=[{k:r[k] for k in ['id','input_sha','state','prefect_id','created']} for r in d.execute('SELECT * FROM jobs ORDER BY created DESC LIMIT 30')]
            events=[dict(r) for r in d.execute('SELECT * FROM events ORDER BY seq DESC LIMIT 80')]
            pending=[dict(r) for r in d.execute('SELECT task_id,owner,state,epoch,updated FROM execution_claims ORDER BY updated DESC LIMIT 20')]
        return {'observed_at':utc(),'jobs':jobs,'events':events,'execution_ownership':pending,'database_boundary':'Local fixed-drive WAL only; API operations, never shared SQLite files'}
