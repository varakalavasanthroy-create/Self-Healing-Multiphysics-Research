# Native Fluent replay: four minimum pieces of proof

Execution date UTC: 2026-11-10T08:14:07.777511+00:00. Dataset: **CFD01_L0_A07**. Original solver: **ANSYS Fluent 2026 R1**, 2D, double precision, CPU. Original numerical Prefect run: `88d4814b-1634-44fb-8b3c-895006546dc5`. Native GUI replay run: `83c888db-9cde-4ffa-8735-06ec9795212c`. Independent proof run: `54a95902-0c68-410b-b02b-ea9f817c4ebb`. Exact software and case configuration are retained with the original dataset; MATLAB decoder version: 26.1.0.3346908 (R2026a) Update 5.

**The saved transient dataset and its video traceability are verified. Numerical mesh/time-step accuracy and physical validation are NOT ESTABLISHED.** No new solution iterations were requested during replay.

## The four artifacts

1. **Native Fluent case:** [final.cas.h5](<C:/Users/Admin/Desktop/vasanth_25mem4r27/SHC-Research/MICROCAPSULE_REAL_ANSYS_SIMULATION/08_fluent_cases/CFD01_L0_A07/final.cas.h5>). Reopened in the actual Fluent desktop GUI. It contains the circular capsule-core cavity, prescribed finite rupture passage, connected right crack, and left gas access. This is the fluid void only; epoxy and shell are fixed walls, not a matrix volume filled with liquid. The outer shell/matrix CAD context is retained separately in `06_fluent_geometry/CFD01/CFD01_assembly_L0.step`.
2. **Multiple native transient data files:** [DAT directory](<C:/Users/Admin/Desktop/vasanth_25mem4r27/SHC-Research/MICROCAPSULE_REAL_ANSYS_SIMULATION/09_fluent_transient_data/CFD01_L0_A07>). There are **31 explicit saved states**, 0 through 30 microseconds, including **30 distinct nonzero physical times**. Examples: [1 microsecond](<C:/Users/Admin/Desktop/vasanth_25mem4r27/SHC-Research/MICROCAPSULE_REAL_ANSYS_SIMULATION/09_fluent_transient_data/CFD01_L0_A07/state_000040.dat.h5>), [15 microseconds](<C:/Users/Admin/Desktop/vasanth_25mem4r27/SHC-Research/MICROCAPSULE_REAL_ANSYS_SIMULATION/09_fluent_transient_data/CFD01_L0_A07/state_000600.dat.h5>), [30 microseconds](<C:/Users/Admin/Desktop/vasanth_25mem4r27/SHC-Research/MICROCAPSULE_REAL_ANSYS_SIMULATION/09_fluent_transient_data/CFD01_L0_A07/state_001200.dat.h5>).
3. **Actual solving transcript:** [native.trn](<C:/Users/Admin/Desktop/vasanth_25mem4r27/SHC-Research/MICROCAPSULE_REAL_ANSYS_SIMULATION/08_fluent_cases/CFD01_L0_A07/native.trn>). It records **1,200** physical time-step advances, ending `Flow time = 3.000000000000052e-05s, time step = 1200`. This is the original solving transcript. The separate `18_fluent_gui_replay/v20261110_02/GUI_REPLAY.trn` records read-only replay, not a second solve.
4. **Native-field MP4:** [fluent_capsule_release_straight_NATIVE_DIAGNOSTIC.mp4](<C:/Users/Admin/Desktop/vasanth_25mem4r27/SHC-Research/MICROCAPSULE_REAL_ANSYS_SIMULATION/12_animation_videos/CFD01_L0_A07/fluent_capsule_release_straight_NATIVE_DIAGNOSTIC.mp4>). Its **31 encoded frames** map in order to those 31 DAT states. Source native Fluent PNGs were retained; the video adds factual text only in blank margins. No generated liquid states or temporal interpolation were used. [Frame-to-DAT/PNG/time/checksum mapping](<C:/Users/Admin/Desktop/vasanth_25mem4r27/SHC-Research/MICROCAPSULE_REAL_ANSYS_SIMULATION/18_fluent_gui_replay/proof_20261110_01/FRAME_TO_SOLUTION_PROOF.csv>); [Decoded MP4 frame comparisons](<C:/Users/Admin/Desktop/vasanth_25mem4r27/SHC-Research/MICROCAPSULE_REAL_ANSYS_SIMULATION/18_fluent_gui_replay/proof_20261110_01/VIDEO_FRAME_PIXEL_COMPARISON.csv>).

## Native replay and video tests

