"""Archive this version's raw numerical evidence to the approved HDD; verify restore."""
import datetime as dt
import hashlib
import json
from pathlib import Path
import uuid
import zipfile

ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'research/engineering/v20261106_01'
DEST=Path('D:/SHC-Research-Backups')

def main():
    DEST.mkdir(exist_ok=True)
    identity=uuid.uuid4().hex;target=DEST/('engineering-'+identity+'.zip');restore=ROOT/'reports'/('engineering-restore-'+identity)
    paths=[p for p in PACKAGE.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    paths += [ROOT/'scripts'/n for n in ['prepare_engineering_audit.py','run_engineering_checks.py','backup_engineering_evidence.py']]
    manifest={}
    with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for p in sorted(paths):
            if p.is_symlink() or p.suffix.lower() in {'.pem','.key','.p12','.db','.sqlite'} or p.name.startswith('.env'):raise ValueError('Unexpected private/runtime artifact')
            name=p.relative_to(ROOT).as_posix()
            with p.open('rb') as f:
                digest=hashlib.file_digest(f,'sha256').hexdigest()
            manifest[name]=digest;archive.write(p,name)
        archive.writestr('ENGINEERING_ARCHIVE_MANIFEST.json',json.dumps(manifest,indent=2))
    restore.mkdir(parents=True,exist_ok=False)
    for_root=restore.resolve()
    with zipfile.ZipFile(target) as archive:
        for name,expected in manifest.items():
            out=(restore/name).resolve()
            if not out.is_relative_to(for_root):raise ValueError('Unsafe archive entry')
            out.parent.mkdir(parents=True,exist_ok=True)
            with archive.open(name) as src,out.open('wb') as dst:
                import shutil
                shutil.copyfileobj(src,dst)
            with out.open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
            if actual!=expected:raise ValueError('Restored evidence checksum mismatch')
    with target.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    receipt=dict(status='CHECKSUM_VERIFIED_RESTORE_PASSED',created_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
      archive=str(target),archive_sha256=digest,archive_bytes=target.stat().st_size,restored_to=str(restore),files=len(manifest),
      scope='Engineering version including all raw solver outputs, reports, papers, plots, dashboard and3 new project scripts; original model source is in pre-change source backup',
      previous_source_backup=json.loads((ROOT/'reports/backup-restore.json').read_text()))
    (ROOT/'reports'/('engineering-backup-'+identity+'.json')).write_text(json.dumps(receipt,indent=2))
    (ROOT/'reports/engineering-backup-latest.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
