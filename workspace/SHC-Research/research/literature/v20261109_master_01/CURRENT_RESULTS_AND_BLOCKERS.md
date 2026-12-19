# Current execution results and remaining gates

Execution ID: master14_20261109. Observed UTC: 2026-11-09T02:56:04.934728+00:00. Software/input configuration: FINAL_EXECUTION_RECONCILIATION.json. Status: EXECUTED bounded tasks; full scientific acceptance NEEDS_REVIEW.

## What actually finished

39/39 local text-draft records completed, covering 345 consecutive source regions with source-hash and coverage checks. This is not 39 verified original-PDF scientific reviews. The candidate database contains 236 exact excerpts and 20 manually extracted property candidates; none were automatically approved as target PMMA/DCPD/epoxy values. Inexact excerpts (109) were rejected. D37-D39 had no accepted exact excerpt. Seven indexed publications have recovered publisher PDF bytes; five match historical originals exactly. Version differences and active-content refusal remain explicit.

Fresh MATLAB geometry/supply/slit tests: 10/10; independent numerical checks: 17/17. The final appropriate Python science suite passed 113/113 in 4.48 seconds. All 355 frozen baseline sources remain unchanged. Current legacy framework regression is 51/53 because two optimizer tests lack installed Optimization Toolbox functions; historical 53/53 is preserved but cannot be reported as the current result.

Native Fluent 2026 R1 transient VOF smoke actually executed 10 steps at dt=1e-8 s to flow time 1e-7 s, on 960 cells with a synthetic liquid, surface tension0.032N/m and static angle pi/3rad. Initial native liquid volume 9.999999999999996e-10 m3 per metre of depth matched the independent rectangular inventory 1e-9. Final native liquid volume 1.000001236636489e-9. This change alone is not a conservation residual: liquid boundary fluxes have not been integrated. Initial and final case/data files and raw solver transcript exist. The transcript reports convergence at step10 under native residual settings; that is not a mesh/time-step accuracy study. The flat initial front and very short startup time do not justify a Lucas-Washburn accuracy claim.

Native saved-result mesh and secondary-phase volume-fraction PNGs were exported in a separate zero-iteration job. Case/data hashes remained unchanged. Both images were visually inspected. The actual100:1 slit aspect ratio makes the native full-domain mesh thin; mesh_connectivity.png provides a labelled enlarged view drawn from the actual1089nodes/2048faces, not a fabricated ANSYS screenshot.

The native Telegram channel recovered after an isolated OpenClaw gateway restart. Database inspection reported integrity ok; no database deletion or schema surgery was performed. Real owner message83 submitted one health job, which completed with run_count1. Queued, started, stage and terminal notifications were all SENT_VERIFIED in NATIVE_RECOVERY_FINAL.json. The independent outbound test succeeded as message94. This verifies the recovered health-command path; arbitrary simulation and attachment paths are not thereby validated. Prefect/MATLAB/ANSYS services were not restarted for this repair.

## Actual Prefect states

| Work | Run ID | Observed state |
|---|---|---|
| corpus_drafts | eba162cc-f6dd-4c63-a8af-8d573b19cf08 | COMPLETED |
| matlab | ee1bda53-51cd-43b1-a650-c6191041dbf3 | COMPLETED |
| telegram_health | 42bf86c8-b34c-4be8-a092-5ef78b905951 | COMPLETED |
| fluent_vof_smoke | c489935a-50d6-49e1-96a0-b11ef3ad4d2c | COMPLETED |
| fluent_saved_result_images | 27a8653e-d027-4f31-aafd-22626a516dc1 | COMPLETED |

## Why all 14 parts are not scientifically complete

All 14 areas have a requirement/evidence/gate record in PART_REQUIREMENTS_MATRIX.csv and the detailed MASTER14_ACCEPTANCE_REPORT.md. Outstanding gates are substantive:

- Full original-page/figure/equation review is incomplete; 34 exact historical PDFs remain missing. Source-text drafts, bibliographic matches and quote matches are separate checks. Mixed-article scan F20 and secondary F25 need special review.
- Target PMMA shell rupture statistics, interfaces, actual propagating-crack activation, DCPD wetting/retention, approved ROMP catalyst formulation and mode-specific fracture recovery data are not established. Different-shell/core/catalyst measurements are not target calibration.
- Structural evidence includes intact-cell and homogeneous-limit elastic benchmarks. It does not establish heterogeneous target fracture, debonding or capsule rupture.
- The new Fluent VOF smoke is a startup/execution check. A meaningful moving-front comparison, integrated liquid mass balance, spatial/time refinement and a finite-supply structural handoff are unfinished. The separate steady pressure-driven slit benchmark is preserved.
- Target predictive optimization and independent experimental validation cannot be accepted on synthetic or incompatible data. No manufacturing recommendation was generated.
- Zotero32-record metadata import is prepared but the native app/API was unavailable. Unattended Gmail OAuth is not established. Laptop private connectivity and external heartbeat await college IT approval. Unattended reboot recovery remains UNVERIFIED.
- Local Qwen executed bounded source-draft jobs; general tool use/vision is not qualified. Running deterministic Prefect jobs can continue independently of Codex. No seamless standalone Codex quota transfer or verified primary-provider failback is claimed.

## Files and continuation

- paper_manifest_v3.csv: immutable identities, hashes, source and parsing status.
- reviews/D01.md through D39.md: source-region drafts and exact/rejected excerpt status.
- D13_MECHANICAL_DATA.csv and D07_KINETIC_REPRODUCTION.json: original source data and detected time-unit inconsistency, with material applicability restrictions.
- CAPILLARY_SMOKE_RESULT.json: actual native execution and explicit non-validation status.
- capillary/smoke_02/ten-step.cas.h5 and ten-step.dat.h5: native result pair.
- capillary/smoke_02/visuals_v2/native_liquid_volume_fraction.png and native_mesh.png: native images, not invented simulation results.
- capillary/smoke_02/mesh_connectivity.png: actual face-connectivity rendering with documented display scaling.
- capillary/BENCHMARK_ACCEPTANCE_PLAN.md: prospective front, phase-volume, mesh/time criteria. The initial prose screening velocity was corrected by independent exact-angle tests before any solution was compared; the governing equation was unchanged.
- RECOVERY_AND_ROLLBACK.md: fixed-job reconciliation and rollback boundaries.

Failed native API probes, the prelaunch indentation failure, initial refused RAM launch and failed volume-field lookup are retained. The successful volume query uses the actual phase-2-vof field in the mixture domain. No failed attempt was relabelled successful. One-shot scripts intentionally refuse existing output directories and do not automatically replay uncertain scientific work.

Next numerical acceptance work is confined to the separate synthetic capillary benchmark: phase-specific flux integration, sufficient startup/penetration duration, convergence under prespecified controls and then a mesh/time study. Do not launch target rupture, reaction or recovery based on this smoke result. Review source-backed target inputs before advancing those independent scientific gates.


## Unit-depth and memory clarification

The planar Fluent volume uses a reference depth of1metre. Its initial1e-9m3 at that depth corresponds to a liquid cross-section1e-9m2; a per-depth volume has unitsm3/m=m2. See capillary/smoke_02/UNIT_INTERPRETATION.json. This is not a finite spherical capsule inventory.

The supported local memory index command completed for both shc-research and shc-failover-test (10files each) with provider none. Full-text search is available without an OpenAI embedding API key; semantic/vector search was not enabled. The first keyword search executed without backend error but returned no matches; positive retrieval is checked separately, not inferred from index completion.
