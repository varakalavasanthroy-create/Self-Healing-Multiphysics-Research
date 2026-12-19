import subprocess,sys
from pathlib import Path
r=Path('microcapsule_geometry_library')
for i in range(1,13):
 cid=f'G{i:02d}'
 with (r/'logs'/f'{cid}_preview.log').open('wb') as f:
  p=subprocess.run([sys.executable,str(r/'scripts/audit_preview.py'),cid],stdout=f,stderr=subprocess.STDOUT)
 print(cid,p.returncode,flush=True)
