"""Non-destructive immutable evidence backup to the user's approved local HDD."""
import json,hashlib,sqlite3,uuid,datetime,zipfile,shutil
from contextlib import closing
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'simulation_capsule_healing/v20261109_01'
def sha(data):return hashlib.sha256(data).hexdigest()
def run():
    ident=str(uuid.uuid4());approved=Path('D:/SHC-Research-Backups').resolve();out=(approved/'Capsule-Healing'/ident).resolve()
    if not out.is_relative_to(approved):raise RuntimeError('Backup escaped approved destination')
    if shutil.disk_usage(approved).free<5*1024**3:raise RuntimeError('Backup free space insufficient')
    out.mkdir(parents=True,exist_ok=False)
    with closing(sqlite3.connect(ROOT/'research/evidence_workflow/v20261108_01/research.sqlite')) as src:
        with closing(sqlite3.connect(out/'research.sqlite')) as dst:src.backup(dst)
    with closing(sqlite3.connect(out/'research.sqlite')) as dst:
        if dst.execute('pragma integrity_check').fetchone()[0]!='ok':raise RuntimeError('Backup database integrity failed')
    active=[]
    for p in (BASE/'fluent').glob('*/execution.json'):
        try:status=json.loads(p.read_text()).get('status')
        except (OSError,ValueError):status='OBSERVATION_UNAVAILABLE'
        if status in {'CONFIGURING','RUNNING','OBSERVATION_UNAVAILABLE'}:active.append(p.parent)
    files=[p for p in BASE.rglob('*') if p.is_file() and p.suffix!='.tmp' and not any(p.is_relative_to(a) for a in active) and not p.name.startswith('refinement_campaign_')]
    files += [p for p in (ROOT/'scripts').glob('*healing*.py')]
    files += [ROOT/p for p in ['scripts/phone_dashboard.py','scripts/healing_dashboard.py','shc/healing_benchmark.py','shc/healing_status.py','shc/healing_gates.py','shc/healing_registry.py','shc/finite_capsule_mesh.py','tests/test_healing_benchmark.py','tests/test_healing_gates.py','tests/test_healing_registry.py','tests/test_finite_capsule_mesh.py']]
    files=sorted(set(files));manifest={};archive=out/'capsule-healing-evidence.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=2) as z:
        for p in files:
            name=p.relative_to(ROOT).as_posix()
            if '..' in Path(name).parts or Path(name).is_absolute():raise RuntimeError('Unsafe backup archive name')
            data=p.read_bytes();z.writestr(name,data);manifest[name]=sha(data)
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:raise RuntimeError('Archive CRC check failed')
        if any(sha(z.read(name))!=digest for name,digest in manifest.items()):raise RuntimeError('Archive manifest mismatch')
    result={'execution_id':'capsule_healing_20261109_01','backup_id':ident,'date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'archive':str(archive),'sha256':sha(archive.read_bytes()),'bytes':archive.stat().st_size,'verified_entries':len(manifest),'excluded_active_native_folders':[str(p.relative_to(ROOT)) for p in active],'reason':'Active numerical jobs are not interrupted; completed outputs and source are backed up. Active campaign source snapshots may be backed up separately after completion.','sqlite_backup_integrity':'ok'}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2));(out/'result.json').write_text(json.dumps(result,indent=2))
    with (BASE/'reports'/f'backup_{ident}.json').open('x') as f:json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2))
if __name__=='__main__':run()
