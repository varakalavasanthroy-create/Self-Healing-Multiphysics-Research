from pathlib import Path
import json,shutil,subprocess,sys,zipfile,os
from run_contact import HERE,OLD,save,sha
src=HERE/'native_source';src.mkdir(exist_ok=True)
for n in ['generate_cases.py','generate_cases_v2.py','verification_parameters.json']:
 if (src/n).exists():assert sha(src/n)==sha(OLD/'native_source'/n)
 else:shutil.copy2(OLD/'native_source'/n,src/n)
for d in (HERE/'HOMOGENEOUS_CONTACT_BENCHMARK').iterdir():
 save(d/'MESH_PROVENANCE.json',dict(note='manifest.json is preserved mesh-generator metadata. Its K values and original end_condition were NOT applied: actual deck and input.json define affine opening/compression contact BCs. No fracture K/J extracted.',source_geometry='Stage5 homogeneous generator with explicit contact overlays',generator_sha256=sha(src/'generate_cases.py')))
p=subprocess.run([sys.executable,'-m','unittest','test_native','-v'],cwd=HERE,capture_output=True,text=True);(HERE/'TEST_RESULTS.log').write_text(p.stdout+p.stderr);assert p.returncode==0
(HERE/'TEST_COVERAGE.md').write_text('Six native-output regression methods passed. They do not qualify contact: excessive penetration is deliberately verified as REJECTED. The full20-item synthetic/adverse verification suite, mesh sensitivity, FKN/FTOLN sensitivity and shear trial were NOT completed after the failed compression baseline. No tables of nonexistent sensitivity data were created. Portable Python extraction requires existing NumPy and PyMAPDL Reader; no dependencies installed. Native reruns require original licensed solver and established shared-lock workspace; do not run in populated attempt folders.\n')
items=[]
for f in HERE.rglob('*'):
 if not f.is_file() or '__pycache__' in f.parts or f.suffix in ['.zip','.full','.db','.esav','.pyc'] or f.name=='FINAL_MANIFEST.json':continue
 items.append(f)
save(HERE/'FINAL_MANIFEST.json',[dict(path=str(f.relative_to(HERE)).replace('\\','/'),bytes=f.stat().st_size,sha256=sha(f)) for f in items])
with zipfile.ZipFile(HERE/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in items+[HERE/'FINAL_MANIFEST.json']:z.write(f,f.relative_to(HERE))
with zipfile.ZipFile(HERE/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip') as z:assert z.testzip() is None
r=subprocess.run([sys.executable,'verify.py'],cwd=HERE,capture_output=True,text=True);assert r.returncode==0;print(r.stdout);print(p.stdout+p.stderr);print('ZIP SHA256',sha(HERE/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip'))
