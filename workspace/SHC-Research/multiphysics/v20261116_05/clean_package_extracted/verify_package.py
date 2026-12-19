"""Read-only sealed package SHA256 verification; not scientific admission."""
from pathlib import Path,PureWindowsPath
import json
from common import HERE,sha
def main():
    manifest=json.loads((HERE/'FINAL_MANIFEST.json').read_text())
    for row in manifest:
        rel=row['path'].replace('\\','/')
        if PureWindowsPath(rel).drive or rel.startswith('/') or '..' in rel.split('/'):raise ValueError('Unsafe manifest path')
        p=(HERE/rel).resolve()
        if not p.is_relative_to(HERE) or p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']:raise ValueError('Evidence mismatch:'+rel)
    print(json.dumps(dict(files_verified=len(manifest),outcome='PASS',scope='Integrity only, not physical validation')))
if __name__=='__main__':main()