- The actual Fluent GUI loaded all **31** saved states. The saved flow-time getter matched the requested DAT time, and the loaded VOF field was spatially matched by cell centroid against the corresponding immutable export. Maximum absolute VOF difference: **0**.
- All **31** VOF arrays are distinct. Maximum per-cell alpha change between 1 and 30 microseconds: **1**. This confirms actual changes in stored liquid distribution; it does not establish prediction accuracy.
- Source case/DAT SHA-256 hashes remained unchanged. Historical baseline files checked unchanged: **355**. Checksums: [ARTIFACT_CHECKSUMS.csv](<C:/Users/Admin/Desktop/vasanth_25mem4r27/SHC-Research/MICROCAPSULE_REAL_ANSYS_SIMULATION/18_fluent_gui_replay/proof_20261110_01/ARTIFACT_CHECKSUMS.csv>).
- Native field image pixels outside annotation margins remained identical to the native Fluent PNGs in every labelled source frame.
- The preserved executed `08_fluent_cases/CFD01_L0_A07/native_source_snapshot.py` records each snapshot by reading actual flow time/VOF, writing its DAT and NPZ, and calling the native Fluent contour export before another solver step. Its `snapshot()` implementation is the direct source-code link between each DAT and native PNG. The native `capsule_release_native.cxa` independently records 30 automatic nonzero-time animation frames.
- MATLAB sequentially decoded every MP4 frame and compared it with its declared source PNG. Maximum frame mean absolute RGB error: **2.00049/255**; minimum PSNR **34.655 dB**. The prespecified image-compression QA limit was mean RGB error <=3/255, passed for every frame. This tolerance concerns encoding only.
- Native GUI readback receipts and captures: [NATIVE_GUI_REPLAY_PROOF.json](<C:/Users/Admin/Desktop/vasanth_25mem4r27/SHC-Research/MICROCAPSULE_REAL_ANSYS_SIMULATION/18_fluent_gui_replay/proof_20261110_01/NATIVE_GUI_REPLAY_PROOF.json>) and [native GUI contour captures](<C:/Users/Admin/Desktop/vasanth_25mem4r27/SHC-Research/MICROCAPSULE_REAL_ANSYS_SIMULATION/18_fluent_gui_replay/v20261110_02/captures>).
- On case load, Fluent warned that Geo-Reconstruct in 2D is incompatible with PUMA adaptation and changed the in-memory adaptation method to hanging-node. No mesh adaptation or solution iteration was performed, and no source case was overwritten.
- Optional native dynamic annotation was inactive in this GUI setup. Actual time was instead read from Fluent's solver property and printed in its console and recorded with each capture; no fabricated time was substituted.

## What the fields actually show

|Physical time (microseconds)|Step|Liquid in core (nL)|Liquid in crack (nL)|Crack void filled (%)|
|---:|---:|---:|---:|---:|
|0.000|0|2.874008575|0.000000000|0.000000|
|1.000|40|2.873752492|0.000000000|0.000000|
|5.000|200|2.872557710|0.000034253|0.014556|
|10.000|400|2.871118411|0.000613659|0.260771|
|15.000|600|2.870118273|0.001516334|0.644358|
|20.000|800|2.869681839|0.001988833|0.845144|
|25.000|1000|2.869619941|0.002112530|0.897709|
|30.000|1200|2.869692809|0.002064382|0.877248|

All reported volumes use the declared fixed out-of-plane reporting depth of 117.6 micrometres; the solver is a 2D cross-section, not a spherical 3D flow solve. At 30 microseconds, alpha>=0.5 reaches about 3.062 micrometres beyond the outer shell; the liquid-volume-equivalent occupied crack length is 1.755 micrometres. These are different metrics. Global relative liquid mass residual is at most 1.233e-12 with zero net liquid boundary supply. Crack filling is only 0.87725%, not complete healing.

## Scientific limitations and preserved failures

The shell openings were **prescribed**, not generated by a Mechanical fracture calculation. No crack propagation, shell-failure law, curing, strength recovery or experimental validation was computed by this CFD case. The original two-cell volume-equivalent advance screen **FAILED** and remains failed. No claim of converged transport accuracy follows from successful native replay or video tests.

The separate combined refinement diagnostic changes grid, time step and partition simultaneously; it is not isolated mesh or time convergence. At 10 microseconds the original crack-liquid volume was 6.13659e-16 m3 versus 2.67385e-17 m3 in that diagnostic. This substantial difference reinforces the open numerical-accuracy gate. See `14_numerical_verification/refinement_diagnostic_01/execution.json`. Other crack cases remain gated.

## Reopen and replay locally

In Fluent 2026 R1, select a **2D double-precision** session. Read the case above, then use File > Read > Data for the saved DAT states. Display **Volume fraction, phase-2**, range **0 to 1**, with cell values (node averaging off). Reading DAT changes the saved physical time and VOF distribution; do not click Calculate or initialize the case for a replay.

The audited Prefect-owned helper `scripts/fluent_gui_replay_v2.py` opens a working copy, refuses an existing engineering process, holds the existing solver-resource slot, and allows only saved-data display/replay. It can be launched from the SHC-Research directory with an unused session ID:

```powershell
.venv\Scripts\python.exe MICROCAPSULE_REAL_ANSYS_SIMULATION\scripts\fluent_gui_replay_v2.py v20261110_04
```

Close the currently owned inspection before starting another. Creating `CLOSE.json` in that inspection directory requests orderly closure; the helper releases its solver slot. Original case/data files remain unchanged. The standalone video and checksum receipts can be inspected without a solver license.
