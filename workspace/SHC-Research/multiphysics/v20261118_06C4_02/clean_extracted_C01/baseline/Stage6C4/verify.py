"""Portable read-only replay. Never starts MAPDL, MCP, Prefect or a network client."""
from common import *
os.environ.setdefault('OPENBLAS_NUM_THREADS','2');os.environ.setdefault('OMP_NUM_THREADS','2')
import argparse,subprocess,numpy as np,re
from evaluate import corners,norms,gate
def verify(live_root=None):
 checked=0
 if (HERE/'DELIVERED_MANIFEST.json').exists():
  for r in load(HERE/'DELIVERED_MANIFEST.json'):
   p=safe(HERE,r['path'])
   if not p.is_file() or sha(p)!=r['sha256'] or p.stat().st_size!=r['bytes']:raise ValueError('Missing/mutated package file: '+r['path'])
   checked+=1
 else:raise ValueError('Missing delivered manifest: fail closed')
 with (HERE/'CORRECTED_240_CASE_REGISTRY.csv').open() as f:registry=list(csv.DictReader(f))
 canonical={f'G{g:02}_C{c:02}_M{m}' for g in range(1,13) for c in range(1,6) for m in range(1,5)}
 if len(registry)!=240 or {r['case_id'] for r in registry}!=canonical:raise ValueError('240 canonical case identities changed')
 actual=[]
 for p in (HERE/'NATIVE_CONTACT_ATTEMPTS').glob('*/ANALYSIS_V2/NATIVE_FIELDS.json'):
  d=load(p);r=d['result'];a1=a2=A=0.;peak=0.
  if r['time']!=1 or not r['solver_converged']:raise ValueError('Missing native final-time/convergence evidence')
  for f in d['faces']:
   v=corners(f['native_raw_pressure_Pa'],r['KEYOPT4']);a,b,c=norms(v,r['pressure_reference_Pa'],f['area_m2']);a1+=a;a2+=b;A+=f['area_m2'];peak=max(peak,c)
   np.testing.assert_allclose(v,f['reconstructed_Q1_corner_pressure_Pa'],rtol=1e-12,atol=1e-8)
  if abs(a1/A-r['pressure_reference_L1'])>1e-12 or abs(np.sqrt(a2/A)-r['pressure_reference_L2'])>1e-12 or abs(peak-r['pressure_reference_Linf'])>1e-12:raise ValueError('Pressure replay discrepancy')
  if gate(r)['decision']!='PASS':raise ValueError('Separate patch numerical screen changed')
  # Native FSUM evidence is checked against its saved output hash. The first
  # probe used an incomplete relative source string; resolve only the explicit
  # documented prefix correction, never arbitrary search or path escape.
  fr=r['native_FSUM_evidence'];fp=safe(HERE,fr['source'])
  if not fp.exists():fp=safe(HERE,'NATIVE_CONTACT_ATTEMPTS/'+fr['source'])
  if sha(fp)!=fr['source_sha256']:raise ValueError('Native FSUM source changed')
  actual.append(r['name'])
 if len(actual)!=7:raise ValueError('Expected seven actual separate-patch solve records')
 from replay_legacy import verify as legacy_verify
 legacy=legacy_verify()
 g=load(HERE/'STAGE6C4_CONTACT_ADMISSION.json')
 if g['Gate_6A']!='REJECTED' or g['counts']['CFD_admitted']!=0:raise ValueError('Unauthorized scientific promotion')
 if live_root:
  root=pathlib.Path(live_root).resolve()
  for r in load(HERE/'SOURCE_MANIFEST.json'):
   if sha(safe(root,r['path']))!=r['sha256']:raise ValueError('Historical source hash changed')
  for r in load(HERE/'NATIVE_BINARY_INDEX.json'):
   p=root/'multiphysics'/HERE.name/pathlib.Path(r['path'])
   if sha(p)!=r['sha256'] or p.stat().st_size!=r['size']:raise ValueError('Local native evidence hash changed')
  for r in load(HERE/'HISTORICAL_NATIVE_BINARY_PINS.json'):
   if sha(safe(root,r['path']))!=r['sha256']:raise ValueError('Historical native RST changed')
 result=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s',str(HERE),'-p','test_*.py','-v'],cwd=HERE,capture_output=True,text=True)
 if result.returncode:raise RuntimeError(result.stdout+result.stderr)
 return dict(package_files_verified=checked,canonical_unique_cases=240,native_patch_exports_recomputed=len(actual),historical_pressure_operator_replay=legacy,tests=int(re.search(r'Ran (\d+) tests',result.stderr).group(1)),tests_exit_code=0,live_sources_checked=bool(live_root),original_Gate6A='REJECTED',separate_patch_scope='CONSTANT_AFFINE_FLAT_MATCHED_LINEAR_HEX_ONLY',production_dispatch=False,experimentally_validated=0,network=False,solver_launches=0)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--live-root');a=p.parse_args();print(json.dumps(verify(a.live_root),indent=2))
