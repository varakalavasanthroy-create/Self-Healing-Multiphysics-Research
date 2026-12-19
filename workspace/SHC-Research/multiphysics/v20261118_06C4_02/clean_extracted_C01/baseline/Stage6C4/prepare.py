"""Freeze separate-patch criteria and verify sources before any new solve."""
from common import *
import subprocess, shutil, platform, importlib.metadata
def main():
 paths=[PRIOR/n for n in ['MATH_DERIVATION.md','MESH_REFINEMENT_DECISION.md','PRESSURE_TRACE_ANALYSIS.csv','CONTACT_EDGE_ERROR_DIAGNOSTICS.md','SPATIAL_PRESSURE_COMPARISON.csv','STAGE6C3_CONTACT_ADMISSION.json','PROJECTION_DIAGNOSTICS.json','CONTACT_FORCE_ACCOUNTING.csv','NATIVE_EXPORT_MANIFEST.json','BASELINE_SOURCE_MANIFEST.json','EXTERNAL_NATIVE_BINARY_INDEX.json','TOOLCHAIN_SECURITY_CHECK.json','projection_diagnostic.py','export_native.py','field_analysis.py','verify.py']]
 paths+=list((PRIOR/'native_exports').glob('*.json'))
 integ=HERE.parent/'toolchain_integration_20261116_01'
 paths+=[integ/n for n in ['LOCAL_MCP_SERVER_INVENTORY.json','LOCAL_PLUGIN_INVENTORY.json','LOCAL_SKILL_INVENTORY.json','RESEARCH_AUTOMATION_ARCHITECTURE.md']]
 paths+=[ROOT/'skills'/n/'SKILL.md' for n in ['simulation-failure-diagnosis','microcapsule-mesh-validator','composite-fracture-analysis']]+[ROOT/'docs/BLOCKERS.md']
 records=[]
 for p in paths:records.append(dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size))
 # Verify prior exports AND their actual original RSTs, not just existing filenames.
 for r in load(PRIOR/'NATIVE_EXPORT_MANIFEST.json'):
  if sha(PRIOR/r['path'])!=r['sha256'] or sha(r['native_RST'])!=r['native_RST_sha256']:raise ValueError('Historical export/native integrity failure')
 result=subprocess.run([sys.executable,'-B',str(PRIOR/'verify.py'),'--live-root',str(ROOT)],cwd=ROOT,capture_output=True,text=True)
 note(HERE/'PRIOR_READ_ONLY_VERIFICATION.log',result.stdout+result.stderr)
 if result.returncode:raise ValueError('Prior verification failed')
 registry=PRIOR/'CORRECTED_240_CASE_REGISTRY.csv'
 if not registry.exists():registry=HERE.parent/'v20261116_06C2/CORRECTED_240_CASE_REGISTRY.csv'
 # C3 stores its unchanged canonical registry in the baseline snapshot.
 if not registry.exists():
  choices=list((PRIOR/'baseline').rglob('CORRECTED_240_CASE_REGISTRY.csv'))
  if not choices:raise FileNotFoundError('Canonical registry missing')
  registry=choices[0]
 shutil.copyfile(registry,HERE/'CORRECTED_240_CASE_REGISTRY.csv');records.append(dict(path=registry.relative_to(ROOT).as_posix(),sha256=sha(registry),bytes=registry.stat().st_size))
 save(HERE/'SOURCE_MANIFEST.json',records)
 plan=dict(execution=HERE.name,frozen_utc=now(),units='m,N,Pa in analysis; native m,MN,MPa for force scaling only',new_geometry='Two 1mm x 1mm x 1mm cubes, y in [-1mm,0] and [0,1mm], completely duplicated interface',material=dict(E_Pa=3.4e9,nu=.35,status='EXPLICIT_HOMOGENEOUS_BENCHMARK_ASSUMPTION_REUSED_NOT_PMMA_CALIBRATION'),load=dict(top_pressure_Pa=1e6,area_m2=1e-6,force_N=1.),reference='Uniaxial stress: sigma_yy=-p; u_y=-p/E*(y+H), u_x=nu*p/E*x, u_z=nu*p/E*z. Minimal compatible tangential anchors on bottom/top; all interface normal DOFs free.',screening=[dict(name='AL_GAUSS',k2=0,k4=0),dict(name='AL_PROJECTED',k2=0,k4=3),dict(name='NORMAL_LM_DUAL',k2=3,k4=4),dict(name='PURE_LM_NODAL',k2=4,k4=1)],initial_screen_budget=4,not_screened='Normal-LM nodal and pure-LM dual redundant within four-run budget; normal-LM dual chosen to exercise documented recommended dual representation. No Gauss+LM or MPC.',patch_limits=dict(pressure_L1=.01,pressure_L2=.01,pressure_Linf=.01,force_relative=.001,support_equilibrium_relative=1e-6,displacement_relative=.005,penetration_m=1.5625e-9,min_scaled_Jacobian=.9,complementarity_work_fraction=.003,no_errors=True,no_penalty_fallback=True),rationale='1% pressure allows native storage/integration error but rejects meaningful edge oscillation; 0.1% contact-force consistency stricter than prior 0.91% discrepancy; 1e-6 equilibrium is achievable linear patch balance; 0.5% displacement accommodates <=1.5625nm penetration relative to 588.2nm top displacement. Jacobian0.9 is conservative for generated cubes. These are numerical fixture criteria, not universal physical standards.',original_limits=dict(L1=.05,L2=.05,Linf=.05,penetration_m=1.5625e-9),resources=dict(SMP_CPUs=2,memory_MB=1024,minimum_available_GiB=8,deadline_seconds=180,terminate_processes=False),conditional_followup='Only after a coarse patch passes, qualify selected representation with n=4,8,12 cubes and an x/z axis rotation check. Transfer to one original coarse case only after patch qualification; never automatically open Gate6A.',downstream_dispatch=False,experimental_validation='NONE')
 save(HERE/'FROZEN_PLAN.json',plan)
 save(HERE/'ENVIRONMENT.json',dict(utc=now(),python=platform.python_version(),platform=platform.platform(),packages={n:importlib.metadata.version(n) for n in ['numpy','scipy','ansys-mapdl-reader','prefect','mcp','psutil']},solver=str(EXE),solver_sha256=sha(EXE)))
 print('Prior package verified; source hashes recorded; criteria frozen. No new native process launched.')
if __name__=='__main__':main()
