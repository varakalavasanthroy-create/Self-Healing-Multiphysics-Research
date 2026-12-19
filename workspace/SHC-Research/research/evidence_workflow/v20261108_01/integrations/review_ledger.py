"""Authoritative, artifact-bound scientific review receipts and local decisions.

Separate tables in the existing research database, not a scientific-job queue.
Prefect still exclusively owns scientific execution. Receipts never approve an
artifact. An explicit offline local operator decision never enables a solver,
material law or CFD model. Human attribution uses the local Windows OS trust
boundary; it is not cryptographic proof that a human operated the keyboard.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import datetime
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
from uuid import UUID, uuid4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
DATABASE = HERE.parent/'research.sqlite'
STAGES = {'DISCOVERY','EXTRACTION','PHYSICS','MATLAB','STRUCTURAL','CFD','VALIDATION','OPTIMIZATION','REPORT'}


def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()


def canonical_uuid(value):
    if not isinstance(value,str) or str(UUID(value)) != value:
        raise ValueError('Canonical lowercase UUID required')
    return value


def sha(path):
    value=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):value.update(block)
    return value.hexdigest()


def operator_windows_user():
    account=getpass.getuser()
    domain=os.environ.get('USERDOMAIN')
    return domain+'\\'+account if domain else account


def _json(data):return json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False)


class ReviewLedger:
    def __init__(self,database=DATABASE,project_root=ROOT):
        self.database=Path(database).resolve()
        self.root=Path(project_root).resolve()
        if not self.database.is_file():raise ValueError('Existing authoritative research database required')
        with self.db() as con:
            if not con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='jobs'").fetchone():
                raise ValueError('Authoritative jobs table is required; no competing scheduler is created')
            con.executescript('''
              CREATE TABLE IF NOT EXISTS scientific_reviews(
                review_id TEXT PRIMARY KEY,
                case_id TEXT NOT NULL REFERENCES jobs(id),
                stage TEXT NOT NULL,
                artifact_path TEXT NOT NULL,
                artifact_sha256 TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('QUEUED','DELIVERING','DELIVERY_UNCERTAIN',
                  'DELIVERED_PENDING_HUMAN','HUMAN_APPROVED','HUMAN_REJECTED','INVALIDATED_ARTIFACT_CHANGED')),
                created_utc TEXT NOT NULL,
                delivery_started_utc TEXT,
                receipt_json TEXT,
                decision_json TEXT,
                UNIQUE(stage,artifact_sha256));
              CREATE TABLE IF NOT EXISTS scientific_review_events(
                id INTEGER PRIMARY KEY,
                review_id TEXT NOT NULL REFERENCES scientific_reviews(review_id),
                occurred_utc TEXT NOT NULL,
                kind TEXT NOT NULL,
                details_json TEXT NOT NULL);
              CREATE TRIGGER IF NOT EXISTS scientific_review_identity_immutable
                BEFORE UPDATE OF review_id,case_id,stage,artifact_path,artifact_sha256,created_utc ON scientific_reviews
                WHEN OLD.review_id IS NOT NEW.review_id OR OLD.case_id IS NOT NEW.case_id
                  OR OLD.stage IS NOT NEW.stage OR OLD.artifact_path IS NOT NEW.artifact_path
                  OR OLD.artifact_sha256 IS NOT NEW.artifact_sha256 OR OLD.created_utc IS NOT NEW.created_utc
                BEGIN SELECT RAISE(ABORT,'Scientific review identity is immutable'); END;
              CREATE TRIGGER IF NOT EXISTS scientific_review_no_delete
                BEFORE DELETE ON scientific_reviews
                BEGIN SELECT RAISE(ABORT,'Scientific review history cannot be deleted'); END;
              CREATE TRIGGER IF NOT EXISTS scientific_review_events_no_update
                BEFORE UPDATE ON scientific_review_events
                BEGIN SELECT RAISE(ABORT,'Scientific review events are append-only'); END;
              CREATE TRIGGER IF NOT EXISTS scientific_review_events_no_delete
                BEFORE DELETE ON scientific_review_events
                BEGIN SELECT RAISE(ABORT,'Scientific review events are append-only'); END;
            ''')

    @contextmanager
    def db(self):
        con=sqlite3.connect(self.database,timeout=15)
        con.row_factory=sqlite3.Row
        con.execute('PRAGMA foreign_keys=ON')
        try:
            with con:yield con
        finally:con.close()

    def artifact(self,path):
        raw=Path(path)
        candidate=Path(os.path.abspath(raw if raw.is_absolute() else self.root/raw))
        try:parts=candidate.relative_to(self.root).parts
        except ValueError as exc:raise ValueError('Artifact is outside the existing project') from exc
        checked=self.root
        for part in parts:
            checked=checked/part
            if checked.is_symlink() or (hasattr(checked,'is_junction') and checked.is_junction()):
                raise ValueError('Review artifacts cannot traverse symlinks or junctions')
        resolved=candidate.resolve(strict=True)
        if not resolved.is_file():raise ValueError('Review artifact must be a regular file')
        relative=resolved.relative_to(self.root).as_posix()
        return resolved,relative,sha(resolved)

    @staticmethod
    def event(con,ident,kind,details):
        con.execute('INSERT INTO scientific_review_events(review_id,occurred_utc,kind,details_json) VALUES(?,?,?,?)',
                    (ident,utc(),kind,_json(details)))

    def get(self,ident):
        canonical_uuid(ident)
        with self.db() as con:
            row=con.execute('SELECT * FROM scientific_reviews WHERE review_id=?',(ident,)).fetchone()
        if not row:raise ValueError('Unknown scientific review ID')
        return dict(row)

    def queue(self,case_id,stage,artifact_path):
        canonical_uuid(case_id)
        if stage not in STAGES:raise ValueError('Unknown scientific review stage')
        path,relative,digest=self.artifact(artifact_path)
        with self.db() as con:
            con.execute('BEGIN IMMEDIATE')
            if not con.execute('SELECT 1 FROM jobs WHERE id=?',(case_id,)).fetchone():
                raise ValueError('Review must reference an existing authoritative scientific case')
            row=con.execute('SELECT * FROM scientific_reviews WHERE stage=? AND artifact_sha256=?',(stage,digest)).fetchone()
            if row:
                if row['case_id']!=case_id or row['artifact_path']!=relative:
                    raise ValueError('Duplicate source hash/stage cannot be rebound to a different immutable identity')
                return dict(row)
            ident=str(uuid4())
            con.execute('INSERT INTO scientific_reviews(review_id,case_id,stage,artifact_path,artifact_sha256,status,created_utc) VALUES(?,?,?,?,?,?,?)',
                        (ident,case_id,stage,relative,digest,'QUEUED',utc()))
            self.event(con,ident,'QUEUED',{'case_id':case_id,'stage':stage,'artifact_path':relative,'artifact_sha256':digest})
        return self.get(ident)

    def checked_artifact(self,row):
        path,relative,digest=self.artifact(row['artifact_path'])
        if relative!=row['artifact_path'] or digest!=row['artifact_sha256']:
            raise ValueError('Artifact changed after review identity was established')
        return path

    @staticmethod
    def checked_receipt(receipt,row):
        if (not isinstance(receipt,dict) or receipt.get('http_status')!=202
                or receipt.get('schema_version')!=1 or receipt.get('scheduler')!='Prefect only'
                or receipt.get('received') is not True or receipt.get('valid') is not True
                or receipt.get('review_id')!=row['review_id']
                or receipt.get('artifact_sha256')!=row['artifact_sha256']
                or receipt.get('approval_granted') is not False
                or receipt.get('decision')!='PENDING_HUMAN_REVIEW'):
            raise ValueError('Receipt is not a verified 202 acknowledgment of this exact artifact')
        return {k:receipt.get(k) for k in ('http_status','received','valid','schema_version','review_id',
            'artifact_sha256','decision','approval_granted','scheduler')}

    def deliver(self,ident,*,sender=None):
        """Claim before one HTTP call. Never retry a DELIVERING/uncertain review."""
        if sender is None:
            try:from .configure_n8n_review import send_review
            except ImportError:
                sys.path.insert(0,str(HERE))
                from configure_n8n_review import send_review
            sender=send_review
        row=self.get(ident)
        try:self.checked_artifact(row)
        except (ValueError,OSError):
            with self.db() as con:
                if con.execute("UPDATE scientific_reviews SET status='INVALIDATED_ARTIFACT_CHANGED' WHERE review_id=? AND status='QUEUED'",(ident,)).rowcount:
                    self.event(con,ident,'ARTIFACT_INVALIDATED',{'reason':'Missing or changed artifact; no HTTP request sent'})
            raise
        if row['status'] in ('DELIVERED_PENDING_HUMAN','HUMAN_APPROVED','HUMAN_REJECTED'):
            self.checked_receipt(json.loads(row['receipt_json']),row)
            return row
        if row['status']!='QUEUED':
            raise RuntimeError('Existing delivery requires inspection; no automatic retry or duplicate receipt')
        with self.db() as con:
            con.execute('BEGIN IMMEDIATE')
            claimed=con.execute("UPDATE scientific_reviews SET status='DELIVERING',delivery_started_utc=? WHERE review_id=? AND status='QUEUED'",(utc(),ident)).rowcount
            if claimed!=1:raise RuntimeError('Review already claimed by another process; do not resubmit')
            self.event(con,ident,'DELIVERY_CLAIMED',{'automatic_retries':0,'side_effect':'n8n receipt only'})
        receipt=None
        try:
            receipt=sender(ident,row['artifact_sha256'])
            verified=self.checked_receipt(receipt,row)
            # Detect concurrent edits during the HTTP request, too.
            self.checked_artifact(row)
        except Exception as exc:
            details={'error_type':type(exc).__name__,'reason':'Outcome not accepted; no automatic retry or scientific approval'}
            if isinstance(receipt,dict):
                details['reported_receipt']={k:receipt.get(k) for k in ('http_status','review_id','artifact_sha256','decision','approval_granted')}
            with self.db() as con:
                con.execute("UPDATE scientific_reviews SET status='DELIVERY_UNCERTAIN' WHERE review_id=? AND status='DELIVERING'",(ident,))
                self.event(con,ident,'DELIVERY_UNCERTAIN',details)
            raise
        with self.db() as con:
            con.execute('BEGIN IMMEDIATE')
            changed=con.execute("UPDATE scientific_reviews SET status='DELIVERED_PENDING_HUMAN',receipt_json=? WHERE review_id=? AND status='DELIVERING'",(_json(verified),ident)).rowcount
            if changed!=1:raise RuntimeError('Review delivery ownership changed; inspect before any retry')
            self.event(con,ident,'RECEIPT_VERIFIED',verified)
        return self.get(ident)


def _record_local_decision(ledger,ident,decision,reviewer,reason,expected_sha256,*,actor_type,channel,windows_user):
    """Private local CLI boundary; not exposed as an MCP/agent/webhook tool."""
    if actor_type!='human' or channel!='interactive_local_cli':
        raise ValueError('An agent or webhook cannot approve a scientific review')
    if windows_user!=operator_windows_user():raise ValueError('Local operator account mismatch')
    if decision not in ('APPROVE','REJECT'):raise ValueError('Explicit APPROVE or REJECT decision required')
    if not isinstance(reviewer,str) or not 2<=len(reviewer.strip())<=160:raise ValueError('Named human reviewer required')
    if not isinstance(reason,str) or not 10<=len(reason.strip())<=2000:raise ValueError('Substantive local review reason required')
    if not re.fullmatch(r'[0-9a-f]{64}',expected_sha256 or ''):raise ValueError('Expected SHA-256 required')
    row=ledger.get(ident)
    if row['status']!='DELIVERED_PENDING_HUMAN':raise ValueError('Review must be delivered and still pending')
    ledger.checked_receipt(json.loads(row['receipt_json']),row)
    if expected_sha256!=row['artifact_sha256']:raise ValueError('Decision hash differs from the exact queued artifact')
    ledger.checked_artifact(row)
    record={'decision':decision,'reviewer':reviewer.strip(),'reason':reason.strip(),
            'actor_type':'human','channel':'interactive_local_cli','windows_user':windows_user,
            'artifact_sha256':expected_sha256,'reviewed_utc':utc(),'scope':'ARTIFACT_REVIEW_ONLY',
            'solver_or_material_law_enabled':False,
            'attribution_limit':'Local Windows OS trust boundary; not cryptographic proof of human action'}
    with ledger.db() as con:
        con.execute('BEGIN IMMEDIATE')
        changed=con.execute("UPDATE scientific_reviews SET status=?,decision_json=? WHERE review_id=? AND status='DELIVERED_PENDING_HUMAN'",('HUMAN_APPROVED' if decision=='APPROVE' else 'HUMAN_REJECTED',_json(record),ident)).rowcount
        if changed!=1:raise RuntimeError('Review decision already recorded or ownership changed')
        ledger.event(con,ident,'HUMAN_DECISION_RECORDED',record)
    return ledger.get(ident)


def public_record(row):
    result=dict(row)
    for key in ('receipt_json','decision_json'):
        if result.get(key):result[key.removesuffix('_json')]=json.loads(result.pop(key))
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest='command',required=True)
    p=commands.add_parser('queue');p.add_argument('--case-id',required=True);p.add_argument('--stage',required=True,choices=sorted(STAGES));p.add_argument('--artifact',required=True)
    p=commands.add_parser('deliver');p.add_argument('--review-id',required=True)
    p=commands.add_parser('show');p.add_argument('--review-id',required=True)
    p=commands.add_parser('human-decision');p.add_argument('--review-id',required=True);p.add_argument('--decision',choices=['APPROVE','REJECT'],required=True);p.add_argument('--reviewer',required=True);p.add_argument('--reason',required=True);p.add_argument('--expected-sha256',required=True)
    args=parser.parse_args();ledger=ReviewLedger()
    if args.command=='queue':result=ledger.queue(args.case_id,args.stage,args.artifact)
    elif args.command=='deliver':result=ledger.deliver(args.review_id)
    elif args.command=='show':result=ledger.get(args.review_id)
    else:
        if not sys.stdin.isatty() or not sys.stdout.isatty():
            raise SystemExit('Human decisions require an interactive local terminal; no unattended/agent approval')
        row=ledger.get(args.review_id);ledger.checked_artifact(row)
        print('Case:',row['case_id'],'Stage:',row['stage'])
        print('Artifact:',row['artifact_path'],'SHA-256:',row['artifact_sha256'])
        print('Review this exact file yourself. This decision enables no solver, law or CFD model.')
        phrase=args.decision+' '+args.review_id
        if input('Type '+phrase+' to record your decision: ').strip()!=phrase:
            raise SystemExit('Decision not recorded')
        result=_record_local_decision(ledger,args.review_id,args.decision,args.reviewer,args.reason,args.expected_sha256,
                 actor_type='human',channel='interactive_local_cli',windows_user=operator_windows_user())
    print(json.dumps(public_record(result),indent=2,allow_nan=False))


if __name__=='__main__':main()
