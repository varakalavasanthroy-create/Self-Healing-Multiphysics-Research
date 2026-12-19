"""Scoped approved-HDD checkpoint; no application credentials or live WAL copying."""
import hashlib,json,sqlite3,sys,zipfile,uuid,shutil
from pathlib import Path
from contextlib import closing
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def main():
    approved=Path('D:/SHC-Research-Backups').resolve()
    if not approved.is_dir():raise RuntimeError('Approved backup HDD unavailable')
    dest=approved/'Literature'/('master14-'+str(uuid.uuid4()))
    if not dest.resolve().is_relative_to(approved):raise RuntimeError('Destination escapes approved backup root')
    dest.mkdir(parents=True,exist_ok=False)
    if shutil.disk_usage(dest).free<2*1024**3:raise RuntimeError('Backup space guard refused')
    database=ROOT/'research/evidence_workflow/v20261108_01/research.sqlite';snapshot=dest/'research.snapshot.sqlite'
    with closing(sqlite3.connect(database,timeout=15)) as src,closing(sqlite3.connect(snapshot)) as dst:src.backup(dst)
    with closing(sqlite3.connect(snapshot)) as db:
        if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise RuntimeError('Snapshot integrity failed')
    files={}
    for rel in ['research/literature/v20261108_corpus_01','research/literature/v20261109_master_01']:
        for p in (ROOT/rel).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix not in {'.sqlite','.sqlite-wal','.sqlite-shm','.lock'}:
                if p.stat().st_size>100*1024**2:raise RuntimeError('Unexpected oversized evidence artifact')
                files['project/'+p.relative_to(ROOT).as_posix()]=p
    for pattern in ['scripts/*corpus*.py','scripts/*literature*.py','scripts/*capillary*.py','scripts/*master14*.py','scripts/reproduce_recovered_papers.py','shc/literature*.py','shc/corpus_review.py','matlab/*Literature*.m','matlab/literature*.m','tests/*corpus*.py','tests/*literature*.py','tests/test_paper_reproduction.py','scripts/architecture_dashboard.py']:
        for p in ROOT.glob(pattern):
            if p.is_file():files['project/'+p.relative_to(ROOT).as_posix()]=p
    files['consistent-sqlite/research.sqlite']=snapshot
    for rel in ['shc/capillary_screen.py','tests/test_capillary_screen.py']:
        files['project/'+rel]=ROOT/rel
    for name in ['POST_RESTART_HEALTH_JOB.json','NATIVE_RECOVERY_FINAL.json','OUTBOUND_RESTART_TEST.json','SESSION_INSPECT_AFTER_RESTART.json','LOCAL_MEMORY_RETRIEVAL_RESULT.json','NATIVE_RECOVERY_RUNBOOK.md','MEMORY_INDEX_SHC_RESEARCH.log','MEMORY_INDEX_FAILOVER.log']:
        p=ROOT/'research/telegram_repair/v20261109_01'/name
        if p.is_file():files['project/'+p.relative_to(ROOT).as_posix()]=p
    archive=dest/'master14-evidence.zip';manifest={}
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True) as z:
        for name,p in sorted(files.items()):
            before=sha(p);z.write(p,name)
            if sha(p)!=before:raise RuntimeError('Evidence changed during checkpoint: '+name)
            manifest[name]={'sha256':before,'bytes':p.stat().st_size}
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:raise RuntimeError('ZIP CRC failure')
        for name,entry in manifest.items():
            with z.open(name) as f:
                h=hashlib.sha256()
                for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
            if h.hexdigest()!=entry['sha256']:raise RuntimeError('Backup content hash failure')
        restored=dest/'restore-check.sqlite'
        with z.open('consistent-sqlite/research.sqlite') as src,restored.open('xb') as dst:shutil.copyfileobj(src,dst)
    with closing(sqlite3.connect(restored)) as db:
        if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise RuntimeError('Restored database failed integrity')
    record={'execution_id':'master14_20261109','observed_at':datetime.now(timezone.utc).isoformat(),'status':'VERIFIED','archive':str(archive),'sha256':sha(archive),'bytes':archive.stat().st_size,'entries_verified':len(manifest),'database_snapshot_integrity':'ok','archive_database_restore_integrity':'ok','scope':'Completed literature/mathematical evidence and new source only. Native solver archives and original application credential backups remain separate.'}
    (dest/'BACKUP_RESULT.json').write_text(json.dumps(record,indent=2))
    (ROOT/'research/literature/v20261109_master_01/BACKUP_RESULT.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2))
if __name__=='__main__':main()
