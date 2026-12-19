"""Produce checksummed acceptance evidence for an actual completed run."""
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from shc.phase18_results import validate


def main():
    completed=[]
    for marker in (ROOT/'results/matlab18').glob('*/state.json'):
        state=json.loads(marker.read_text())
        if state['status']=='COMPLETED':completed.append((state['finished_utc'],marker.parent))
    if not completed:raise RuntimeError('No completed phase-18 run')
    output=max(completed)[1];acceptance=validate(output)
    with (output/'source_hashes.json').open() as stream:source_hashes=json.load(stream)
    if any(hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest for path,digest in source_hashes.items()):
        raise ValueError('Source changed after the run; review required')
    manifest={p.relative_to(output).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
              for p in output.rglob('*') if p.is_file()}
    destination=ROOT/'reports/matlab18'/output.name;destination.mkdir(parents=True,exist_ok=True)
    acceptance.update(output=str(output),source_preservation=True,artifact_count=len(manifest),
                      artifact_sha256=manifest)
    (destination/'acceptance.json').write_text(json.dumps(acceptance,indent=2))
    (ROOT/'reports/matlab18/latest.json').write_text(json.dumps(dict(output=str(output),acceptance=str(destination/'acceptance.json')),indent=2))
    print(json.dumps({k:v for k,v in acceptance.items() if k!='artifact_sha256'},indent=2))


if __name__=='__main__':main()
