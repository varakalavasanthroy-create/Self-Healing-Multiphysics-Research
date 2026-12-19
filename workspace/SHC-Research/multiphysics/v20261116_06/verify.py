"""Read-only package integrity; no solver launch or contact admission."""
from run_contact import HERE,sha
import json
for row in json.loads((HERE/'FINAL_MANIFEST.json').read_text()):
 p=(HERE/row['path']).resolve()
 if not p.is_relative_to(HERE) or sha(p)!=row['sha256']:raise ValueError('Hash/path failure')
print('Package integrity PASS; contact gate remains REJECTED')
