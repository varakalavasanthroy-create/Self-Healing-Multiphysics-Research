"""Preserve baselines and freeze independent diagnostic questions before results."""
import sys,subprocess,shutil,datetime,platform
from common import *
def main():
 if (HERE/'DIAGNOSTIC_PLAN.json').exists():raise FileExistsError('Initialized increment; do not overwrite')
 checks=[]
 for folder,script in [(C2,'offline_verify.py'),(TI,'verify_integration.py')]:
  cmd=[sys.executable,'-B',str(folder/script),'--live-root',str(ROOT)];q=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
  checks.append(dict(command=cmd,returncode=q.returncode,output=q.stdout.strip(),stderr=q.stderr[:1000]))
  if q.returncode:save(HERE/'STAGE6C2_BASELINE_REVERIFICATION.json',checks);raise RuntimeError('Baseline integrity failed')
 source=[]
 names=['FROZEN_STAGE6C_CRITERIA.json','STAGE6C2_CONTACT_ADMISSION.json','CORRECTED_240_CASE_REGISTRY.csv','CONTACT_EDGE_BEHAVIOUR_REPORT.md','CONTACT_FORCE_QUADRATURE_VALIDATION.md','NATIVE_FORCE_RECONCILIATION.csv','FORCE_RECONCILIATION_SUMMARY.json','TARGETED_ASSESSMENT.json','TARGETED_FIELD_DATA.json','TARGETED_REFINEMENT_COMPARISON.csv','SPATIAL_ERROR_LOCALIZATION.csv','NATIVE_WARNING_AUDIT.json','STABILIZATION_AND_CONDITIONING_AUDIT.md','NATIVE_ARTIFACT_INDEX.json','SOURCE_ARTIFACT_MANIFEST.json','DELIVERED_MANIFEST.json','FAILURE_REGISTER.csv','NEXT_EXECUTABLE_ACTIONS.md']
 for p in [C2/n for n in names]+[TI/n for n in ['LOCAL_MCP_SERVER_INVENTORY.json','RESEARCH_AUTOMATION_ARCHITECTURE.md','RESEARCH_TOOL_PERMISSION_AUDIT.md','LOCAL_TOOL_SOURCE_INTEGRITY.json','TOOL_CONFIGURATION_INTEGRITY.json','SCIENTIFIC_STAGE_STATUSES.json']]:
  dest=HERE/'baseline'/p.parent.name/p.name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
  source.append(dict(workspace_relative=p.relative_to(ROOT).as_posix(),snapshot_relative=dest.relative_to(HERE).as_posix(),sha256=sha(p),size=p.stat().st_size))
 save(HERE/'BASELINE_SOURCE_MANIFEST.json',source)
 save(HERE/'STAGE6C2_BASELINE_REVERIFICATION.json',dict(execution='v20261116_06C3',date='2026-11-16 Asia/Calcutta',UTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),checks=checks,original_Gate6A='REJECTED',historical_changes=False,scope='Integrity/read-only replay; not another solver or experimental validation'))
 plan=dict(frozen_before_diagnostic_results=True,original_full_patch_limits=dict(L1=.05,L2=.05,Linf=.05),original_frozen_sampling='81/161 cell-center full patch; bilinear and mean sensitivity retained',hypotheses=['Compatible uniform affine compression is an admissible constant-traction continuum reference for this homogeneous fixture','Native Gauss pressures are approximately a constrained Q1 normal-gap trace projection, producing a shrinking oscillatory edge layer','Conservative supermesh transfer preserves native pressure integral while point sampling may alias it'],physical_values='Read actual native material/BC/mesh before deriving reference; do not insert target-material values',diagnostic_acceptance=dict(native_field_to_constrained_projection_area_L2_relative_max=.005,weak_nullspace_relative_max=1e-10,conservative_transfer_relative_error_max=1e-10,normal_gap_reconstruction_absolute_max_m=1e-12),non_admission='Diagnostic fits do not alter original Gate6A or prove full-system conditioning,contact damage or physical validation',native_execution='Disabled initially; decide only after actual saved-field/rank/reference diagnostics. No identical mesh rerun or stiffness tuning.',next_choice='C/D or retain E if evidence supports; a physical singularity requires proof and is not assumed',software=dict(python=platform.python_version(),native_source='MAPDL2026R1,existing4 compression mesh conditions'))
 save(HERE/'DIAGNOSTIC_PLAN.json',plan)
 print('Both baseline verifiers passed; immutable source snapshots saved; diagnostic questions/limits frozen. No solver launched.')
if __name__=='__main__':main()
