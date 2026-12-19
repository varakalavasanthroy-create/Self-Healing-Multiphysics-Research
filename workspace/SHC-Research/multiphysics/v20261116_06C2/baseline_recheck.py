"""Re-audit the claimed Stage6C numerical screens; no original output writes."""
import json,csv,io,subprocess,sys,re
from common import *

def main():
    fields=[json.loads(p.read_text()) for p in C.glob('*_fields.json')];points=[p for f in fields for p in f['points']]
    quality=list(csv.DictReader(io.StringIO((C/'DEFORMED_MESH_QUALITY.csv').read_text())))
    summary=json.loads((C/'ANALYSIS_SUMMARY.json').read_text());units=json.loads((C/'UNIT_INVARIANCE.json').read_text())
    q=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s',str(C),'-p','test_adverse.py','-v'],capture_output=True,text=True)
    log=q.stdout+q.stderr;(HERE/'HISTORICAL_STAGE6C_TEST_REPLAY.log').write_text(log)
    per_case={f['case']:max(p['native_penetration_m'] for p in f['points'])*1e9 for f in fields}
    result=dict(native_field_sets=len(fields),per_case_final_penetration_max_nm=per_case,reported_0p057398_nm_scope='Fine compression_s3_fkn1 only; not maximum over six variants',final_native_point_penetration_max_nm=max(p['native_penetration_m'] for p in points)*1e9,native_reconstructed_discrepancy_m=max(abs(p['native_penetration_m']+p['reconstructed_gap_m']) for p in points),tangential_projection_residual_m=max(p['tangential_projection_residual_m'] for p in points),minimum_deformed_scaled_jacobian=min(float(p['deformed_scaled_jac_min']) for p in quality),maximum_work_energy_relative_residual=max(p['relative_total_energy_residual'] for p in summary['energy']),unit_checks=units,original_test_replay_methods=int(re.search(r'Ran (\d+) tests',log)[1]),original_test_replay_returncode=q.returncode,scope='Recomputed aggregations from hash-verified original fields; original23 methods replayed read-only with -B. These are not independent native projected coordinates or experimental measurements.')
    save(HERE/'BASELINE_CLAIMS_RECHECK.json',result)
    if q.returncode:raise RuntimeError('Historical regression replay failed')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
