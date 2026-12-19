from common import *
import numpy as np
def main():
 from ansys.mapdl import reader
 folder=HERE/'NATIVE_CONTACT_ATTEMPTS/ORIGINAL_CYLINDER_PURE_LM';r=reader.read_binary(folder/'patch.rst');un,uv=r.nodal_solution(r.nsets-1);U={int(n):v[:3] for n,v in zip(un,uv)};X={int(n):v for n,v in zip(r.mesh.nnum,r.mesh.nodes)};d=load(folder/'ORIGINAL_DIAGNOSTIC_RESULT.json')
 gaps=[float((X[b]+U[b]-X[a]-U[a])[1]) for f in d['native_fields'] for a,b in zip(f['lower'],f['upper'])]
 save(HERE/'ORIGINAL_NATIVE_GAP_CHECK.json',dict(native_max_penetration_m=max(0,max(v for f in d['native_fields'] for v in f['native_penetration_m'])),geometric_max_penetration_m=max(0,-min(gaps)),source_RST_sha256=sha(folder/'patch.rst'),criterion_m=1.5625e-9,scope='Original pure LM coarse compression only; penetration success does not resolve boundary pressure or overconstraint',pressure_native_nodal_reference_Linf=d['native_nodal_reference_Linf'],Gate6A='REJECTED'))
 stages=[
 (1,'HISTORICAL_SCOPED_IMPLEMENTATION','240 identities and analytical fixtures retained; no new MATLAB execution'),
 (2,'CONDITIONAL_EXECUTIONS_ONLY','Four historical capsule structural IDs, no physical fracture admission'),
 (3,'INTEGRITY_REVERIFIED','Historical/source/native hashes, portable replay; field validity remains separately assessed'),
 (4,'HISTORICAL_SCOPED_BENCHMARKS','Native CINT domain limitations retained'),
 (5,'HISTORICAL_SCOPED_J_METHOD','Homogeneous stationary reference scope; no contact/heterogeneous inheritance'),
 (6,'REJECTED_ORIGINAL; LIMITED_PATCH_PASS','Seven new separate patch solves, one original diagnostic. Original full-patch pressure rejection remains; general stability conditional'),
 (7,'BLOCKED','Original contact and contact-compatible fracture prerequisites unsatisfied'),
 (8,'BLOCKED','No calibrated shell/interface damage and breach evidence'),
 (9,'BLOCKED','No physical breach/core-to-crack connected release geometry'),
 (10,'BLOCKED','Zero production Fluent admission; prescribed opening is not rupture'),
 (11,'BLOCKED_FOR_PRODUCTION','Target wetting, retention and delivery validation incomplete'),
 (12,'BLOCKED','Target catalyst/formulation kinetics/rheology uncalibrated'),
 (13,'BLOCKED','No admitted cure/healed-material law or independent recovery data'),
 (14,'PENDING_EXPERIMENTAL_EVIDENCE','No matched independent experiments or validated design recommendation')]
 save(HERE/'FOURTEEN_STAGE_STATUS.json',[dict(stage=n,status=s,reason=t,evidence='CORRECTED_240_CASE_REGISTRY.csv; STAGE6C4_CONTACT_ADMISSION.json; historical toolchain roadmap',new_physical_validation=False) for n,s,t in stages])
 with (HERE/'FAILURE_REGISTER.csv').open('a',newline='',encoding='utf-8') as handle:
  w=csv.DictWriter(handle,fieldnames=['id','status','reason','evidence']);w.writerows([
   dict(id='WINDOWS_FILENAME_CASE',status='CORRECTED_METADATA',reason='execution.json and EXECUTION.json are same filename on Windows; classify solver/postprocessing by JSON mode. Counts8 solves2 probes, never20 solves.',evidence='EXECUTION_COUNTS.json'),
   dict(id='PRESEAL_REPORT_TEMPLATE_GUARD',status='RESOLVED_SOFTWARE_GUARD',reason='Exact QA text match failed on lower-case wording after two draft corrections; resume applied remaining explicit edits, preserving working drafts. No numerical result changed.',evidence='PRESEAL_QA_CORRECTIONS.json')])
 note(HERE/'WORKING_DRAFTS/README.md','These are preserved pre-seal drafts/intermediate31-test records, not final scientific decisions. Final reports,34-test results and corrected native/probe provenance are at the package root. PRESEAL_QA_CORRECTIONS.json records hashes and reason; no prior version or native solver file was modified.\n')
 print('Final original gap,14-stage statuses and exact failure history recorded.')
if __name__=='__main__':main()
