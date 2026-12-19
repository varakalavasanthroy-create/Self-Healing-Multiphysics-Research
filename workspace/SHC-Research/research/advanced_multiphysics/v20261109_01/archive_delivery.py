"""Archive this additive deliverable to the user's approved local HDD."""
import datetime,json,shutil,sqlite3,sys,zipfile
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[2]
sys.path.insert(0,str(BASE));sys.path.insert(0,str(ROOT))
from audit import sha,save
from shc.healing_registry import DB,retrieve

def run():
    registry=retrieve('advanced_multiphysics_20261109_01_audited_20261110')
    if not registry['artifacts_integrity_verified']:raise RuntimeError('Registered artifacts changed; preserve and investigate')
    snapshot=BASE/'backups/provenance_delivery.sqlite'
    if snapshot.exists():raise FileExistsError('Do not replace a previous database backup')
    with sqlite3.connect(Path(DB).resolve().as_uri()+'?mode=ro',uri=True) as source,sqlite3.connect(snapshot) as target:
        source.backup(target)
        if target.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise RuntimeError('SQLite backup integrity failed')
    root=Path('D:/SHC-Research-Backups').resolve()
    if str(root).lower().replace('\\','/')!='d:/shc-research-backups':raise RuntimeError('Unexpected backup destination')
    root.mkdir(parents=True,exist_ok=True)
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    archive=root/f'advanced_multiphysics_{BASE.name}_{stamp}.zip'
    if archive.exists():raise FileExistsError('Archive already exists')
    sim=ROOT/'simulation_capsule_healing/v20261109_01'
    folders=[BASE,sim/'animations/common_middle_03_v2',sim/'fluent/common_coarse_03',sim/'fluent/common_middle_03',sim/'fluent/guard_smoke_04',sim/'matlab_analytical/executed_02']
    files={p for folder in folders for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='BACKUP_RECEIPT.json'}
    files.update(ROOT/n for n in ['scripts/phone_dashboard.py','scripts/run_healing_native.py','scripts/advanced_multiphysics_dashboard.py','shc/native_step_guard.py','scripts/render_healing_fields.py','scripts/run_healing_flow.py','workflows/evidence_research.py'])
    files.update((sim/'fluent/common_fine_03')/n for n in ['checkpoint_006400.cas.h5','checkpoint_006400.dat.h5','history.json','execution.json','native.trn'])
    if any(not p.resolve().is_relative_to(ROOT.resolve()) or not p.is_file() for p in files):raise ValueError('Invalid archive source')
    total=sum(p.stat().st_size for p in files)
    if shutil.disk_usage(root).free<total*1.2:raise RuntimeError('Insufficient HDD headroom')
    print(json.dumps({'status':'ARCHIVING','files':len(files),'source_MiB':total/1024**2,'archive':str(archive)}),flush=True)
    hashes={p.relative_to(ROOT).as_posix():sha(p) for p in sorted(files)}
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True) as z:
        for p in sorted(files):z.write(p,p.relative_to(ROOT).as_posix())
        z.writestr('DELIVERY_ARCHIVE_MANIFEST.json',json.dumps({'created_utc':stamp,'sha256':hashes,'scope':'Versioned new outputs plus referenced capillary data/media and changed source; not the entire existing installation or environment'},indent=2))
    with zipfile.ZipFile(archive) as z:
        bad=z.testzip()
        if bad:raise RuntimeError('ZIP CRC failed for '+bad)
        if len(z.namelist())!=len(files)+1:raise RuntimeError('Member count mismatch')
    record={'status':'ARCHIVED_CRC_VERIFIED','execution_id':BASE.name,'date_utc':stamp,'archive':str(archive),'sha256':sha(archive),'files':len(files),'source_bytes':total,'archive_bytes':archive.stat().st_size,'sqlite_snapshot_integrity':'ok','scope':'Deliverable increment and referenced fluid data; retain the existing full workspace and environments for reruns','originals_preserved':True}
    save(BASE/'BACKUP_RECEIPT.json',record);print(json.dumps(record,indent=2),flush=True)
if __name__=='__main__':run()
