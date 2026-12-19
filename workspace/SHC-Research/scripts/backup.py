"""Versioned source/config backup, restore verification, no credentials or results."""
import hashlib,json,uuid,zipfile,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DEST=Path('D:/SHC-Research-Backups')
EXCLUDE={'.venv','.venv-runtime','.git','.prefect','results','logs','backups','reports','__pycache__','.pytest_cache','node_modules','.n8n'}

def source_paths():
    for folder,directories,names in os.walk(ROOT,followlinks=False):
        directories[:]=[name for name in directories if name not in EXCLUDE
                        and not (Path(folder)/name).is_symlink()
                        and not (Path(folder)/name).is_junction()]
        for name in names:yield Path(folder)/name

def main():
    DEST.mkdir(parents=True,exist_ok=True)
    identity=uuid.uuid4().hex
    target=DEST/('source-'+identity+'.zip'); manifest={}
    with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for p in source_paths():
            rel=p.relative_to(ROOT)
            if not p.is_file() or p.is_symlink() or any(x in EXCLUDE for x in rel.parts):continue
            if p.name.startswith('.env') or p.suffix in {'.exe','.sqlite','.db','.pem','.p12','.key'} or 'local' in p.name or p.name=='environment.json':continue
            data=p.read_bytes(); manifest[rel.as_posix()]=hashlib.sha256(data).hexdigest(); z.writestr(rel.as_posix(),data)
        z.writestr('BACKUP_MANIFEST.json',json.dumps(manifest))
    restore=ROOT/'reports'/('restore-'+identity);restore.mkdir()
    with zipfile.ZipFile(target) as z:
        for name,expected in manifest.items():
            out=(restore/name).resolve()
            if not out.is_relative_to(restore.resolve()):raise ValueError('Unsafe backup entry')
            out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(z.read(name))
            if hashlib.sha256(out.read_bytes()).hexdigest()!=expected:raise ValueError('Restore checksum mismatch')
    result={'status':'WORKING','scope':'Versioned source/config archive and checksum-verified restore; excludes solver results, credentials and live databases',
        'backup':str(target),'restored_to':str(restore),'files':len(manifest),'backup_sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
    (ROOT/'reports/backup-restore.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))

if __name__=='__main__':main()
