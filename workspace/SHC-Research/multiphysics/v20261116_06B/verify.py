"""Portable delivered-package integrity, independent of solver imports."""
import json
from common import HERE,safe,sha
def main():
 rows=json.loads((HERE/'DELIVERED_MANIFEST.json').read_text())
 for row in rows:
  p=safe(HERE,row['path'])
  if sha(p)!=row['sha256'] or p.stat().st_size!=row['bytes']:raise ValueError('Integrity mismatch:'+row['path'])
 print('Delivered portable integrity PASS; no native-solve or scientific admission implied')
if __name__=='__main__':main()
