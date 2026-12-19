from common import *
import zipfile,subprocess,shutil
def main():
 p=PRIOR/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip';expected=load(PRIOR/'PACKAGE_SHA256.json')['sha256']
 if sha(p)!=expected:raise ValueError('Prior ZIP hash changed')
 records=[]
 for f in PRIOR.rglob('*'):
  if f.is_file() and f.name in ['STAGE6C4_EXECUTION_AUDIT.md','FROZEN_PLAN.json','STAGE6C4_CONTACT_ADMISSION.json','SCIENTIFIC_METHOD_REVISION_PROPOSAL.md','NATIVE_BINARY_INDEX.json','NATIVE_FULL_READER_PROBE.json','CONTACT_STABILITY_REPORT.md','SOURCE_MANIFEST.json','TOOLCHAIN_SECURITY_CHECK.json','MCP_PLUGIN_SKILL_UTILIZATION.json','RESEARCH_AUTOMATION_ARCHITECTURE.md','solver.out','patch.err','patch.full','patch.rst','patch.db'] and 'clean_extracted' not in f.parts:
   records.append(dict(path=f.relative_to(ROOT).as_posix(),sha256=sha(f),size=f.stat().st_size))
 save(HERE/'SOURCE_MANIFEST.json',records)
 dest=HERE/'baseline/Stage6C4';dest.mkdir(parents=True,exist_ok=False)
 with zipfile.ZipFile(p) as z:
  for i in z.infolist():
   out=safe(dest,i.filename);out.parent.mkdir(parents=True,exist_ok=True)
   with out.open('xb') as f:f.write(z.read(i))
 shutil.copyfile(PRIOR/'CORRECTED_240_CASE_REGISTRY.csv',HERE/'CORRECTED_240_CASE_REGISTRY.csv')
 r=subprocess.run([sys.executable,'-B',str(dest/'verify.py')],capture_output=True,text=True,cwd=dest)
 note(HERE/'PRIOR_VERIFICATION.log',r.stdout+r.stderr)
 if r.returncode:raise ValueError('Prior portable replay failed')
 save(HERE/'FROZEN_PLAN.json',dict(date=now(),scope='NATIVE_TANGENT_MATRIX_EXPORT_AND_OPERATOR_AUDIT_ONLY',new_SOLVE_commands=0,source_increment=PRIOR.name,first_batch=['AL_GAUSS','PURE_LM_NODAL'],conditional_second_batch=['PURE_LM_N8','PURE_LM_N12','ORIGINAL_CYLINDER_PURE_LM'],hypothesis='AUX2 HBMAT avoids the compiled third-party FULL-reader crash and exposes the actual reduced native equation map and contact coupling. No field is re-solved.',documentation='ANSYS v261 Command Reference HBMAT page918 and FILEAUX2 page780; official PyMAPDL hbmat documentation for lower triangular symmetric export and constraint elimination.',criteria=dict(source_hashes_unchanged=True,unique_equation_map=True,expected_physical_free_DOFs=True,HB_structure_strict=True,native_export_errors=0,contact_pattern_relative_tolerance=1e-8,pressure_eta_consistency_relative_tolerance=1e-5,eigenpair_relative_residual=1e-8),dimension_policy='Native internal multiplier values are unlabelled generalized coordinates until their scale is derived from native coupling and independently integrated interface basis areas; never assume their stored UZ is a physical displacement.',resource=dict(threads=2,memory_MB=1024,minimum_available_GiB=8,deadline_s=180,kill_processes=False),original_Gate6A='REJECTED',original_limits_preserved=True,downstream_dispatch=False))
 print('Fresh increment initialized; prior34 tests and package verified. Zero new solves authorized.')
if __name__=='__main__':main()
