# CFD01: actual finite-capsule native Fluent result

Execution: CFD01_L0_A07. Report UTC: 2026-11-10T06:58:44.438453+00:00. Native flow ID: `88d4814b-1634-44fb-8b3c-895006546dc5`. Solver: ANSYS Fluent2026R1, double precision,1CPU. PyFluent0.43.0; Gmsh4.15.2; MATLAB26.1.0.3346908 (R2026a) Update 5. Inputs: per-case geometry/setup/solution JSON and loaded source snapshots.

**Actual solver fields and video traceability VERIFIED. Original release-resolution gate FAILED. Quantitative prediction and experimental validation NOT ESTABLISHED.** This is a diagnostic prescribed-opening flow result, not a simulated shell fracture or completed healing process.

## Actual outputs

* `12_animation_videos/CFD01_L0_A07/fluent_capsule_release_straight_NATIVE_DIAGNOSTIC.mp4`: native Fluent PNGs with factual time/status text in blank margins; no Matplotlib/PyVista fluid rendering.
* `12_animation_videos/CFD01_L0_A07/fluent_capsule_release_straight_DIAGNOSTIC.mp4`: the same native cell fields with actual CAD matrix/shell context, opening zoom and inventory curves.
* `12_animation_videos/CFD01_L0_A07/native_preview.gif`, `preview.gif`: actual-state previews.
* `11_animation_frames/CFD01_L0_A07/native/`: original unmodified Fluent PNGs and native solution animation files.
* `09_fluent_transient_data/CFD01_L0_A07/`: automatic and explicit native DAT states at multiple physical times.
* `08_fluent_cases/CFD01_L0_A07/initialized.cas.h5`, `final.cas.h5`, matching DAT files, `native.trn`, `liquid_flux.out`, `residuals.out`, complete configuration and source snapshot.
* `06_fluent_geometry/CFD01/CFD01_assembly_L0.step` and BREP/XAO: separate matrix/shell/fluid2D sections; `07_fluent_meshes/CFD01_L0/CFD01_fluent.msh` and topology.npz.

## Measured numerical outcomes

| Quantity | Actual value |
|---|---:|
| Completed physical steps |1200|
| Physical end time |30.000000 microseconds|
| Distinct saved states / nonzero states |31 / 30|
| Native convergence announcements |1201 (includes initialization)|
| Initial finite liquid inventory |2.874008575 nL|
| Final liquid inside capsule ROI |2.869692809 nL|
| Final liquid in crack ROI |0.002064382 nL|
| Final liquid in other openings/vent ROI |0.002251384 nL|
| Capsule depletion |0.150165% of initial inventory|
| Crack void volume filled |0.877248%|
| Max saved-cell alpha>=0.5 x advance beyond outer shell |3.061635 micrometres|
| Volume-equivalent occupied crack length |1.755427 micrometres|
| Max relative global liquid mass residual |1.23290741e-12 (tolerance0.001)|
| Net liquid supplied through boundaries |0 m3|
| Initial sphere/discrete inventory difference |-0.00145179084%|
| Native runtime |38.355 minutes|
| MP4 decoded frames / size / playback |31 /1920x1080 /7.750s|

The two penetration measures differ because the meniscus is curved and partially fills cells/cross-sections. They are not interchangeable with filled area or healing efficiency. All3D-equivalent volumes use a fixed117.6micrometre reporting depth; the actual solve is2D. Core inventory remains about99.85%: the limited filling is **not caused by exhausting the liquid supply**. The front slows/stalls during the30microsecond observation. Do not extrapolate full crack filling or mechanical healing from this result.

Saved peak-speed dimensionless screens: Re=2.1123, Ca=0.108881, We=0.22999, Bo=2.97366e-05. Laminar flow is appropriate for this low-Re demonstration; early inertia and interface effects prevent assuming exact Lucas–Washburn behaviour. Saved-speed/min-edge Courant screen=0.0156773; low Courant does not prove spatial accuracy.

## Independent proof and failed gates

A fresh Fluent session reopened the1microsecond and30microsecond DAT files with zero iterations. Their saved physical times matched, and maximum absolute alpha difference was0 for each. The source case/data checksums were unchanged. See `14_numerical_verification/CFD01_L0_A07_native_readback/RESULT.json`.

MATLAB independently integrated cell areas and initial/final phase fields, reproduced core/crack/total inventories, checked native boundary-flux balance, encoded the videos and decoded all31frames. Transport was compared only with a separately labelled ideal reservoir-slit reference; it is not an exact analytical solution of this finite capsule/neck/vent geometry. **Transport analytical cross-verification remains NOT ESTABLISHED.**

The original resolution screen requires volume-equivalent occupied length >=4micrometres (two nominal wall cells). Actual length is1.755micrometres, so that screen remains FAILED in the original acceptance JSON. It was not relaxed. A separate evidence-only decision permits diagnostic visualization because the requested native transient, distinct fields/DAT/images, capsule depletion, crack gain and conservation checks pass. This does not promote the scientific admission alias or authorize CFD02–CFD10.

Possible causes of limited release include contact-line behaviour at the abrupt opening, gas replacement/wetting and numerical pinning. The1.8micrometre opening length is inadequately qualified by the original approximately2micrometre wall sizing. These are hypotheses, not established diagnoses. A focused refinement diagnostic now resolves the opening with nominal0.5micrometre cells and uses a smaller time step. Grid, timestep and partition all change in that diagnostic, so it cannot independently certify mesh convergence. Its actual status/results are recorded separately under CFD01_L1_A01 and refinement_diagnostic_01.

## Structural and healing status

Matrix/shell walls are fixed. Right rupture opening and left gas access are prescribed at CFD initialization. **No mechanical load caused the opening in this model. No shell rupture, crack propagation, curing or mechanical recovery was computed.** Compatible target shell/interface/matrix fracture and chemistry calibration are missing. See03_mechanical_geometry/MECHANICAL_READINESS.md and02_research_materials/MATERIAL_AND_GEOMETRY_BASIS.md.

Other crack cases remain gated, rather than renaming this straight case. The automatic CFD02–05 campaign correctly stopped after the original acceptance failed. All earlier failed attempts and the rejected slit result remain preserved; source audits document their actual outcomes.

## Reproduction and continuation

Use the existing research root/environment; no reinstall is needed. Preserve the original mesh at07_fluent_meshes/CFD01_L0. Once the current solver has stopped, a new unused attempt can repeat the numerical protocol:

```powershell
.venv\Scripts\python.exe MICROCAPSULE_REAL_ANSYS_SIMULATION\scripts\dispatch.py CFD01 --attempt A20 --level 0 --steps 1200 --dt 2.5e-8 --cadence 40 --processors 1
```

This submits a new Prefect flow with source snapshot and strict solver/resource locking; an active engineering application causes refusal. Existing IDs refuse overwrite. Exact loaded sources are preserved per attempt. Do not regenerate the original L0 using a later geometry policy and describe it as the same mesh. Native source, mesh topology, source SHA256 and input JSON are the references.

The normal finalizer enforces the original numerical screen and produces no admitted video when it fails. Evidence-only visualization requires a separate verified decision and labels. `scripts/evidence_postprocess.py` and `scripts/native_movie.py` document the executed export path. Do not rerun their completed output IDs; they refuse overwrite. Windows reboot recovery is not tested by this run. Prefect/native processes and the bounded refinement analyzer execute independently of Codex availability; no LLM decides numerical pass/fail.
