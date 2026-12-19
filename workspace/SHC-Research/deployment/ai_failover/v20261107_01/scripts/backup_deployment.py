"""Consistent local-router snapshots to the already approved HDD destination.
No live service is restored/replaced. Sensitive configuration is DPAPI wrapped.
"""
import datetime, hashlib, json, os, pathlib, shutil, sqlite3, subprocess, uuid, zipfile
from common import BASE, PRIVATE, ROOT, dpapi, save

def main():
    ident=uuid.uuid4().hex;stage=PRIVATE/('backup-stage-'+ident);stage.mkdir()
    dest=pathlib.Path('D:/SHC-Research-Backups/AI-Routing');dest.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(dest).free<20*1024**3:raise RuntimeError('Backup deferred: less than reserved 20 GiB free on HDD.')
    user=os.environ['USERDOMAIN']+'\\'+os.environ['USERNAME']
    subprocess.run(['icacls',str(dest),'/inheritance:r','/grant:r',user+':(OI)(CI)F','SYSTEM:(OI)(CI)F'],check=True,capture_output=True)
    databases={'router.sqlite':PRIVATE/'router-data/storage.sqlite','transitions.sqlite':PRIVATE/'transitions.sqlite',
        'n8n.sqlite':ROOT/'n8n/desktop-data/.n8n/database.sqlite'}
    integrity={}
    for name,source in databases.items():
        target=stage/name
        with sqlite3.connect(source.as_uri()+'?mode=ro',uri=True) as src,sqlite3.connect(target) as dst:
            src.backup(dst,pages=128,sleep=.1)
            if dst.execute('PRAGMA integrity_check').fetchall()!=[('ok',)]:raise RuntimeError('Snapshot integrity failed: '+name)
        integrity[name]='ok'
    encrypted={};plain_hashes={}
    for name,source in {'runtime-secrets.xml':PRIVATE/'runtime-secrets.xml','extra-secrets.json':PRIVATE/'extra-secrets.json',
       'n8n-encryption-config':ROOT/'n8n/desktop-data/.n8n/config','hermes-before.yaml':PRIVATE/'hermes-before.yaml',
       'hermes-local.yaml':PRIVATE/'hermes-local/config.yaml'}.items():
        if source.exists():
            data=source.read_bytes();encrypted[name]=dpapi(data,True).hex();plain_hashes[name]=hashlib.sha256(data).hexdigest()
    (stage/'sensitive-config.dpapi.json').write_text(json.dumps(encrypted))
    request_records={}
    for source in list(PRIVATE.glob('agent-*.json'))+[PRIVATE/'agent-receipts.jsonl']:
        if source.is_file():request_records[source.name]=dpapi(source.read_bytes(),True).hex()
    (stage/'agent-records.dpapi.json').write_text(json.dumps(request_records))
    entries={}
    for folder in ['config','scripts','tests','reports']:
        for p in (BASE/folder).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts:
                entries[str(p.relative_to(BASE)).replace('\\','/')]=p
    for name in ['OPERATIONAL_RUNBOOK.md','FINAL_VERIFICATION_REPORT.md','upstream-v3.6.1.zip']:
        p=BASE/name
        if p.exists():entries[name]=p
    for p in (BASE/'runtime').glob('node-*-win-x64.zip'):entries['runtime/'+p.name]=p
    app=BASE/'vendor/omniroute-main'
    with zipfile.ZipFile(BASE/'upstream-v3.6.1.zip') as original:
        names=[n.split('/',1)[1] for n in original.namelist() if not n.endswith('/')]
    names+=['open-sse/services/shcAudit.ts','next-env.d.ts']
    for name in names:
        p=app/name
        if p.is_file():entries['vendor/omniroute-main/'+name]=p
    for p in stage.iterdir():entries['state-snapshots/'+p.name]=p
    target=dest/('ai-routing-'+ident+'.zip');manifest={}
    # Snapshot mutable report bytes as they are read; zip contents are hash-verified afterward.
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for name,p in entries.items():
            data=p.read_bytes();z.writestr(name,data);manifest[name]=hashlib.sha256(data).hexdigest()
        z.writestr('BACKUP_MANIFEST.json',json.dumps(manifest,indent=2))
    with zipfile.ZipFile(target) as z:
        if z.testzip() is not None:raise RuntimeError('Archive CRC verification failed')
        for name,expected in manifest.items():
            if hashlib.sha256(z.read(name)).hexdigest()!=expected:raise RuntimeError('Archive hash mismatch: '+name)
        # Restore only snapshots into a fresh restricted staging folder for independent SQLite checks.
        restored=stage/'restore-check';restored.mkdir()
        for name in databases:
            p=restored/name;p.write_bytes(z.read('state-snapshots/'+name))
            with sqlite3.connect(p.as_uri()+'?mode=ro',uri=True) as db:
                if db.execute('PRAGMA integrity_check').fetchall()!=[('ok',)]:raise RuntimeError('Restored DB invalid')
        wrapped=json.loads(z.read('state-snapshots/sensitive-config.dpapi.json'))
        for name,value in wrapped.items():
            if hashlib.sha256(dpapi(bytes.fromhex(value))).hexdigest()!=plain_hashes[name]:raise RuntimeError('DPAPI restore check failed')
    receipt={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'backup':str(target),
        'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'files':len(manifest),
        'archive_hash_verification':'passed','sqlite_restores':integrity,'dpapi_restore_verification':'passed on original Windows user',
        'limitations':'Snapshots are individually consistent, not a cross-database transaction. Does not copy base model weights or cached dependencies. Original Windows profile required for DPAPI.'}
    save('backup-receipt.json',receipt);print(json.dumps(receipt))

if __name__=='__main__':main()
