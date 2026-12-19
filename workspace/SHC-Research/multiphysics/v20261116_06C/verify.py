"""Portable read-only package integrity. No native-launch imports."""
import json
from common import HERE,safe,sha
rows=json.loads((HERE/'DELIVERED_MANIFEST.json').read_text())
for row in rows:
 p=safe(HERE,row['path'])
 if p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']:raise ValueError('Evidence hash mismatch:'+row['path'])
print('Portable integrity PASS; scientific Gate6A remains REJECTED')
