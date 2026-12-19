"""Versioned, hash-verified HDD snapshot; private state uses current-user DPAPI."""
import datetime
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import uuid
import zipfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'deployment/ai_failover/v20261107_01/scripts'))
from common import dpapi
from shc.desktop_health import BASE


def main():
    destination=Path('D:/SHC-Research-Backups/Research-Workflow-Phone');destination.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(destination).free<20*1024**3:raise RuntimeError('20GiB backup reserve required')
    user=os.environ['USERDOMAIN']+'\\'+os.environ['USERNAME']
    subprocess.run(['icacls',str(destination),'/inheritance:r','/grant:r',user+':(OI)(CI)F','SYSTEM:(OI)(CI)F'],check=True,capture_output=True)
    ident=uuid.uuid4().hex;target=destination/('research-phone-'+ident+'.zip')
    stage_parent=(BASE/'private').resolve()
    with tempfile.TemporaryDirectory(prefix='verified-backup-',dir=stage_parent) as temporary:
        stage=Path(temporary).resolve()
        if not stage.is_relative_to(stage_parent) or not stage.name.startswith('verified-backup-'):raise RuntimeError('Unsafe staging path')
        snapshots={}
        for label,source in {'phone.sqlite':BASE/'private/phone.sqlite','research.sqlite':ROOT/'research/evidence_workflow/v20261108_01/research.sqlite'}.items():
            output=stage/label
            with closing(sqlite3.connect(source.as_uri()+'?mode=ro',uri=True)) as src,closing(sqlite3.connect(output)) as dst:
                src.backup(dst)
                if dst.execute('PRAGMA integrity_check').fetchall()!=[('ok',)]:raise RuntimeError('SQLite snapshot invalid')
            snapshots[label]=output
        entries={}
        for folder in ['shc','scripts','workflows','tests','mcp','research/evidence_workflow/v20261108_01','deployment/phone_research/v20261108_01']:
            for p in (ROOT/folder).rglob('*'):
                if not p.is_file() or '__pycache__' in p.parts or 'private' in p.relative_to(ROOT).parts or p.suffix in {'.sqlite','.db'} or p.name.endswith(('-wal','-shm')):continue
                entries[p.relative_to(ROOT).as_posix()]=(p,False)
        # Raw uploads/diagnostics and live ledger state remain protected even if a ZIP is copied.
        for p in (BASE/'private/references').rglob('*'):
            if p.is_file():entries['encrypted-reference-state/'+p.relative_to(BASE/'private').as_posix()+'.dpapi']=(p,True)
        for label,p in snapshots.items():entries['state/'+label+'.dpapi']=(p,True)
        for p in (BASE/'private').glob('*.zip'):entries['state/'+p.name+'.dpapi']=(p,True)
        project_config=ROOT/'.codex/config.toml'
        if project_config.is_file():entries['state/project-codex-config.toml.dpapi']=(project_config,True)
        manifest={}
        with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=5) as archive:
            for name,(p,encrypted) in entries.items():
                original=p.read_bytes();data=dpapi(original,True) if encrypted else original
                archive.writestr(name,data);manifest[name]={'sha256':hashlib.sha256(data).hexdigest(),'plaintext_sha256':hashlib.sha256(original).hexdigest(),'dpapi':encrypted}
            archive.writestr('BACKUP_MANIFEST.json',json.dumps(manifest,indent=2))
        with zipfile.ZipFile(target) as archive:
            if archive.testzip() is not None:raise RuntimeError('Archive CRC failure')
            for name,record in manifest.items():
                data=archive.read(name)
                if hashlib.sha256(data).hexdigest()!=record['sha256']:raise RuntimeError('Archive checksum failure')
                plain=dpapi(data) if record['dpapi'] else data
                if hashlib.sha256(plain).hexdigest()!=record['plaintext_sha256']:raise RuntimeError('Restore checksum failure')
            for label in snapshots:
                restored=stage/('restored-'+label);restored.write_bytes(dpapi(archive.read('state/'+label+'.dpapi')))
                with closing(sqlite3.connect(restored)) as d:
                    if d.execute('PRAGMA integrity_check').fetchall()!=[('ok',)]:raise RuntimeError('Restored SQLite integrity failure')
        if not stage.resolve().is_relative_to(stage_parent):raise RuntimeError('Unsafe cleanup target')
    report={'execution_id':'phone_research_20261108_01','observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'backup':str(target),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'bytes':target.stat().st_size,'files':len(manifest),
        'crc_and_entry_sha256':'PASSED','dpapi_roundtrip':'PASSED_ON_ORIGINAL_WINDOWS_PROFILE','sqlite_restore_integrity':'PASSED_BOTH_DATABASES',
        'limitations':'Each SQLite snapshot is consistent; no cross-database transaction. Original Windows DPAPI profile required. Existing application secrets/configuration are separately backed up by AI-Routing helper; base model weights/cached dependencies excluded.'}
    output=BASE/('BACKUP_RECEIPT_'+ident+'.json');output.write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))


if __name__=='__main__':main()
