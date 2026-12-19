"""Create or verify a non-overwriting checksum baseline; never fit material data."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent
manifest=ROOT/'FREEZE_MANIFEST.json'
parser=argparse.ArgumentParser()
mode=parser.add_mutually_exclusive_group(required=True)
mode.add_argument('--create',action='store_true')
mode.add_argument('--verify',action='store_true')
args=parser.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sources():
    paths=[]
    for folder in ['framework','corrected_model']:
        paths.extend((BASE/folder).rglob('*.m'))
    paths.extend([BASE/'connected_assessment/runConnectedAssessment.m',
        BASE/'priority_validation/audit/testIndependentMechanics.m'])
    return {str(p.relative_to(BASE)):sha(p) for p in sorted(set(paths))}
if args.create:
    if manifest.exists():raise SystemExit('Refusing to overwrite existing freeze. Use --verify.')
    latest=json.loads((BASE/'formal_verification/LATEST_RUN.json').read_text())
    run=BASE/'formal_verification'/latest['run']
    record=json.loads((run/'summary.json').read_text())
    assert record['framework']['passed']==53 and record['independent']['passed']==16
    frozen={'createdUTC':datetime.now(timezone.utc).isoformat(),
        'meaning':'Checksum baseline; not write protection or experimental validation',
        'formalRun':str(run.relative_to(BASE)),
        'testEvidence':{'framework':record['framework']['jsonPath'],'independent':record['independent']['jsonPath']},
        'files':sources()}
    with manifest.open('x',encoding='utf-8') as f:json.dump(frozen,f,indent=2)
    print(json.dumps({'status':'FROZEN','sourceFiles':len(frozen['files'])}))
else:
    frozen=json.loads(manifest.read_text());current=sources();old=frozen['files']
    changed=[p for p,h in old.items() if current.get(p)!=h]
    added=sorted(set(current)-set(old))
    result={'checkedUTC':datetime.now(timezone.utc).isoformat(),'status':'PASSED' if not changed and not added else 'DRIFT_DETECTED',
        'frozenSourceFiles':len(old),'changedOrMissing':changed,'addedMatlabSources':added,
        'targetCalibration':'NOT_STARTED','scientificValidation':'NOT_COMPLETED'}
    (ROOT/'FREEZE_CHECK.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result))
    if changed or added:raise SystemExit(1)
