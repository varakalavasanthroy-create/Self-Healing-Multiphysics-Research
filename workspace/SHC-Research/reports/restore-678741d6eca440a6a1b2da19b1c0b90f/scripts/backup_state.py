"""Consistent SQLite snapshots and immutable validated attempts to approved HDD."""
import datetime,hashlib,json,sqlite3,time,uuid,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DEST=Path('D:/SHC-Research-Backups')

def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    identity=uuid.uuid4().hex
    stage=ROOT/'backups'/('snapshot-'+identity);stage.mkdir(parents=True)
    entries={};integrity={};times={}
    databases=['cases/registry.sqlite','.prefect/prefect.db']
    if (ROOT/'cases/analytical-jobs.sqlite').exists():databases.append('cases/analytical-jobs.sqlite')
    for relative in databases:
        source=ROOT/relative
        if not source.exists():raise FileNotFoundError(source)
        copy=stage/relative;copy.parent.mkdir(parents=True,exist_ok=True)
        deadline=time.monotonic()+60
        def progress(status,remaining,total):
            if time.monotonic()>deadline:raise TimeoutError('SQLite backup deadline')
        with sqlite3.connect(source.as_uri()+'?mode=ro',uri=True) as src,sqlite3.connect(copy) as dst:
            src.backup(dst,pages=128,progress=progress,sleep=.1)
            verdict=dst.execute('PRAGMA integrity_check').fetchall()
            if verdict!=[('ok',)]:raise ValueError('Invalid SQLite snapshot')
        integrity[relative]='ok';times[relative]=datetime.datetime.now().astimezone().isoformat()
        entries[relative]=copy
    for marker in (ROOT/'results').rglob('validated.json'):
        # Only attempts already carrying validation evidence are included.
        for p in marker.parent.rglob('*'):
            if p.is_file() and not p.is_symlink():entries[p.relative_to(ROOT).as_posix()]=p
    # Analytical verification is distinct from physical validation. Preserve
    # both completed runs and failed attempts under their original status.
    for category in ('analytical-import','matlab18'):
        for marker in (ROOT/'results'/category).glob('*/state.json'):
            state=json.loads(marker.read_text())
            if state.get('status') not in ('COMPLETED','FAILED'):continue
            for p in marker.parent.rglob('*'):
                if p.is_file() and not p.is_symlink():entries[p.relative_to(ROOT).as_posix()]=p
    DEST.mkdir(parents=True,exist_ok=True);target=DEST/('state-'+identity+'.zip');manifest={}
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
        for name,p in entries.items():
            before=digest(p);z.write(p,name)
            if digest(p)!=before:raise RuntimeError('File changed during backup: '+name)
            manifest[name]=before
        z.writestr('BACKUP_MANIFEST.json',json.dumps(manifest))
    restore=ROOT/'reports'/('state-restore-'+identity);restore.mkdir()
    with zipfile.ZipFile(target) as z:
        for name,expected in manifest.items():
            out=(restore/name).resolve()
            if not out.is_relative_to(restore.resolve()):raise ValueError('Unsafe archive path')
            out.parent.mkdir(parents=True,exist_ok=True)
            with z.open(name) as source,out.open('wb') as dest:
                import shutil
                shutil.copyfileobj(source,dest)
            if digest(out)!=expected:raise ValueError('Restore mismatch')
    for relative in integrity:
        with sqlite3.connect((restore/relative).as_uri()+'?mode=ro',uri=True) as db:
            if db.execute('PRAGMA integrity_check').fetchall()!=[('ok',)]:raise ValueError('Restored DB invalid')
    report={'status':'WORKING','backup':str(target),'restore':str(restore),'files':len(manifest),
        'sqlite_integrity':integrity,'snapshot_times':times,
        'limits':'Each database is individually consistent; snapshots are not a cross-database transaction. Includes old validated solver attempts and terminal analytical attempts, preserving their actual success/failure and scientific scope. No live service was restored or replaced.'}
    (ROOT/'reports/state-backup-restore.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))

if __name__=='__main__':main()
