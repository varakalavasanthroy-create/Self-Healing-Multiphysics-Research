"""Create a distinct editable source copy, preserving imported provenance."""
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / 'imports' / 'analytical-9e20085dd0f6' / 'engineering_enhancement'
destination = ROOT / 'models' / 'analytical-v1' / 'engineering_enhancement'
if destination.exists():
    raise SystemExit('Working copy exists; refusing replacement')
hashes = {}
for item in source.rglob('*'):
    relative = item.relative_to(source)
    if not item.is_file() or item.suffix.lower() not in ('.m', '.json', '.csv', '.md', '.py'):
        continue
    if any(p in ('results', 'execution', 'executions', 'generated_examples') for p in relative.parts):
        continue
    target = destination / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(item, target)
    hashes[relative.as_posix()] = hashlib.sha256(item.read_bytes()).hexdigest()
(destination.parent / 'UPSTREAM_SOURCE_HASHES.json').write_text(json.dumps(hashes, indent=2))
print(f'Copied {len(hashes)} source/reference files into {destination}')
