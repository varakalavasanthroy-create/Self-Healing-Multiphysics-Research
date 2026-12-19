"""Approved HDD checkpoint including this completed case's native solver files."""
import hashlib,json,shutil,sqlite3,uuid,zipfile,sys
from pathlib import Path
from contextlib import closing
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.local_scientific_team import BASE,load_manifest
from workflows.evidence_research import verify_baseline
CASE='5cdef7d0-af79-4848-bb29-0986bc09e2cb'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    appendix='--appendix-only' in sys.argv
    previous=json.loads((BASE/'BACKUP_RESULT.json').read_text()) if appendix else None
    if previous and sha(Path(previous['archive']))!=previous['archive_sha256']:raise RuntimeError('Base evidence archive changed')
    if json.loads((BASE/'runs'/CASE/'result.json').read_text())['status']!='COMPLETED_LOCAL_TEAM_VERIFICATION_ONLY':raise RuntimeError('Case not complete')
    approved=Path('D:/SHC-Research-Backups').resolve()
    if not approved.is_dir():raise RuntimeError('Approved HDD unavailable')
    destination=(approved/'Local-Scientific-Agents'/str(uuid.uuid4())).resolve()
    if not destination.is_relative_to(approved):raise ValueError('Backup escaped approved root')
    destination.mkdir(parents=True,exist_ok=False);files={}
    dirs=[BASE,ROOT/'integrations/openclaw/local-scientific-agents']
    if not appendix:dirs.extend([ROOT/'research/architecture_f/v20261108_01/runs'/CASE,ROOT/'research/architecture_f/v20261108_01/reasoning'/CASE])
    for profile in load_manifest()['profiles'].values():
        for skill in profile['skills']:dirs.append((ROOT/skill['path']).parent)
    for folder in dirs:
        for p in folder.rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts or p.name.endswith(('.sqlite-wal','.sqlite-shm','.lock','.lck')) or p.suffix=='.sqlite':continue
            if p.is_symlink() or p.stat().st_size>1024**3:raise ValueError('Unexpected link/oversized evidence file')
            files['project/'+p.relative_to(ROOT).as_posix()]=p
    sources=['shc/local_scientific_team.py','shc/local_team_status.py','shc/local_mcp_tool_gate.py','mcp/local_scientific_agents.py','workflows/local_scientific_team.py','scripts/run_local_scientific_team.py','scripts/qualify_local_readonly_mcp.py','scripts/report_local_scientific_team.py','scripts/backup_local_scientific_team.py','scripts/serve_architecture.py','scripts/architecture_dashboard.py','tests/test_local_scientific_team.py','tests/test_local_scientific_mcp.py','tests/test_local_mcp_tool_gate.py','tests/test_local_team_status.py','requirements.lock.txt','research/architecture_f/v20261108_01/BACKUP_RESULT.json']
    for rel in sources:files['project/'+rel]=ROOT/rel
    evidence=ROOT/'research/evidence_workflow/v20261108_01/sources/accepted_evidence.json';bundle=json.loads(evidence.read_text(encoding='utf-8'));files['project/'+evidence.relative_to(ROOT).as_posix()]=evidence
    for paper in bundle['papers']:
        for key in ['full_text_path','extracted_text_path']:
            if paper.get(key):files['project/'+paper[key]]=ROOT/paper[key]
    databases={'research':ROOT/'research/evidence_workflow/v20261108_01/research.sqlite',
               'registry':ROOT/'research/architecture_f/v20261108_01/private/registry.sqlite',
               'langgraph':ROOT/'research/architecture_f/v20261108_01/private/langgraph.sqlite'}
    snapshots={}
    for name,src in databases.items():
        if not src.is_file():raise FileNotFoundError('Expected local database missing: '+name)
        target=destination/(name+'.snapshot.sqlite')
        with closing(sqlite3.connect(src,timeout=15)) as a,closing(sqlite3.connect(target)) as b:a.backup(b)
        with closing(sqlite3.connect(target)) as d:
            if d.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise RuntimeError('Snapshot integrity failed')
        files['consistent-sqlite/'+name+'.sqlite']=target;snapshots[name]=sha(target)
    total=sum(p.stat().st_size for p in files.values())
    if shutil.disk_usage(destination).free<total+1024**3:raise RuntimeError('Backup space guard refused')
    archive=destination/'local-scientific-team.zip';manifest={}
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True) as z:
        for name,p in sorted(files.items()):
            before=sha(p);z.write(p,name)
            if sha(p)!=before:raise RuntimeError('Evidence changed during checkpoint: '+name)
            manifest[name]={'sha256':before,'bytes':p.stat().st_size}
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:raise RuntimeError('Archive CRC check failed')
        for name,expected in manifest.items():
            with z.open(name) as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
            if actual!=expected['sha256']:raise RuntimeError('Archived content hash mismatch')
        restored=destination/'restore-check';restored.mkdir()
        for name in snapshots:
            target=restored/(name+'.sqlite')
            with z.open('consistent-sqlite/'+name+'.sqlite') as a,target.open('xb') as b:shutil.copyfileobj(a,b)
            with closing(sqlite3.connect(target)) as d:
                if d.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise RuntimeError('Restored database failed integrity')
    result={'execution_id':'local_scientific_agents_20261109_01','observed_at':datetime.now(timezone.utc).isoformat(),'status':'VERIFIED','archive':str(archive),'archive_sha256':sha(archive),'archive_bytes':archive.stat().st_size,'entries_verified':len(manifest),'source_bytes':total,'sqlite_snapshots_and_restores':'ALL_INTEGRITY_OK','frozen_baseline_files_unchanged':verify_baseline(),'scope':'New local team source/skills/plugins, original evidence used, completed native structural/Fluent case and local reasoning, consistent scientific database snapshots. Application credentials/runtime/model-weight backups remain separate; prior model/runtime archive pointer included.'}
    if appendix:
        result['scope']='Latest local-team records, deployment acceptance test, UI proof, source/skills and consistent database snapshots. Native numerical files remain in the verified base archive.'
        result['verified_base_archive']={'path':previous['archive'],'sha256':previous['archive_sha256']}
    name='BACKUP_APPENDIX_RESULT.json' if appendix else 'BACKUP_RESULT.json'
    (destination/name).write_text(json.dumps(result,indent=2));(BASE/name).write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
