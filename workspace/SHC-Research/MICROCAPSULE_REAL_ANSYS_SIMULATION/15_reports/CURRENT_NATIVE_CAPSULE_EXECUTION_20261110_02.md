# Current real capsule execution and native-image proof

Report UTC 2026-11-10T12:02:28.300045+00:00. Source dataset CFD01_L0_A07: ANSYS Fluent2026R1, PyFluent0.43.0,2D double precision,1CPU. Original Prefect88d4814b-1634-44fb-8b3c-895006546dc5. Source configuration and native-source snapshot are retained in08_fluent_cases/CFD01_L0_A07.

## Actual completed finite-capsule result

The circular cavity contains finite initial liquid; connected crack and gas access initially contain gas. There is no liquid inlet. Matrix and shell are fixed boundaries/CAD context. Both shell openings are prescribed; no Mechanical load computed them. Geometry defaults are180um outer diameter,1.8um shell and10um crack aperture. The reporting depth is117.6um for this2D solve, not a resolved sphere in3D.

- Successful physical steps:1200; physical end time30us; saved DAT/VOF states31, including30 distinct nonzero times.
- Initial liquid: 2.87400857518e-12m3.
- Final core liquid: 2.86969280866e-12m3.
- Final crack liquid: 2.06438220628e-15m3; crack void filled 0.877248%.
- Maximum-cell alpha>=0.5 advance 3.061635um; volume-equivalent length 1.755427um. The metrics are different.
- Maximum relative liquid mass residual 1.23291e-12; recorded net liquid boundary supply0m3.
- Original4um advance screen FAILED and remains unchanged. Mesh/time accuracy and experimental validation NOT ESTABLISHED.

## Inspect the real fields and animation

Existing ready MP4:12_animation_videos/CFD01_L0_A07/fluent_capsule_release_straight_NATIVE_DIAGNOSTIC.mp4.
Native case:08_fluent_cases/CFD01_L0_A07/final.cas.h5.
Saved data:09_fluent_transient_data/CFD01_L0_A07/state_000000.dat.h5 through state_001200.dat.h5, every40steps.
Original solving transcript:08_fluent_cases/CFD01_L0_A07/native.trn.
Native animation:11_animation_frames/CFD01_L0_A07/native/capsule_release_native.cxa.
Four-artifact, native GUI readback and decoded-MP4 proof:18_fluent_gui_replay/proof_20261110_01/FOUR_MINIMUM_PROOFS.md.

NEW overview/opening GIF:12_animation_videos/native_pixel_diagnostic_v1/native_capsule_opening_preview.gif.
NEW1920x1080 keyframe:12_animation_videos/native_pixel_diagnostic_v1/frames/frame_0030.png.
Frame-to-DAT/time/native-image hashes:12_animation_videos/native_pixel_diagnostic_v1/FRAME_TO_DAT.json.
All31 opening/overview image panels were tested as pixel-exact nearest-neighbor crops/resizes of their source Fluent PNGs. No new field or interpolated time was generated. NATIVE_PIXEL_TEST.json records these tests. The8x pixel enlargement exposes limited release; it is not additional spatial resolution.

The enlarged-view MP4 is QUEUED, not yet created. Prefect4e4d8639-dfa8-4135-a62a-455506a6edbd waits for the owned numerical job, then uses the existing MATLAB encoder slot. Its encoding receipt is12_animation_videos/native_pixel_diagnostic_v1/ENCODING_STATUS.json. No empty or placeholder movie was created.

## Active independent numerical work

Same-mesh time diagnostic: Prefectd474552b-fb2e-44c7-8c3a-2a255185bc13; native child159a777b-9275-417e-ac4d-ec1968ec2237. Actual current sourceCFD01_L1_A02: last saved step400, time2.999999999999982e-06s, statusRUNNING. This is a dated snapshot; read its execution.json/native.trn for current values.

The deterministic dispatcher invoked run('CFD01','A02',1,1200,7.5e-9,40,2). It uses the same14981-cell mesh/source/materials asCFD01_L1_A01(dt5ns,2CPU), with dt7.5ns to9us. No material or wetting parameter was tuned to obtain a pass. Two time levels can reveal sensitivity but do not establish convergence or permit GCI. The original failed record is not overwritten and no new downstream-admission alias is written by this test. No second heavy solver was launched.

## Mechanical, chemistry and other crack cases

Mechanical rupture, crack growth, curing and mechanical recovery were NOT COMPUTED. There is no genuine mechanical_capsule_fracture.mp4 or coupled fracture-release movie. A fake rupture or cure animation was not substituted. See03_mechanical_geometry/MECHANICAL_READINESS.md and20_evidence_audit/v20261110_01/EVIDENCE_GAP_REPORT.md. A compatible calibrated model must be proposed for owner approval before those predictions.

CFD02zigzag andCFD04seeded-random CAD/meshes exist. Curved CFD03_BEZIER_V5 is a corrected connected geometry with minimumSICN0.7727 and minimumedge0.805um; it is not silently substituted into the dispatcher. Other cases are not marked solved. Numerical prerequisites of the straight benchmark, rather than unavailable cure/rupture calibration, control downstream flow demonstrations.

MATLAB's existing inventory/flux/video checks are in13_matlab_validation/CFD01_L0_A07. An ideal slit-flow comparison exists only as a separately labelled benchmark. It is not an exact analytical solution of this finite-capsule/neck/vent problem. Transport analytical cross-verification remains NOT ESTABLISHED.

## Dashboard and reproduction

The existing private Streamlit dashboard now has a saved-native-state slider, actual physical time, DAT checksum and pixel-enlarged opening. Component tests at1us/30us and the full existing dashboard test passed with zero exceptions. The actual phone connection was not retested. No service was exposed publicly.

Pixel preview reproduction from SHC-Research:
`.venv\Scripts\python.exe MICROCAPSULE_REAL_ANSYS_SIMULATION\scripts\render_native_pixel_sequence.py --output native_pixel_diagnostic_v2`

Use an unused output version. Replay existing case/DAT files inFluent without initialization or Calculate. Close only the owned inspection before launching another licensed run. Solver jobs and queued encoding execute under Prefect independently of the Codex interface; no local LLM can approve numerical success or invent the next material law.

The previous rejected rectangular reservoir/slit output is preserved separately, with the12 requested audit answers in01_previous_output_audit/PREVIOUS_ANIMATION_FAILURE_AUDIT.md. Its nonzero transient states did exist; it lacked a capsule and mechanical rupture. That distinction is retained rather than relabelling it as a capsule simulation.
