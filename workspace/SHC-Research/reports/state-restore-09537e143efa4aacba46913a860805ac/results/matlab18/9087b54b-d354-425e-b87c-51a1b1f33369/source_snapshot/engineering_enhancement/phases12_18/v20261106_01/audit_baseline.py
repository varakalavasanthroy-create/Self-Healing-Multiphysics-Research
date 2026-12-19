"""Capture and verify prior scientific source AND historical evidence hashes."""
import hashlib
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parents[1]
TARGET=ROOT/'BASELINE_CHECKPOINT.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if sys.argv[1:] == ['--capture']:
    if TARGET.exists():raise SystemExit('Refusing to overwrite baseline checkpoint')
    files={}
    for p in BASE.rglob('*'):
        if p.is_file() and ROOT not in p.parents and p.suffix.lower() in {'.m','.md','.json','.csv','.py','.cjs','.mat'}:
            files[str(p.relative_to(BASE))]=sha(p)
    TARGET.write_text(json.dumps({'scope':'Prior engineering source and scientific evidence; current version excluded','files':files},indent=2))
    print(json.dumps({'capturedFiles':len(files)}))
elif sys.argv[1:] == ['--verify']:
    before=json.loads(TARGET.read_text())['files']
    changed=[name for name,h in before.items() if not (BASE/name).is_file() or sha(BASE/name)!=h]
    result={'status':'PASSED' if not changed else 'DRIFT_DETECTED','priorFilesChecked':len(before),'changed':changed}
    (ROOT/'BASELINE_PRESERVATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
    if changed:raise SystemExit(1)
else:raise SystemExit('Use --capture or --verify')
