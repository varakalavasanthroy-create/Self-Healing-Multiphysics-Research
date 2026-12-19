"""Evidence audit of the rejected slit animation; preserve all originals."""
import datetime,hashlib,json,sys,urllib.request
from pathlib import Path
import numpy as np
from PIL import Image
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent
OUT=BASE/'01_previous_output_audit';OUT.mkdir(exist_ok=True)

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def main():
    sim=ROOT/'simulation_capsule_healing/v20261109_01';case=sim/'fluent/common_middle_03';animation=sim/'animations/common_middle_03_v2'
    history=json.loads((case/'history.json').read_text());manifest=json.loads((animation/'frame_manifest.json').read_text());exec=json.loads((case/'execution.json').read_text());comparison=json.loads((case/'comparison.json').read_text())
    samples=[];first=None;field_hashes=set()
    for r in manifest:
        p=ROOT/r['source_npz'];a=np.load(p);alpha=a['alpha'];field_hashes.add(hashlib.sha256(alpha.tobytes()).hexdigest())
        if first is None:first=alpha.copy()
        samples.append({'step':r['step'],'time_s':float(a['time_s']),'alpha_L1_difference_from_initial':float(np.mean(abs(alpha-first))),'max_speed_m_s':float(np.hypot(a['u'],a['v']).max()),'mean_speed_m_s':float(np.hypot(a['u'],a['v']).mean()),'source_hash_matches':sha(p)==r['source_sha256']})
    files=[]
    for p in sim.rglob('*'):
        if p.is_file() and (p.suffix in ['.py','.msh','.trn','.mp4','.gif'] or p.name.endswith(('.cas.h5','.dat.h5')) or p.name in ['execution.json','history.json','frame_manifest.json','setup.json']):
            files.append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
    for n in ['scripts/run_healing_native.py','scripts/render_healing_fields.py','shc/healing_benchmark.py','scripts/run_healing_flow.py','scripts/run_finite_healing_native.py','shc/finite_capsule_mesh.py']:
        p=ROOT/n;files.append({'path':n,'bytes':p.stat().st_size,'sha256':sha(p)})
    result={'execution_id':'previous_animation_audit_20261110','date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_directory':case.relative_to(ROOT).as_posix(),'animation_directory':animation.relative_to(ROOT).as_posix(),'classification':'SEPARATE_SIMPLIFIED_RESERVOIR_SLIT_BENCHMARK_REJECTED_FOR_CAPSULE_OBJECTIVE','steps_completed':exec.get('steps_completed'),'saved_field_states':len(manifest),'unique_alpha_states':len(field_hashes),'distinct_nonzero_saved_times':len({r['time_s'] for r in samples if r['time_s']>0}),'samples':samples,'comparison':comparison,'inventory':files,'native_animation_definition_configured':False,'reason_native_animation_statement':'Reviewed original adapter and renderer; original movie uses exported native NPZ cells, not native solution-animation recording','capsule_in_solved_domain':False,'shell_opening_in_solved_domain':False,'mechanical_failure_in_this_run':False}
    (OUT/'PREVIOUS_OUTPUT_EVIDENCE.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    d=comparison;last=samples[-1];initial=samples[0]
    text=f'''# Previous animation failure audit

Execution: previous_animation_audit_20261110. Date: {result['date_utc']}. Solver: Fluent2026R1 / PyFluent0.43.0; original parameters are in `{case.relative_to(ROOT)}/execution.json`. Original files are preserved.

The output is **rejected for the requested capsule-release objective**. It is retained as a separate simplified reservoir-fed slit benchmark. Its actual transient solve and its unsuitable geometry are distinct findings.

| Question | Evidence-backed answer |
|---|---|
| 1. More than one physical step? | Yes: {exec.get('steps_completed')} native steps to {d['final_time_s']:.9g} s. See native.trn and history.json. |
| 2. Distinct nonzero times saved? | Yes: {result['distinct_nonzero_saved_times']} nonzero saved times; {len(manifest)} total states. |
| 3. Actual two-phase VOF? | Yes: native phase-2 SV_VOF exports and case/setup files; phase bounds checked. |
| 4. Did the interface advance? | Yes within the slit: equivalent front {d['volume_equivalent_front_m']*1e6:.6f} um, advance {d['advance_m']*1e6:.6f} um from a prescribed 100 um initial patch. This is not capsule release. |
| 5. Capsule cavity? | No. The solved mesh is a 400 x 10 um rectangle. |
| 6. Shell rupture opening? | No. |
| 7. Capsule-to-crack connection? | No capsule exists in this solved domain. |
| 8. Load/shell failure computed? | No. This is a separate fluid-only benchmark. |
| 9. Static/repeated states? | {len(field_hashes)} unique alpha arrays across {len(manifest)} saved states; MP4 decoded51frames. No synthetic interpolated states. The poster/first frame is intentionally t=0. |
| 10. Why zero cell speed? | Initial standard initialization sets velocity to zero: maximum {initial['max_speed_m_s']:.6g} m/s at t=0. At final time, maximum is {last['max_speed_m_s']:.6g} m/s and mean {last['mean_speed_m_s']:.6g} m/s. A still first frame cannot show later movement. |
| 11. Exact fixture generator? | `shc/healing_benchmark.py::rectangular_mesh`, called by `scripts/run_healing_native.py`. Each native case retains its loaded source snapshots. Initial patch: x<=100um. Inlet phase fraction:1.0. |
| 12. Supporting files? | `{case.relative_to(ROOT)}/slit.msh`, initialized_ready.cas.h5/.dat.h5, checkpoint pairs, final.cas.h5/.dat.h5, native.trn, residuals.out, liquid_flux.out, setup.json, history.json, execution.json. Full hashed inventory: PREVIOUS_OUTPUT_EVIDENCE.json. |

The original native adapter did not define Fluent solution-animation objects. `scripts/render_healing_fields.py` rendered the actual saved cell fields to PNGs; MATLAB VideoWriter encoded MP4 and VideoReader checked51frames. This produces a genuine computed slit animation, but it does not satisfy a microcapsule geometry or fracture-to-flow requirement.

The fine-mesh campaign failed near169.875us with AMG divergence/floating-point failure. Two late stopped-time snapshots are invalid; see the preserved `research/advanced_multiphysics/v20261109_01/INVALID_FINE_SNAPSHOTS.json`. Spatial/time independence remains unestablished. Low integrated mass residual cannot compensate for the failed numerical study.

Prefect campaign e57b011e-6e18-4ae5-8401-6a25a6a5bcbb is FAILED; the separate middle-grid MP4 encoding flow67234762-2cb2-4302-958b-f96162d3d063 completed. Both are source records, not evidence of capsule rupture. Existing reports and media are not overwritten. New capsule work is an independent, explicitly parameterized prescribed-opening demonstration, authorized by the current user instruction; it does not retroactively certify this slit benchmark.
'''
    (OUT/'PREVIOUS_ANIMATION_FAILURE_AUDIT.md').write_text(text,encoding='utf-8');print(json.dumps({k:result[k] for k in ['steps_completed','saved_field_states','unique_alpha_states','distinct_nonzero_saved_times']},indent=2))
if __name__=='__main__':main()
