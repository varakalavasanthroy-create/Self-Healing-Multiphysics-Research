# Actual capsule-release execution report

Observed UTC: 20261110T071622Z. Software: ANSYS2026R1 / PyFluent0.43.0; Gmsh4.15.2. See source configuration and exact commands in17_execution_logs/*_prelaunch.json.

**This is a prescribed-opening finite-capsule flow demonstration. Mechanical rupture, curing, recovery and target experimental validation are not established.** No old reservoir-fed animation is presented as capsule release.

## Native attempts

| Case | Prefect | Native status | Last saved step / physical time | Original resolution gate | Diagnostic traceability / videos |
|---|---|---|---|---|---|
| CFD01_L0_A01 | FAILED | FAILED | None / None s | NOT YET CHECKED | NOT CHECKED / 0 |
| CFD01_L0_A02 | FAILED | FAILED | None / None s | NOT YET CHECKED | NOT CHECKED / 0 |
| CFD01_L0_A03 | FAILED | FAILED | None / None s | NOT YET CHECKED | NOT CHECKED / 0 |
| CFD01_L0_A04 | FAILED | FAILED_UNCONVERGED_TIME_STEPS_CONTROLLED_STOP | 220 / 1.1e-05 s | NOT YET CHECKED | NOT CHECKED / 0 |
| CFD01_L0_A05 | FAILED | FAILED | 40 / 1.999999999999999e-06 s | NOT YET CHECKED | NOT CHECKED / 0 |
| CFD01_L0_A06 | FAILED | FAILED | 40 / 1.999999999999999e-06 s | NOT YET CHECKED | NOT CHECKED / 0 |
| CFD01_L0_A07 | COMPLETED | EXECUTED_REQUIRES_INDEPENDENT_RELEASE_AND_CONSERVATION_CHECKS | 1200 / 3.000000000000052e-05 s | FAILED | TRACEABILITY_PASSED / 2 |
| CFD01_L1_A01 | RUNNING | RUNNING | 900 / 4.499999999999962e-06 s | NOT YET CHECKED | NOT CHECKED / 0 |

### CFD01_L0_A01
Prefect: `9f7d7819-89de-4a76-93aa-b53e767c95d8`. Source/results: `08_fluent_cases/CFD01_L0_A01`; data: `09_fluent_transient_data/CFD01_L0_A01`; fields: `10_raw_field_exports/CFD01_L0_A01`.
Recorded failure: api-get-var: the object is not active
Error Object: setup/boundary-conditions/pressure-inlet

### CFD01_L0_A02
Prefect: `30697555-493b-4c8b-8509-1d16ad2f8171`. Source/results: `08_fluent_cases/CFD01_L0_A02`; data: `09_fluent_transient_data/CFD01_L0_A02`; fields: `10_raw_field_exports/CFD01_L0_A02`.
Recorded failure: ASSQ: invalid argument [2]: improper list
Error Object: time-step

### CFD01_L0_A03
Prefect: `4785633b-d528-493f-9436-0d3cc75d0b3c`. Source/results: `08_fluent_cases/CFD01_L0_A03`; data: `09_fluent_transient_data/CFD01_L0_A03`; fields: `10_raw_field_exports/CFD01_L0_A03`.
Recorded failure: Initial liquid must be confined to actual circular core

### CFD01_L0_A04
Prefect: `e4bf5964-8ac1-4fb7-9c18-a8e538095136`. Source/results: `08_fluent_cases/CFD01_L0_A04`; data: `09_fluent_transient_data/CFD01_L0_A04`; fields: `10_raw_field_exports/CFD01_L0_A04`.
Recorded failure: Native physical steps reached80 inner iterations without meeting1e-5; owned attempt stopped, saved data retained. No release video accepted.
Actual saved record: core liquid2.87088634772e-12m3; crack liquid7.84853406343e-16m3; filled crack fraction0.00333519378; equivalent occupied crack length6.67392352e-07m; max saved speed0.780506961m/s. These are partial or failed-run diagnostics, not accepted predictive results.
Saved states: 12; distinct nonzero times: 11; diagnostic mass residual at last saved time: 1.5111653285221876e-12. A small residual alone does not pass the solve or animation gates.

### CFD01_L0_A05
Prefect: `83d47d58-2e1b-48c4-a5c9-a31d686412c7`. Source/results: `08_fluent_cases/CFD01_L0_A05`; data: `09_fluent_transient_data/CFD01_L0_A05`; fields: `10_raw_field_exports/CFD01_L0_A05`.
Recorded failure: Physical step 41 did not meet residual criteria within 200 iterations; no continuation or video
Actual saved record: core liquid2.87340188067e-12m3; crack liquid0m3; filled crack fraction0; equivalent occupied crack length0m; max saved speed0.838023508m/s. These are partial or failed-run diagnostics, not accepted predictive results.
Saved states: 3; distinct nonzero times: 2; diagnostic mass residual at last saved time: 2.4088984372918084e-12. A small residual alone does not pass the solve or animation gates.

### CFD01_L0_A06
Prefect: `f115f57c-5095-403d-bbdf-3725feb1b5fd`. Source/results: `08_fluent_cases/CFD01_L0_A06`; data: `09_fluent_transient_data/CFD01_L0_A06`; fields: `10_raw_field_exports/CFD01_L0_A06`.
Recorded failure: Physical step 41 did not meet residual criteria within 400 iterations; no continuation or video
Actual saved record: core liquid2.87340188071e-12m3; crack liquid0m3; filled crack fraction0; equivalent occupied crack length0m; max saved speed0.838023406m/s. These are partial or failed-run diagnostics, not accepted predictive results.
Saved states: 3; distinct nonzero times: 2; diagnostic mass residual at last saved time: 3.8506398215854126e-14. A small residual alone does not pass the solve or animation gates.

### CFD01_L0_A07
Prefect: `88d4814b-1634-44fb-8b3c-895006546dc5`. Source/results: `08_fluent_cases/CFD01_L0_A07`; data: `09_fluent_transient_data/CFD01_L0_A07`; fields: `10_raw_field_exports/CFD01_L0_A07`.
Actual diagnostic video: `12_animation_videos/CFD01_L0_A07/fluent_capsule_release_straight_DIAGNOSTIC.mp4`. Original numerical gate remains unchanged; this is evidence visualization only.
Actual diagnostic video: `12_animation_videos/CFD01_L0_A07/fluent_capsule_release_straight_NATIVE_DIAGNOSTIC.mp4`. Original numerical gate remains unchanged; this is evidence visualization only.
Actual saved record: core liquid2.86969280866e-12m3; crack liquid2.06438220628e-15m3; filled crack fraction0.00877248495; equivalent occupied crack length1.75542705e-06m; max saved speed0.841824287m/s. These are partial or failed-run diagnostics, not accepted predictive results.
Saved states: 31; distinct nonzero times: 30; diagnostic mass residual at last saved time: 1.2329074144076212e-12. A small residual alone does not pass the solve or animation gates.

### CFD01_L1_A01
Prefect: `00051c2c-6ac2-44f4-9aa6-3fd18264514f`. Source/results: `08_fluent_cases/CFD01_L1_A01`; data: `09_fluent_transient_data/CFD01_L1_A01`; fields: `10_raw_field_exports/CFD01_L1_A01`.
Actual saved record: core liquid2.87326630518e-12m3; crack liquid0m3; filled crack fraction0; equivalent occupied crack length0m; max saved speed0.324059817m/s. These are partial or failed-run diagnostics, not accepted predictive results.
Saved states: 10; distinct nonzero times: 9; diagnostic mass residual at last saved time: 2.283838590762422e-11. A small residual alone does not pass the solve or animation gates.

## Geometry and inventory

CFD01 contains a conformal circular core cavity (radius88.2um), prescribed right shell opening,10um-aperture crack and a separate20um-wide left gas-access passage. The outer shell radius is90um. CAD shows the rectangular epoxy section and shell separately; only the connected void is the Fluent fluid region. No liquid inlet exists. Both pressure outlets impose gas-only backflow.

Initial liquid is confined to the core at t=0 and is read back from native solver memory. The fixed2D reporting depth is117.6um. It equates ideal disk inventory with the sphere core volume but does not make the2D flow a3D spherical solution. All evolved VOF, velocity and pressure values come from Fluent. Geometry defaults and fluid inputs are parameterized assumptions, not measured target formulation data.

The native solution-animation definition and automatic transient data-save definition were configured before stepping; see each attempt/animation_definition.json and autosave_definition.json. Native PNG frames and explicit DAT states have independent hashes and time mappings. Video export is conditional on10 nonidentical nonzero states, actual capsule depletion/crack gain, meaningful penetration, global liquid balance and every physical step meeting residual criteria.

## Progression and open stages

* CFD01: RUNNING.
* CFD02: NOT STARTED.
* CFD03: NOT STARTED.
* CFD04: NOT STARTED.
* CFD05: NOT STARTED.
* CFD06: NOT STARTED.
* CFD07: NOT STARTED.
* CFD08: NOT STARTED.
* CFD09: NOT STARTED.
* CFD10: NOT STARTED.

CFD02–05 are an explicitly bounded sequential follow-on. They cannot launch unless the actual CFD01 solve, release checks, video readback and native saved-data readback succeed. They have different saved paths/geometry. Any failure stops dependent cases; no automatic numerical retries occur. CFD06–10 remain separate future models and are not represented by renamed copies.

Mechanical S0–S5 status is in03_mechanical_geometry/MECHANICAL_READINESS.md. Compatible PMMA/DCPD shell fracture and interface calibration is missing. No predefined opening is called a computed rupture. There is no fabricated mechanical or combined fracture/healing movie.

MATLAB comparison/encoding source is13_matlab_validation/validateAndEncode.m. Its actual run record appears only after successful execution. The ideal straight reservoir-slit equation is a separate limiting reference; exact agreement with a finite capsule/entrance/gas-replacement geometry is not claimed. Numerical mesh/time independence remains open even if release-animation checks pass.

Existing G01–G12 and literature files remain preserved. New material evidence basis:02_research_materials/MATERIAL_AND_GEOMETRY_BASIS.md. Previous-output audit:01_previous_output_audit/PREVIOUS_ANIMATION_FAILURE_AUDIT.md.

The existing private dashboard was extended with actual Prefect states and saved native data. Its component test is16_dashboard/COMPONENT_TEST.json. Phone connection/rendering was not tested here. Existing slit output is collapsed and labelled as a historical benchmark. No public endpoint or new Windows startup service was created.

Reproduction: use the reviewed scripts/capsule_geometry.py for a fresh geometry/mesh folder; scripts/dispatch.py for a new attempt ID under Prefect; scripts/finalize_after.py for acceptance/rendering; scripts/continue_campaign.py is a single reserved bounded campaign. Existing attempt IDs refuse overwrite. Do not rerun a running case or clear its reservation. All solver execution and dependent checks run as local Python/Prefect processes independently of Codex availability. A stopped solver is never automatically replayed.
