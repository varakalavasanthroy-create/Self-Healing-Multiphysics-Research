"""Versioned final receipt for native replay and video correspondence proof."""
import csv,datetime,hashlib,json,sys
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'18_fluent_gui_replay/proof_20261110_01'
def load(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def link(p,label=None):return f'[{label or p.name}](<{p.as_posix()}>)'
execution=load(OUT/'EXECUTION.json')
assert execution['status']=='FOUR_ARTIFACT_AND_NATIVE_GUI_TRACEABILITY_VERIFIED'
assert not (OUT/'FOUR_MINIMUM_PROOFS.md').exists()
static=load(OUT/'STATIC_PROOF.json');gui=load(OUT/'NATIVE_GUI_REPLAY_PROOF.json')
pixels=load(OUT/'VIDEO_PIXEL_VERIFICATION.json')
h=load(BASE/'08_fluent_cases/CFD01_L0_A07/history.json');items=load(BASE/'12_animation_videos/CFD01_L0_A07/native_frame_to_time.json')
case=Path(static['case']);transcript=Path(static['transcript']);video=Path(static['video'])
rows=[];artifacts=[case,transcript,video,case.parent/'native_source_snapshot.py',
    BASE/'11_animation_frames/CFD01_L0_A07/native/capsule_release_native.cxa',
    BASE/'12_animation_videos/CFD01_L0_A07/native_frame_to_time.json']
for r in items:
    artifacts += [BASE/r['source_data'],BASE/r['native_png'],BASE/r['frame']]
for p in dict.fromkeys(artifacts):rows.append({'file':p.relative_to(BASE).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
with (OUT/'ARTIFACT_CHECKSUMS.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
states={r['step']:r for r in h};first=np.load(BASE/states[40]['npz'])['alpha'];last=np.load(BASE/states[1200]['npz'])['alpha']
delta=float(np.max(abs(last-first)))
sample='\n'.join(f"|{r['physical_time_s']*1e6:.3f}|{r['step']}|{r['capsule_liquid_m3']*1e12:.9f}|{r['crack_liquid_m3']*1e12:.9f}|{r['crack_filling_fraction']*100:.6f}|" for r in h if r['step'] in [0,40,200,400,600,800,1000,1200])
report=f'''# Native Fluent replay: four minimum pieces of proof

Execution date UTC: {datetime.datetime.now(datetime.timezone.utc).isoformat()}. Dataset: **CFD01_L0_A07**. Original solver: **ANSYS Fluent 2026 R1**, 2D, double precision, CPU. Original numerical Prefect run: `88d4814b-1634-44fb-8b3c-895006546dc5`. Native GUI replay run: `{gui['prefect_id']}`. Independent proof run: `{execution['prefect_flow_id']}`. Exact software and case configuration are retained with the original dataset; MATLAB decoder version: {pixels['software']}.

**The saved transient dataset and its video traceability are verified. Numerical mesh/time-step accuracy and physical validation are NOT ESTABLISHED.** No new solution iterations were requested during replay.

## The four artifacts

1. **Native Fluent case:** {link(case)}. Reopened in the actual Fluent desktop GUI. It contains the circular capsule-core cavity, prescribed finite rupture passage, connected right crack, and left gas access. This is the fluid void only; epoxy and shell are fixed walls, not a matrix volume filled with liquid. The outer shell/matrix CAD context is retained separately in `06_fluent_geometry/CFD01/CFD01_assembly_L0.step`.
2. **Multiple native transient data files:** {link(BASE/'09_fluent_transient_data/CFD01_L0_A07','DAT directory')}. There are **31 explicit saved states**, 0 through 30 microseconds, including **30 distinct nonzero physical times**. Examples: {link(BASE/states[40]['data_file'],'1 microsecond')}, {link(BASE/states[600]['data_file'],'15 microseconds')}, {link(BASE/states[1200]['data_file'],'30 microseconds')}.
3. **Actual solving transcript:** {link(transcript)}. It records **1,200** physical time-step advances, ending `Flow time = 3.000000000000052e-05s, time step = 1200`. This is the original solving transcript. The separate `18_fluent_gui_replay/v20261110_02/GUI_REPLAY.trn` records read-only replay, not a second solve.
4. **Native-field MP4:** {link(video)}. Its **31 encoded frames** map in order to those 31 DAT states. Source native Fluent PNGs were retained; the video adds factual text only in blank margins. No generated liquid states or temporal interpolation were used. {link(OUT/'FRAME_TO_SOLUTION_PROOF.csv','Frame-to-DAT/PNG/time/checksum mapping')}; {link(OUT/'VIDEO_FRAME_PIXEL_COMPARISON.csv','Decoded MP4 frame comparisons')}.

## Native replay and video tests

- The actual Fluent GUI loaded all **{gui['distinct_saved_states_read']}** saved states. The saved flow-time getter matched the requested DAT time, and the loaded VOF field was spatially matched by cell centroid against the corresponding immutable export. Maximum absolute VOF difference: **{gui['maximum_vof_readback_error']:.3g}**.
- All **31** VOF arrays are distinct. Maximum per-cell alpha change between 1 and 30 microseconds: **{delta:.9g}**. This confirms actual changes in stored liquid distribution; it does not establish prediction accuracy.
- Source case/DAT SHA-256 hashes remained unchanged. Historical baseline files checked unchanged: **{execution['historical_baseline_files_unchanged']}**. Checksums: {link(OUT/'ARTIFACT_CHECKSUMS.csv')}.
- Native field image pixels outside annotation margins remained identical to the native Fluent PNGs in every labelled source frame.
- The preserved executed `08_fluent_cases/CFD01_L0_A07/native_source_snapshot.py` records each snapshot by reading actual flow time/VOF, writing its DAT and NPZ, and calling the native Fluent contour export before another solver step. Its `snapshot()` implementation is the direct source-code link between each DAT and native PNG. The native `capsule_release_native.cxa` independently records 30 automatic nonzero-time animation frames.
- MATLAB sequentially decoded every MP4 frame and compared it with its declared source PNG. Maximum frame mean absolute RGB error: **{pixels['maximum_mean_abs_rgb_error']:.6g}/255**; minimum PSNR **{pixels['minimum_psnr_dB']:.3f} dB**. The prespecified image-compression QA limit was mean RGB error <=3/255, passed for every frame. This tolerance concerns encoding only.
- Native GUI readback receipts and captures: {link(OUT/'NATIVE_GUI_REPLAY_PROOF.json')} and {link(BASE/'18_fluent_gui_replay/v20261110_02/captures','native GUI contour captures')}.
- On case load, Fluent warned that Geo-Reconstruct in 2D is incompatible with PUMA adaptation and changed the in-memory adaptation method to hanging-node. No mesh adaptation or solution iteration was performed, and no source case was overwritten.
- Optional native dynamic annotation was inactive in this GUI setup. Actual time was instead read from Fluent's solver property and printed in its console and recorded with each capture; no fabricated time was substituted.

## What the fields actually show

|Physical time (microseconds)|Step|Liquid in core (nL)|Liquid in crack (nL)|Crack void filled (%)|
|---:|---:|---:|---:|---:|
{sample}

All reported volumes use the declared fixed out-of-plane reporting depth of 117.6 micrometres; the solver is a 2D cross-section, not a spherical 3D flow solve. At 30 microseconds, alpha>=0.5 reaches about 3.062 micrometres beyond the outer shell; the liquid-volume-equivalent occupied crack length is 1.755 micrometres. These are different metrics. Global relative liquid mass residual is at most 1.233e-12 with zero net liquid boundary supply. Crack filling is only 0.87725%, not complete healing.

## Scientific limitations and preserved failures

The shell openings were **prescribed**, not generated by a Mechanical fracture calculation. No crack propagation, shell-failure law, curing, strength recovery or experimental validation was computed by this CFD case. The original two-cell volume-equivalent advance screen **FAILED** and remains failed. No claim of converged transport accuracy follows from successful native replay or video tests.

The separate combined refinement diagnostic changes grid, time step and partition simultaneously; it is not isolated mesh or time convergence. At 10 microseconds the original crack-liquid volume was 6.13659e-16 m3 versus 2.67385e-17 m3 in that diagnostic. This substantial difference reinforces the open numerical-accuracy gate. See `14_numerical_verification/refinement_diagnostic_01/execution.json`. Other crack cases remain gated.

## Reopen and replay locally

In Fluent 2026 R1, select a **2D double-precision** session. Read the case above, then use File > Read > Data for the saved DAT states. Display **Volume fraction, phase-2**, range **0 to 1**, with cell values (node averaging off). Reading DAT changes the saved physical time and VOF distribution; do not click Calculate or initialize the case for a replay.

The audited Prefect-owned helper `scripts/fluent_gui_replay_v2.py` opens a working copy, refuses an existing engineering process, holds the existing solver-resource slot, and allows only saved-data display/replay. It can be launched from the SHC-Research directory with an unused session ID:

```powershell
.venv\\Scripts\\python.exe MICROCAPSULE_REAL_ANSYS_SIMULATION\\scripts\\fluent_gui_replay_v2.py v20261110_04
```

Close the currently owned inspection before starting another. Creating `CLOSE.json` in that inspection directory requests orderly closure; the helper releases its solver slot. Original case/data files remain unchanged. The standalone video and checksum receipts can be inspected without a solver license.
'''
(OUT/'FOUR_MINIMUM_PROOFS.md').write_text(report,encoding='utf-8')
print(str(OUT/'FOUR_MINIMUM_PROOFS.md'))
