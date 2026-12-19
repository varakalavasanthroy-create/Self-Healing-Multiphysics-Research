"""Freeze prior evidence and initialize a separate image/literature version."""
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path
import uuid

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'research/validation_images/v20261106_01'
PRIOR=ROOT/'research/engineering/v20261106_01'

def main():
    OUT.mkdir(parents=True,exist_ok=False)
    for name in ['images','raw_solver','sources','literature_data','scripts','tests','reports']:(OUT/name).mkdir()
    protected=json.loads((PRIOR/'BASELINE_MANIFEST.json').read_text())['files']
    with (PRIOR/'DELIVERY_MANIFEST.csv').open(encoding='utf-8') as f:
        protected.update({r['path']:r['sha256'] for r in csv.DictReader(f)})
    for p,digest in protected.items():
        if hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=digest:raise ValueError('Prior evidence changed: '+p)
    ctx=dict(execution_id='validation_images_'+str(uuid.uuid4()),created_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
      input_configuration='Preserved analytical-v1 / engineering-v20261106_01; actual solver graphics and explicitly separated literature comparator formulations',
      target='PMMA-shell/DCPD-core/epoxy',target_physical_validation='NOT_ESTABLISHED',
      user_authorization='User requested real ANSYS images and use of web/published data and formulations; no approval of invented target measurements',
      software='Existing MATLAB R2026a, ANSYS2026R1, Python3.12; exact executed versions in run records')
    (OUT/'RUN_CONTEXT.json').write_text(json.dumps(ctx,indent=2));(OUT/'PROTECTED_BASELINE.json').write_text(json.dumps(dict(files=protected),indent=2))
    print(json.dumps(dict(output=str(OUT),protected_files=len(protected),**ctx),indent=2))

if __name__=='__main__':main()
