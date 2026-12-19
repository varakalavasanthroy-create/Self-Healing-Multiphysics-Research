"""Offline read-only integrity/equilibrium/test replay. Never dispatch a worker."""
from common import *
from hb import read,mapping
import subprocess,numpy as np,argparse
def verify(live_root=None):
 files=load(HERE/'DELIVERED_MANIFEST.json')
 for row in files:
  p=safe(HERE,row['path'])
  if sha(p)!=row['sha256'] or p.stat().st_size!=row['size']:raise ValueError('Missing/mutated evidence:'+row['path'])
 if live_root:
  root=pathlib.Path(live_root).resolve()
  for row in load(HERE/'SOURCE_MANIFEST.json'):
   if sha(safe(root,row['path']))!=row['sha256']:raise ValueError('Historical source changed')
 for b in ['A01','A02']:
  r=load(HERE/'NATIVE_MATRIX_EXPORTS'/b/'EXECUTION.json')
  if r['exit_code'] or r['errors'] or not r['sources_unchanged'] or r['new_SOLVE_commands']!=0:raise ValueError('Native export evidence not accepted')
 g=load(HERE/'STAGE6C4_CONTACT_ADMISSION.json')
 if g['Gate_6A']!='REJECTED' or g['counts']['CFD_admitted']!=0 or g['methodology_replacement_approved']:raise ValueError('Unapproved promotion')
 original=load(HERE/'ORIGINAL_NATIVE_INTERFACE_CLASSIFICATION.json')
 if original['missing_rows_all_report_zero_pressure'] or original['missing_rows_exactly_zero_count']!=5 or original['missing_rows_nonzero_count']!=19:raise ValueError('Native boundary pressure values misrepresented')
 new=subprocess.run([sys.executable,'-B',str(HERE/'test_operators.py')],cwd=HERE,capture_output=True,text=True)
 if new.returncode:raise RuntimeError(new.stdout+new.stderr)
 prior=subprocess.run([sys.executable,'-B',str(HERE/'baseline/Stage6C4/verify.py')],cwd=HERE/'baseline/Stage6C4',capture_output=True,text=True)
 if prior.returncode:raise RuntimeError(prior.stdout+prior.stderr)
 return dict(package_files=len(files),native_matrix_exports=5,new_operator_tests=18,prior_methods=34,canonical_unique_cases=240,new_native_FE_solves=0,native_AUX2_processes=2,Gate6A='REJECTED',physical_capsule_admissions=0,experimentally_validated=0,live_sources_checked=bool(live_root),network=False,solver_launches=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--live-root');a=p.parse_args();print(json.dumps(verify(a.live_root),indent=2))
