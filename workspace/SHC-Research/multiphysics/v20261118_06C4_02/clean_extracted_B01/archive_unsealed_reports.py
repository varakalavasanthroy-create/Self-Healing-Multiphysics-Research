"""Preserve explicitly named unsealed drafts before correcting native-value wording."""
from common import *
def main():
 names=['ANSYS_CONTACT_FORMULATION_COMPARISON.csv','FULL_PATCH_PRESSURE_CONVERGENCE.csv','CONTACT_FORCE_DECOMPOSITION.csv','SCIENTIFIC_METHOD_REVISION_PROPOSAL.md','INHERITED_DELIVERABLES.json','CONTACT_PRESSURE_SPACE_RANK.csv','NATIVE_EQUILIBRIUM_MATRIX_CHECK.csv','STAGE6C4_CONTACT_ADMISSION.json','STAGE6C4_EXECUTION_AUDIT.md','CONTACT_CONSTRAINT_OPERATOR_ANALYSIS.md','MULTIPLIER_NULLSPACE_ANALYSIS.md','PRESSURE_REPRESENTABILITY_REPORT.md','CONTACT_STABILITY_REPORT.md','CONDITIONING_AND_STABILIZATION_REPORT.md','ORIGINAL_BENCHMARK_COMPARISON.md','NEXT_EXECUTABLE_ACTIONS.md','CONSTANT_PRESSURE_PATCH_TEST/README.md','NATIVE_CONTACT_ATTEMPTS/README.md','REPRODUCIBILITY.md','MCP_PLUGIN_SKILL_UTILIZATION.json','FOURTEEN_STAGE_STATUS.json','FAILURE_REGISTER.csv','EXTERNAL_NATIVE_BINARY_INDEX.json','ORIGINAL_NATIVE_INTERFACE_CLASSIFICATION.csv','ORIGINAL_NATIVE_INTERFACE_CLASSIFICATION.json'];rows=[]
 for name in names:
  src=safe(HERE,name);dst=safe(HERE,'DRAFTS_BEFORE_BOUNDARY_VALUE_CORRECTION/'+name)
  if not src.is_file() or dst.exists():raise ValueError('Unexpected draft paths')
  digest=sha(src);dst.parent.mkdir(parents=True,exist_ok=True);src.rename(dst);rows.append(dict(path=name,archived=dst.relative_to(HERE).as_posix(),sha256=digest))
 save(HERE/'BOUNDARY_VALUE_CORRECTION_LOG.json',dict(date=now(),reason='Computed strict all-zero test was FALSE. Five locations exactly0;19tiny nonzero up to0.022010434364Pa. Correct unsealed report assertions; preserve all native values and earlier drafts. No criterion or old version changed.',files=rows,source_native_pressure_unchanged=True))
 note(HERE/'DRAFTS_BEFORE_BOUNDARY_VALUE_CORRECTION/README.md','Unsealed draft reports/code before native near-zero pressure precision correction. These are not current admission decisions. Native matrix/export/FE files were not moved or modified. Canonical root reports retain5exact-zero and19tiny-nonzero boundary values and Gate6A REJECTED.\n')
 print('Unsealed drafts preserved; no native/source result changed.')
if __name__=='__main__':main()
