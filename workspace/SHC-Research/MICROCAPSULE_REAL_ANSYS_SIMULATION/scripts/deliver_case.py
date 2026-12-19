"""Publish a source-linked, explicitly diagnostic completed capsule case."""
import datetime,hashlib,html,json,os,shutil,sys,zipfile
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    name='CFD01_L0_A07';case=BASE/'08_fluent_cases'/name;v=BASE/'12_animation_videos'/name
    proof=json.loads((BASE/'14_numerical_verification'/f'{name}_acceptance.json').read_text());evidence=json.loads((BASE/'14_numerical_verification'/f'{name}_evidence_animation.json').read_text());mat=json.loads((BASE/'13_matlab_validation'/name/'MATLAB_VALIDATION_AND_VIDEO.json').read_text());native=json.loads((v/'NATIVE_VIDEO_VERIFICATION.json').read_text());readback=json.loads((BASE/'14_numerical_verification'/f'{name}_native_readback/RESULT.json').read_text());state=json.loads((case/'execution.json').read_text());history=json.loads((case/'history.json').read_text());dispatch=json.loads((BASE/'17_execution_logs'/f'{name}_dispatch.json').read_text())
    assert evidence['status']=='TRACEABILITY_PASSED' and mat['passed'] and native['passed'] and readback['source_files_unchanged']
    last=history[-1];initial=history[0]['total_liquid_m3'];now=datetime.datetime.now(datetime.timezone.utc).isoformat()
    report=f'''# CFD01: actual finite-capsule native Fluent result

Execution: {name}. Report UTC: {now}. Native flow ID: `{dispatch['prefect_flow_id']}`. Solver: ANSYS Fluent2026R1, double precision,1CPU. PyFluent0.43.0; Gmsh4.15.2; MATLAB{mat['matlab']}. Inputs: per-case geometry/setup/solution JSON and loaded source snapshots.

**Actual solver fields and video traceability VERIFIED. Original release-resolution gate FAILED. Quantitative prediction and experimental validation NOT ESTABLISHED.** This is a diagnostic prescribed-opening flow result, not a simulated shell fracture or completed healing process.

## Actual outputs

* `12_animation_videos/{name}/fluent_capsule_release_straight_NATIVE_DIAGNOSTIC.mp4`: native Fluent PNGs with factual time/status text in blank margins; no Matplotlib/PyVista fluid rendering.
* `12_animation_videos/{name}/fluent_capsule_release_straight_DIAGNOSTIC.mp4`: the same native cell fields with actual CAD matrix/shell context, opening zoom and inventory curves.
* `12_animation_videos/{name}/native_preview.gif`, `preview.gif`: actual-state previews.
* `11_animation_frames/{name}/native/`: original unmodified Fluent PNGs and native solution animation files.
* `09_fluent_transient_data/{name}/`: automatic and explicit native DAT states at multiple physical times.
* `08_fluent_cases/{name}/initialized.cas.h5`, `final.cas.h5`, matching DAT files, `native.trn`, `liquid_flux.out`, `residuals.out`, complete configuration and source snapshot.
* `06_fluent_geometry/CFD01/CFD01_assembly_L0.step` and BREP/XAO: separate matrix/shell/fluid2D sections; `07_fluent_meshes/CFD01_L0/CFD01_fluent.msh` and topology.npz.

## Measured numerical outcomes

| Quantity | Actual value |
|---|---:|
| Completed physical steps |{state['steps_completed']}|
| Physical end time |{proof['final_time_s']*1e6:.6f} microseconds|
| Distinct saved states / nonzero states |{proof['saved_states']} / {proof['unique_nonzero_states']}|
| Native convergence announcements |{proof['native_convergence_announcements']} (includes initialization)|
| Initial finite liquid inventory |{initial*1e12:.9f} nL|
| Final liquid inside capsule ROI |{proof['final_capsule_liquid_m3']*1e12:.9f} nL|
| Final liquid in crack ROI |{proof['final_crack_liquid_m3']*1e12:.9f} nL|
| Final liquid in other openings/vent ROI |{proof['final_other_openings_liquid_m3']*1e12:.9f} nL|
| Capsule depletion |{proof['core_release_fraction']*100:.6f}% of initial inventory|
| Crack void volume filled |{proof['crack_filling_fraction']*100:.6f}%|
| Max saved-cell alpha>=0.5 x advance beyond outer shell |{proof['x_front_alpha05_m']*1e6:.6f} micrometres|
| Volume-equivalent occupied crack length |{proof['equivalent_crack_liquid_length_m']*1e6:.6f} micrometres|
| Max relative global liquid mass residual |{proof['max_abs_mass_balance_relative']:.9g} (tolerance0.001)|
| Net liquid supplied through boundaries |{proof['net_boundary_liquid_volume_m3']:.9g} m3|
| Initial sphere/discrete inventory difference |{state['initial_sphere_inventory_error']*100:.9g}%|
| Native runtime |{state['elapsed_s']/60:.3f} minutes|
| MP4 decoded frames / size / playback |{mat['frame_count']} /1920x1080 /{mat['playback_duration_s']:.3f}s|

The two penetration measures differ because the meniscus is curved and partially fills cells/cross-sections. They are not interchangeable with filled area or healing efficiency. All3D-equivalent volumes use a fixed117.6micrometre reporting depth; the actual solve is2D. Core inventory remains about99.85%: the limited filling is **not caused by exhausting the liquid supply**. The front slows/stalls during the30microsecond observation. Do not extrapolate full crack filling or mechanical healing from this result.

Saved peak-speed dimensionless screens: Re={proof['Re_aperture_peak']:.6g}, Ca={proof['Ca_peak']:.6g}, We={proof['We_aperture_peak']:.6g}, Bo={proof['Bo_aperture']:.6g}. Laminar flow is appropriate for this low-Re demonstration; early inertia and interface effects prevent assuming exact Lucas–Washburn behaviour. Saved-speed/min-edge Courant screen={proof['saved_speed_Courant_screening']:.6g}; low Courant does not prove spatial accuracy.

## Independent proof and failed gates

A fresh Fluent session reopened the1microsecond and30microsecond DAT files with zero iterations. Their saved physical times matched, and maximum absolute alpha difference was0 for each. The source case/data checksums were unchanged. See `14_numerical_verification/{name}_native_readback/RESULT.json`.

MATLAB independently integrated cell areas and initial/final phase fields, reproduced core/crack/total inventories, checked native boundary-flux balance, encoded the videos and decoded all31frames. Transport was compared only with a separately labelled ideal reservoir-slit reference; it is not an exact analytical solution of this finite capsule/neck/vent geometry. **Transport analytical cross-verification remains NOT ESTABLISHED.**

The original resolution screen requires volume-equivalent occupied length >=4micrometres (two nominal wall cells). Actual length is1.755micrometres, so that screen remains FAILED in the original acceptance JSON. It was not relaxed. A separate evidence-only decision permits diagnostic visualization because the requested native transient, distinct fields/DAT/images, capsule depletion, crack gain and conservation checks pass. This does not promote the scientific admission alias or authorize CFD02–CFD10.

Possible causes of limited release include contact-line behaviour at the abrupt opening, gas replacement/wetting and numerical pinning. The1.8micrometre opening length is inadequately qualified by the original approximately2micrometre wall sizing. These are hypotheses, not established diagnoses. A focused refinement diagnostic now resolves the opening with nominal0.5micrometre cells and uses a smaller time step. Grid, timestep and partition all change in that diagnostic, so it cannot independently certify mesh convergence. Its actual status/results are recorded separately under CFD01_L1_A01 and refinement_diagnostic_01.

## Structural and healing status

Matrix/shell walls are fixed. Right rupture opening and left gas access are prescribed at CFD initialization. **No mechanical load caused the opening in this model. No shell rupture, crack propagation, curing or mechanical recovery was computed.** Compatible target shell/interface/matrix fracture and chemistry calibration are missing. See03_mechanical_geometry/MECHANICAL_READINESS.md and02_research_materials/MATERIAL_AND_GEOMETRY_BASIS.md.

Other crack cases remain gated, rather than renaming this straight case. The automatic CFD02–05 campaign correctly stopped after the original acceptance failed. All earlier failed attempts and the rejected slit result remain preserved; source audits document their actual outcomes.

## Reproduction and continuation

Use the existing research root/environment; no reinstall is needed. Preserve the original mesh at07_fluent_meshes/CFD01_L0. Once the current solver has stopped, a new unused attempt can repeat the numerical protocol:

```powershell
.venv\\Scripts\\python.exe MICROCAPSULE_REAL_ANSYS_SIMULATION\\scripts\\dispatch.py CFD01 --attempt A20 --level 0 --steps 1200 --dt 2.5e-8 --cadence 40 --processors 1
```

This submits a new Prefect flow with source snapshot and strict solver/resource locking; an active engineering application causes refusal. Existing IDs refuse overwrite. Exact loaded sources are preserved per attempt. Do not regenerate the original L0 using a later geometry policy and describe it as the same mesh. Native source, mesh topology, source SHA256 and input JSON are the references.

The normal finalizer enforces the original numerical screen and produces no admitted video when it fails. Evidence-only visualization requires a separate verified decision and labels. `scripts/evidence_postprocess.py` and `scripts/native_movie.py` document the executed export path. Do not rerun their completed output IDs; they refuse overwrite. Windows reboot recovery is not tested by this run. Prefect/native processes and the bounded refinement analyzer execute independently of Codex availability; no LLM decides numerical pass/fail.
'''
    rp=BASE/'15_reports'/f'{name}_FINAL_DIAGNOSTIC_REPORT.md'
    if rp.exists():raise FileExistsError('Do not replace final case report')
    rp.write_text(report,encoding='utf-8')
    def link(p):return Path(os.path.relpath(p,BASE)).as_posix()
    native_mp4=Path(native['video']);annotated=Path(mat['video']);poster=BASE/'11_animation_frames'/name/'annotated_evidence/frame_0030.png'
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Actual capsule Fluent result</title><style>body{{font:17px/1.5 system-ui;background:#eef2f6;color:#152c42;margin:0}}main{{max-width:1200px;margin:auto;padding:24px}}video,img{{max-width:100%;height:auto}}.warning{{background:#fff0d6;border-left:6px solid #a85609;padding:16px}}a{{color:#005da7}}</style><main><h1>Actual finite-capsule Fluent result · CFD01</h1><p>ANSYS2026R1 ·1200converged steps ·31saved states ·0–30µs</p><p class="warning">DIAGNOSTIC: prescribed openings, parameterized material inputs. Limited release:0.877% of crack volume filled; half-liquid front3.06µm beyond shell. Original resolution screen FAILED; mesh/time and experimental validation OPEN. No computed mechanical rupture, curing or recovery.</p><h2>Native Fluent video</h2><video controls preload="metadata" poster="{link(poster)}" src="{link(native_mp4)}"></video><p><a href="{link(native_mp4)}">Download native MP4</a> | <a href="{link(v/'native_preview.gif')}">Native GIF</a></p><h2>Actual fields with CAD context and opening zoom</h2><video controls preload="metadata" poster="{link(poster)}" src="{link(annotated)}"></video><p><a href="{link(annotated)}">Download annotated MP4</a> | <a href="{link(v/'preview.gif')}">GIF</a> | <a href="{link(poster)}">30µs frame</a></p><p><a href="{link(rp)}">Full scientific result and limitations</a> | <a href="01_previous_output_audit/PREVIOUS_ANIMATION_FAILURE_AUDIT.md">Previous output audit</a> | <a href="06_fluent_geometry/CFD01/CFD01_assembly_L0.step">Editable CAD section</a> | <a href="08_fluent_cases/{name}/final.cas.h5">Native final case</a> | <a href="08_fluent_cases/{name}/final.dat.h5">Native final data</a></p><p>Native PNGs, raw fields and DAT time mappings are preserved. No external scripts, analytics or public sharing endpoint.</p></main></html>'''
    (BASE/'RESULTS.html').write_text(page,encoding='utf-8')
    print(json.dumps({'report':str(rp),'native_video':str(native_mp4),'annotated_video':str(annotated),'gallery':str(BASE/'RESULTS.html')},indent=2))
if __name__=='__main__':main()
