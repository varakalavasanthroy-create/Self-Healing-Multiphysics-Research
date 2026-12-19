"""Restricted immutable references, safe byte validation and page provenance."""
from __future__ import annotations
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import time
import uuid
import psutil
from shc.desktop_health import ROOT,utc

TELEGRAM_LIMIT=20*1024**2
DASHBOARD_LIMIT=100*1024**2
SAFE_NAME=re.compile(r'^[A-Za-z0-9][A-Za-z0-9._ ()-]{0,115}\.(pdf|png|jpe?g)$',re.I)


class ReferenceStore:
    def __init__(self,database,directory,parser_python=None):
        self.database=Path(database);self.directory=Path(directory).resolve()
        self.directory.mkdir(parents=True,exist_ok=True)
        self.parser_python=Path(parser_python or ROOT/'.venv-monitor/Scripts/python.exe')
        with self.db() as d:d.executescript('''
          CREATE TABLE IF NOT EXISTS research_references(id TEXT PRIMARY KEY,receipt_key TEXT UNIQUE NOT NULL,sha256 TEXT NOT NULL,original_name TEXT NOT NULL,relative_file TEXT NOT NULL,source TEXT NOT NULL,status TEXT NOT NULL,metadata TEXT,created TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS reference_events(seq INTEGER PRIMARY KEY,reference_id TEXT,state TEXT NOT NULL,created TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS reference_pages(reference_id TEXT,page INTEGER,text TEXT NOT NULL,sha256 TEXT NOT NULL,status TEXT NOT NULL,PRIMARY KEY(reference_id,page));
          CREATE TABLE IF NOT EXISTS reference_proposals(reference_id TEXT PRIMARY KEY,result TEXT NOT NULL,created TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS reference_proposal_history(seq INTEGER PRIMARY KEY,reference_id TEXT NOT NULL,result TEXT NOT NULL,created TEXT NOT NULL);
          CREATE TRIGGER IF NOT EXISTS journal_reference_proposal BEFORE UPDATE ON reference_proposals BEGIN INSERT INTO reference_proposal_history(reference_id,result,created) VALUES(OLD.reference_id,OLD.result,OLD.created); END;
          CREATE TRIGGER IF NOT EXISTS preserve_reference_proposal BEFORE DELETE ON reference_proposals BEGIN SELECT RAISE(ABORT,'Analysis history must be retained'); END;
          CREATE TRIGGER IF NOT EXISTS immutable_reference_proposal_history BEFORE UPDATE ON reference_proposal_history BEGIN SELECT RAISE(ABORT,'Analysis history is immutable'); END;
          CREATE TRIGGER IF NOT EXISTS preserve_reference_proposal_history BEFORE DELETE ON reference_proposal_history BEGIN SELECT RAISE(ABORT,'Analysis history is preserved'); END;
          CREATE TRIGGER IF NOT EXISTS immutable_reference_identity BEFORE UPDATE OF id,receipt_key,sha256,original_name,relative_file,source ON research_references BEGIN SELECT RAISE(ABORT,'Immutable reference identity'); END;
          CREATE TRIGGER IF NOT EXISTS preserve_reference_identity BEFORE DELETE ON research_references BEGIN SELECT RAISE(ABORT,'References are preserved'); END;
          CREATE TRIGGER IF NOT EXISTS immutable_reference_pages BEFORE UPDATE ON reference_pages BEGIN SELECT RAISE(ABORT,'Extracted pages are preserved'); END;
          CREATE TRIGGER IF NOT EXISTS preserve_reference_pages BEFORE DELETE ON reference_pages BEGIN SELECT RAISE(ABORT,'Extracted pages are preserved'); END;
        ''')

    @contextmanager
    def db(self):
        d=sqlite3.connect(self.database,timeout=15);d.row_factory=sqlite3.Row
        try:
            d.execute('PRAGMA journal_mode=WAL')
            with d:yield d
        finally:d.close()

    def receive(self,filename,data,source,receipt_key):
        if source not in {'telegram','desktop_upload','CONTROLLED_TEST'}:raise ValueError('Unsupported reference source')
        if not isinstance(filename,str) or not SAFE_NAME.fullmatch(filename) or any(c in filename for c in ['/', '\\', ':','\x00']):raise ValueError('Unsafe or unsupported filename')
        if not isinstance(data,bytes) or not 0<len(data)<=(DASHBOARD_LIMIT if source=='desktop_upload' else TELEGRAM_LIMIT):raise ValueError('Attachment byte limit exceeded or empty content')
        if not isinstance(receipt_key,str) or not 5<=len(receipt_key)<=160:raise ValueError('Stable attachment identity required')
        kind=filename.rsplit('.',1)[1].lower()
        magic='pdf' if data.startswith(b'%PDF-') else 'png' if data.startswith(b'\x89PNG\r\n\x1a\n') else 'jpg' if data.startswith(b'\xff\xd8\xff') else None
        if magic is None or (kind not in {'jpg','jpeg'} and magic!=kind) or (kind in {'jpg','jpeg'} and magic!='jpg'):raise ValueError('Declared file type does not match actual content')
        sha=hashlib.sha256(data).hexdigest()
        if shutil.disk_usage(self.directory).free-len(data)<20*1024**3:raise RuntimeError('20GiB disk reserve required')
        with self.db() as d:
            d.execute('BEGIN IMMEDIATE')
            previous=d.execute('SELECT * FROM research_references WHERE receipt_key=?',(receipt_key,)).fetchone()
            if previous:
                if previous['sha256']!=sha:raise ValueError('Attachment identity reused with changed content')
                return {**dict(previous),'duplicate':True}
            ident=str(uuid.uuid4());folder=self.directory/ident;folder.mkdir(exist_ok=False)
            path=folder/('original.'+('jpg' if kind=='jpeg' else kind))
            with path.open('xb') as f:f.write(data);f.flush();__import__('os').fsync(f.fileno())
            d.execute('INSERT INTO research_references VALUES(?,?,?,?,?,?,?,?,?)',(ident,receipt_key,sha,filename,str(path.relative_to(self.directory)),source,'STORED_PENDING_VALIDATION',None,utc()))
            d.execute('INSERT INTO reference_events(reference_id,state,created) VALUES(?,?,?)',(ident,'STORED_PENDING_VALIDATION',utc()))
        result_path=folder/'parsed.json';log_path=folder/'parser.log'
        with self.db() as d:d.execute("UPDATE research_references SET status='PARSING' WHERE id=?",(ident,))
        try:
            with log_path.open('wb') as log:
                child=subprocess.Popen([str(self.parser_python),'-m','shc.reference_parser',str(path),kind,str(result_path)],
                    cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
                start=time.monotonic()
                while child.poll() is None:
                    try:rss=psutil.Process(child.pid).memory_info().rss
                    except psutil.Error:rss=0
                    if time.monotonic()-start>60 or rss>2*1024**3:
                        child.kill();child.wait(timeout=5);raise RuntimeError('Owned parser exceeded60s/2GiB budget')
                    time.sleep(.1)
            if child.returncode or not result_path.is_file():raise ValueError('Parser rejected document; inspect local report')
            result=json.loads(result_path.read_text(encoding='utf-8'))
            if hashlib.sha256(path.read_bytes()).hexdigest()!=sha:raise RuntimeError('Stored reference checksum changed')
            with self.db() as d:
                for page in result.get('pages',[]):
                    d.execute('INSERT INTO reference_pages VALUES(?,?,?,?,?)',(ident,page['page'],page['text'],page['text_sha256'],'UNREVIEWED_MACHINE_EXTRACTION'))
                summary={k:v for k,v in result.items() if k!='pages'}
                d.execute("UPDATE research_references SET status='STORED_AND_CONTENT_VERIFIED',metadata=? WHERE id=?",(json.dumps(summary),ident))
                d.execute('INSERT INTO reference_events(reference_id,state,created) VALUES(?,?,?)',(ident,'STORED_AND_CONTENT_VERIFIED',utc()))
            return {'reference_id':ident,'sha256':sha,'filename':filename,'status':'STORED_AND_CONTENT_VERIFIED','metadata':summary,'duplicate':False,
                    'acknowledgement':'File received after successful storage and content validation; scientific evidence remains unreviewed'}
        except Exception as error:
            with self.db() as d:
                d.execute("UPDATE research_references SET status='REJECTED_QUARANTINED',metadata=? WHERE id=?",(json.dumps({'error_type':type(error).__name__,'reason':str(error)[:400]}),ident))
                d.execute('INSERT INTO reference_events(reference_id,state,created) VALUES(?,?,?)',(ident,'REJECTED_QUARANTINED',utc()))
            raise

    def snapshot(self):
        with self.db() as d:
            rows=[dict(r) for r in d.execute('SELECT id,original_name,sha256,source,status,metadata,created FROM research_references ORDER BY created DESC LIMIT 50')]
            for row in rows:
                proposal=d.execute('SELECT result FROM reference_proposals WHERE reference_id=?',(row['id'],)).fetchone()
                row['analysis_status']=json.loads(proposal[0]).get('status') if proposal else 'NOT_YET_STARTED'
            return rows

    def search(self,query,limit=5):
        if not isinstance(query,str) or not 1<=len(query)<=200 or not 1<=limit<=10:raise ValueError('Bounded reference query required')
        literal=query.replace('\\','\\\\').replace('%','\\%').replace('_','\\_')
        with self.db() as d:
            rows=d.execute("SELECT p.reference_id,p.page,p.text,p.sha256,r.sha256 AS original_sha,r.relative_file,r.original_name FROM reference_pages p JOIN research_references r ON r.id=p.reference_id WHERE p.text LIKE ? ESCAPE '\\' LIMIT ?",('%'+literal+'%',limit)).fetchall()
        result=[]
        for row in rows:
            source=(self.directory/row['relative_file']).resolve();text=row['text'];offset=max(0,text.casefold().find(query.casefold())-100)
            if not source.is_relative_to(self.directory):raise ValueError('Stored source path escapes reference directory')
            if hashlib.sha256(text.encode('utf-8')).hexdigest()!=row['sha256']:raise RuntimeError('Extracted page checksum changed')
            result.append({'reference_id':row['reference_id'],'page':row['page'],'source_sha256':row['original_sha'],
                'text_sha256':row['sha256'],'excerpt':text[offset:offset+1200],
                'source_integrity_verified':hashlib.sha256(source.read_bytes()).hexdigest()==row['original_sha'],
                'evidence_status':'UNREVIEWED_REFERENCE; NOT AN APPROVED TARGET PARAMETER'})
        return result

    def details(self,reference_id):
        uuid.UUID(reference_id)
        with self.db() as d:
            record=d.execute('SELECT * FROM research_references WHERE id=?',(reference_id,)).fetchone()
            if not record:raise ValueError('Unknown reference')
            pages=[{'page':r['page'],'text_sha256':r['sha256'],'excerpt':r['text'][:2500],'evidence_status':r['status']}
                for r in d.execute('SELECT * FROM reference_pages WHERE reference_id=? ORDER BY page LIMIT 10',(reference_id,))]
            result=d.execute('SELECT result FROM reference_proposals WHERE reference_id=?',(reference_id,)).fetchone()
        path=(self.directory/record['relative_file']).resolve()
        if not path.is_relative_to(self.directory):raise ValueError('Stored source path escapes reference directory')
        return {'reference_id':reference_id,'sha256':record['sha256'],'original_name':record['original_name'],
            'source_integrity_verified':path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==record['sha256'],
            'storage_status':record['status'],'metadata':json.loads(record['metadata']) if record['metadata'] else None,
            'pages':pages,'analysis':json.loads(result[0]) if result else None,
            'scope':'Original supporting reference data; extracted equations/values are not adopted target parameters'}
