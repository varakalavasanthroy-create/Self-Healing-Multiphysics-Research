"""Pre-seal scientific QA; preserve working drafts with their hashes."""
from common import *
import shutil,psutil,urllib.request
def main(resume=False):
 drafts=HERE/'WORKING_DRAFTS';drafts.mkdir(exist_ok=resume);changes=[]
 for name in ['TEST_RESULTS.log','TEST_RESULTS.json']:
  p=HERE/name
  if not resume:shutil.move(str(p),str(drafts/p.name))
 changes_map={
 'STAGE6C4_EXECUTION_AUDIT.md':[('test_runner.py:31 methods passed.','test_runner.py:34 methods passed, including3 independent spectral-norm checks.'),('12. build_reports.py, plots.py, verify.py, seal.py:','12. fractional_stability.py adds an independently assembled H^-1/2 spectral norm; finite indicators1.420619/1.427111/1.429625. See STABILITY_NORM_ADDENDUM.md; a decreasing H1/L2 indicator alone is not instability evidence.\n13. build_reports.py, plots.py, verify.py, seal.py:')],
 'CONDITIONING_AND_STABILIZATION_REPORT.md':[('largest patch work residual is approximately6.85e-9','largest patch work residual is1.3312744233e-8')],
 'CONTACT_STABILITY_REPORT.md':[('the trend warrants nonuniform multiplier-mode studies before generalizing.','the L2/H1 trend must not be read as instability evidence: the added trace-dual spectral norm gives1.420619/1.427111/1.429625. See STABILITY_NORM_ADDENDUM.md. Nonuniform multiplier-mode studies remain necessary before generalizing.')],
 'NEXT_EXECUTABLE_ACTIONS.md':[('240 canonical IDs,31 tests','240 canonical IDs,34 tests')],
 }
 for name,edits in changes_map.items():
  p=HERE/name;old=p.read_text();new=old
  if resume and (drafts/name).exists():
   changes.append(dict(path=name,before_sha256=sha(drafts/name),after_sha256=sha(p),reason='Previously completed pre-seal QA before exact-template guard failure; draft retained'));continue
  for a,b in edits:
   if a not in new:raise ValueError('QA edit source missing: '+name)
   new=new.replace(a,b)
  shutil.copyfile(p,drafts/name);p.write_text(new,encoding='utf-8');changes.append(dict(path=name,before_sha256=sha(drafts/name),after_sha256=sha(p),reason='Pre-seal QA of actual all-mesh metrics and norm interpretation; draft retained'))
 # On Windows filenames are case-insensitive. Distinguish run kinds from data,
 # not by execution.json versus EXECUTION.json spelling.
 records=[];solves=posts=0
 for folder in (HERE/'NATIVE_CONTACT_ATTEMPTS').iterdir():
  candidates=[p for p in folder.glob('*.json') if p.name.lower()=='execution.json']
  if not candidates:continue
  r=load(candidates[0]);post=r.get('mode')=='READ_ONLY_POST1_NO_SOLVE_NO_SAVE';posts+=int(post);solves+=int(not post)
  for f in folder.iterdir():
   if f.suffix.lower() in ['.rst','.db','.full','.rdb','.esav','.r001','.dsp']:records.append(dict(path=f.relative_to(HERE).as_posix(),absolute_path=str(f),size=f.stat().st_size,sha256=sha(f),provenance='NATIVE_READONLY_POSTPROCESSING' if post else 'NATIVE_DIRECT_SOLVER_BINARY',packaged=False))
 old=HERE/'NATIVE_BINARY_INDEX.json';shutil.move(str(old),str(drafts/old.name));save(old,records)
 save(HERE/'EXECUTION_COUNTS.json',dict(native_solver_runs=solves,native_readonly_POST1_processes=posts,initial_formulation_screens=4,followup_patch_solves=3,original_benchmark_diagnostic_solves=1,new_capsule_solves=0,new_MATLAB_runs=0,new_Fluent_runs=0,counting_rule='Native execution records classified by mode, not case-insensitive filenames; operator-only folders excluded'))
 pins=[]
 for m in load(PRIOR/'NATIVE_EXPORT_MANIFEST.json'):
  file=pathlib.Path(m['native_RST']);digest=sha(file)
  if digest!=m['native_RST_sha256']:raise ValueError('Old native source mutated')
  pins.append(dict(path=file.relative_to(ROOT).as_posix(),size=file.stat().st_size,sha256=digest))
 save(HERE/'HISTORICAL_NATIVE_BINARY_PINS.json',pins)
 save(HERE/'FORCE_EVIDENCE_REFERENCE_CORRECTION.json',dict(original='READONLY_FORCE_PROBE_A01/probe.out',resolved='NATIVE_CONTACT_ATTEMPTS/READONLY_FORCE_PROBE_A01/probe.out',sha256=sha(HERE/'NATIVE_CONTACT_ATTEMPTS/READONLY_FORCE_PROBE_A01/probe.out'),reason='Initial source string omitted directory prefix. Raw table retained; verifier uses this exact prefix correction only.'))
 save(HERE/'PRESEAL_QA_CORRECTIONS.json',dict(utc=now(),edits=changes,native_index_correction='Probe and solver provenance classified by JSON mode; Windows filename case cannot distinguish execution.json and EXECUTION.json.',scientific_thresholds_changed=False,old_versions_modified=False))
 latest=load(HERE/'PREFECT_EVIDENCE_EXECUTION.json');url='http://127.0.0.1:4200/api/flow_runs/'+latest['run_id'];authcheck={}
 try:
  opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
  with opener.open(url,timeout=3) as resp:authcheck=dict(status_without_authorization_header=resp.status,control_endpoint='GET /flow_runs/<own-manual-run>',redirected=resp.url!=url)
 except Exception as e:authcheck=dict(error_type=type(e).__name__)
 save(HERE/'FINAL_RESOURCE_AND_SECURITY.json',dict(utc=now(),available_RAM_GiB=psutil.virtual_memory().available/2**30,heavy_processes=[p.info for p in psutil.process_iter(['pid','name']) if any(n in (p.info['name'] or '').lower() for n in ['ansys','fluent','matlab'])],Prefect_own_run_read=authcheck,authentication_qualified=False,new_public_bind=False,automatic_heavy_dispatch=False,schedules_created=False,credentials_changed=False))
 note(HERE/'STABILITY_REFERENCES.md','Execution '+HERE.name+'; '+now()+'''\n\nNorm context checked against primary literature: Melenk and Wohlmuth, Quasi-Optimal Approximation of Surface Based Lagrange Multipliers in Finite Element Methods, SIAM J Numer Anal, DOI[10.1137/110832999](https://epubs.siam.org/doi/abs/10.1137/110832999). Its L2 and H^-1/2 multiplier results motivate distinguishing norms. The fractional matrix, finite indicators and all limitations in this increment are independently defined calculations, not a claim that this publication proves the native ANSYS configuration stable.\n''')
 print('QA complete; direct solves',solves,'read-only POST1',posts,'historical/native hashes unchanged.')
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--resume',action='store_true');a=p.parse_args();main(a.resume)
