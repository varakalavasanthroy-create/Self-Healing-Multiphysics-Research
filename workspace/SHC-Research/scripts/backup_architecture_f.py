"""Approved HDD backup; streaming ZIP64 and consistent SQLite backup API."""
import hashlib
from contextlib import closing
import json
from pathlib import Path
import shutil
import sqlite3
import sys
import uuid
import zipfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.architecture_state import BASE,utc

def stream_hash(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(4*1024**2),b''):h.update(block)
    return h.hexdigest()

def main():
    approved=Path('D:/SHC-Research-Backups/Architecture-F').resolve();approved.mkdir(parents=True,exist_ok=True)
    run=approved/('backup-'+str(uuid.uuid4()));run.mkdir(exist_ok=False)
    if not run.resolve().is_relative_to(approved):raise ValueError('Backup destination escaped approved directory')
    if shutil.disk_usage(approved).free<10*1024**3:raise RuntimeError('Insufficient approved backup disk space')
    snapshot=run/'sqlite';snapshot.mkdir();integrity=[];db_sources=list((BASE/'private').glob('*.sqlite'))
    for src in db_sources:
        dst=snapshot/src.name
        with closing(sqlite3.connect(src,timeout=15)) as source:
            with closing(sqlite3.connect(dst)) as target:source.backup(target)
        with closing(sqlite3.connect(dst)) as d:
            check=d.execute('PRAGMA integrity_check').fetchone()[0]
        if check!='ok':raise RuntimeError('SQLite snapshot integrity failed')
        integrity.append({'database':src.name,'integrity_check':check,'backup_sha256':stream_hash(dst)})
    changed=json.loads((BASE/'CHANGE_MANIFEST.json').read_text());files={}
    for item in changed['modified_preexisting_files']+changed['new_source_files']:
        p=ROOT/item['path'];files['project/'+item['path']]=p
    files['project/scripts/backup_architecture_f.py']=Path(__file__)
    cfg=ROOT/'deployment/phone_research/v20261108_01/config.json';files['project/'+cfg.relative_to(ROOT).as_posix()]=cfg
    for p in BASE.rglob('*'):
        if not p.is_file() or '__pycache__' in p.parts or p.suffix in {'.sqlite','.sqlite-wal','.sqlite-shm','.lock'} or p.name.endswith(('.sqlite-wal','.sqlite-shm')):continue
        files['project/'+p.relative_to(ROOT).as_posix()]=p
    for p in snapshot.glob('*.sqlite'):files['consistent-sqlite/'+p.name]=p
    frozen=json.loads((BASE/'SOURCE_BASELINE.json').read_text());before=Path(frozen['backup']);files['baseline-before/'+before.name]=before
    sourcebase=ROOT/'research/evidence_workflow/v20261108_01/sources';bundle=json.loads((sourcebase/'accepted_evidence.json').read_text(encoding='utf-8'));files['project/'+(sourcebase/'accepted_evidence.json').relative_to(ROOT).as_posix()]=sourcebase/'accepted_evidence.json'
    for paper in bundle['papers']:
        for field in ['full_text_path','extracted_text_path']:
            if paper.get(field):files['project/'+paper[field]]=ROOT/paper[field]
    env=ROOT/'.venv-coordinator'
    for p in env.rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts:files['coordinator-environment/'+p.relative_to(env).as_posix()]=p
    standalone=Path('C:/Users/Admin/AppData/Local/Python/pythoncore-3.12-64')
    for p in standalone.rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts:files['standalone-python/'+p.relative_to(standalone).as_posix()]=p
    modelroot=Path.home()/'.ollama/models';modelmanifest=modelroot/'manifests/registry.ollama.ai/library/qwen3/4b'
    benchmark=json.loads((BASE/'LOCAL_MODEL_BENCHMARK.json').read_text(encoding='utf-8'))
    if not modelmanifest.is_file():raise FileNotFoundError('Verified local model manifest missing')
    descriptor=json.loads(modelmanifest.read_text())
    # Ollama0.40 keeps the original registry manifest as a content-addressed layer.
    # The local wrapper's byte hash is therefore distinct from the API tag digest.
    original=[x for x in descriptor['layers'] if x['mediaType']=='application/vnd.docker.distribution.manifest.v2+json' and x['digest']=='sha256:'+benchmark['model']['digest']]
    if stream_hash(modelmanifest)!=benchmark['model']['digest'] and len(original)!=1:raise RuntimeError('Verified original registry manifest identity changed')
    files['ollama-model/'+modelmanifest.relative_to(modelroot).as_posix()]=modelmanifest
    for layer in [descriptor['config'],*descriptor['layers']]:
        algorithm,digest=layer['digest'].split(':')
        if algorithm!='sha256' or len(digest)!=64 or any(x not in '0123456789abcdef' for x in digest):raise ValueError('Invalid verified model layer')
        blob=modelroot/'blobs'/('sha256-'+digest)
        if not blob.is_file():raise FileNotFoundError('Verified local model layer absent')
        files['ollama-model/'+blob.relative_to(modelroot).as_posix()]=blob
    archive=run/'architecture-f.zip';manifest={};total=sum(p.stat().st_size for p in files.values());print('Backup source files',len(files),'bytes',total,flush=True)
    if shutil.disk_usage(approved).free<total+1024**3:raise RuntimeError('Insufficient worst-case backup space; no compression-ratio assumption')
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True) as z:
        for index,(name,p) in enumerate(sorted(files.items())):
            if name.startswith('ollama-model/blobs/') and p.stat().st_size>100*1024**2:
                info=zipfile.ZipInfo(name);info.compress_type=zipfile.ZIP_STORED
            else:info=zipfile.ZipInfo(name);info.compress_type=zipfile.ZIP_DEFLATED
            h=hashlib.sha256();size=0
            with p.open('rb') as source,z.open(info,'w',force_zip64=True) as target:
                for block in iter(lambda:source.read(4*1024**2),b''):target.write(block);h.update(block);size+=len(block)
            manifest[name]={'sha256':h.hexdigest(),'bytes':size}
            if name.startswith('ollama-model/blobs/sha256-') and h.hexdigest()!=Path(name).name.removeprefix('sha256-'):raise RuntimeError('Verified model blob checksum mismatch')
            if index%150==0 or size>100*1024**2:print('Archived',index+1,'/',len(files),name,size,flush=True)
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
    print('Verifying every archived entry against recorded stream SHA256',flush=True)
    with zipfile.ZipFile(archive) as z:
        for name,expected in manifest.items():
            h=hashlib.sha256()
            with z.open(name) as source:
                for block in iter(lambda:source.read(4*1024**2),b''):h.update(block)
            if h.hexdigest()!=expected['sha256']:raise RuntimeError('Archive content verification failed')
    # Restore database snapshots to separate local test copies; no live state is replaced.
    restored=run/'restore-check';restored.mkdir()
    for src in snapshot.glob('*.sqlite'):
        dst=restored/src.name
        with closing(sqlite3.connect(src)) as source,closing(sqlite3.connect(dst)) as target:source.backup(target)
        with closing(sqlite3.connect(dst)) as db:
            if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise RuntimeError('Restored SQLite invalid')
    sys.path.insert(0,str(ROOT/'deployment/ai_failover/v20261107_01/scripts'))
    from common import dpapi
    key=BASE/'private/owner-review-key.dpapi';assert len(dpapi(key.read_bytes()))>=32
    result={'execution_id':'architecture_f_20261108_01','observed_at':utc(),'archive':str(archive),'archive_sha256':stream_hash(archive),'archive_bytes':archive.stat().st_size,
        'entries_verified':len(manifest),'all_entry_stream_hashes_verified':True,'consistent_sqlite':integrity,'separate_restored_sqlite_integrity':'PASSED','owner_review_dpapi_round_trip':'PASSED_NO_SECRET_OUTPUT',
        'new_local_model_weights_and_independent_python_coordinator_included':True,'scope':'Host-specific project/evidence/new-coordinator/model backup. Existing application credentials/settings backups remain separate. Not a full Windows machine image or proof of cold reboot recovery.'}
    (run/'BACKUP_RESULT.json').write_text(json.dumps(result,indent=2));(BASE/'BACKUP_RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2),flush=True)

if __name__=='__main__':main()
