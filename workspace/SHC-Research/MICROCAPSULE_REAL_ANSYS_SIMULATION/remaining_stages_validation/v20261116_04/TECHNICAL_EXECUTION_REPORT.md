# Resource recovery and native Fluent campaign — v20261116_04

## Confirmed execution

The user freed C: space independently. Preflight at 2026-11-16T10:08:00Z found 27.86 GiB disk space, 17.62 GiB available RAM, no engineering solver processes and no active Prefect runs. No research directory was archived, removed or relocated by this recovery operation. The verified D: backup remains separate.

The previous v03 campaign expired while waiting for resources, with zero native cases launched. Its state and output directories are preserved. A new evidence root was created instead of replacing that record.

Current Prefect run: `0d7bd675-ad81-493c-8d3f-b1b3caedf21a` (`raspberry-rattlesnake`), flow `shc-authorized-three-grid-native-spatial-study-v4`.

Fluent reported **Ansys Fluent 2026 R1** after successful native launch. The coarse mesh was read by the solver and initialized case/data files were written. Native per-step records have confirmed nonzero physical-time advancement (at least step 12, 18 ns at the first independent analysis). This is an early progress observation, not the final simulated endpoint. Read the live CSV for subsequent advancement.

## Preserved numerical contract

- Meshes: 14,981, 33,449 and 75,273 cells, byte-identical to prepared inputs.
- Common step: 1.5 ns; requested endpoint: 9 µs / 6000 steps.
- Two CPU processes; no automatic retries; sequential heavy-solver lock.
- All 27 inspected physical/solver assignment expressions agree with the historical parent adapter.
- Initial liquid is confined to the circular capsule cavity; rupture is prescribed, not mechanically predicted.
- Native cell liquid inventory and phase-specific face flux are recorded every step. Full-field checkpoints are recorded every 100 steps.
- Original 20 GiB free-disk guard, RAM and active-application guards remain in force before each case.
- A case failure stops the campaign. A case exceeding the existing three-hour review budget is not force-terminated; after its normal completion downstream launches stop for review.

## Status and interpretation

Coarse case: FAILED at physical step 13 (19.5 ns attempted). Twelve accepted per-step native records reach 18 ns. Continuity stalled near 2.1920e-5 after 400 iterations at step 13, above the unchanged 1e-5 criterion; velocity residuals were approximately 1.3211e-8 and 1.1439e-8. The failure handler closed its owned Fluent session normally. Medium and fine cases were NOT EXECUTED. Spatial uncertainty and mesh independence are NOT ESTABLISHED. The early global inventory residual is not proof of interface accuracy or physically meaningful crack filling.

No evolved field checkpoint beyond initialization was reached because full-field cadence was 100 steps. The per-step CSV and native transcript retain advancement through the accepted steps and the failed attempt respectively. No animation or crack-release result is claimed from this attempt.

A bounded 20-step diagnostic was prepared to tighten the pressure AMG termination factor from 0.01 to 0.001, leaving physical parameters, 1.5 ns step, 1e-5 nonlinear residual criterion and 400-iteration limit unchanged. This is a separately labelled numerical diagnostic, not a silently modified baseline. Its two launch attempts (Prefect 78680b39-00d1-47a3-8844-e5de4c2759b4 and a0561224-4a18-437a-9c09-53ef7befcf62) failed before creating solver outputs because the shared heavy-solver byte lock was held. No overlapping solver was launched and the lock was not bypassed or removed. An unrelated ANSYS process was observed during the first lock failure and subsequently exited; that observation does not establish which process holds the lock. Further launches require checking actual lock availability and all engineering jobs.

The original 4 µm criterion at 30 µs remains FAILED on historical evidence. The 9 µs campaign is a limited spatial diagnostic and cannot establish that criterion. No physical parameters or acceptance criteria were changed to seek a pass.

Shell rupture, actual curing and mechanical recovery remain BLOCKED by target calibration. The v03 mathematical benchmark results and calibration requirements remain applicable; they are not material-specific physical predictions.

## Evidence and continuation

Live campaign state: `07_numerical_verification/three_grid_native_study/CAMPAIGN_STATE.json`.

Coarse native case: `07_numerical_verification/three_grid_native_study/08_fluent_cases/CFD01_L1_A03/`. Inspect `native.trn`, `execution.json`, `phase_inventory_and_flux_per_step.csv` and native case/data files. Transient checkpoints are under the sibling `09_fluent_transient_data` directory.

`PROGRESS_MANIFEST.json` records the failed campaign. Its native step/time fields reflect saved-field cadence; the per-step CSV contains intermediate times. The independent comparison JSON is an analysis snapshot, not a live feed.

The independent analyzer has run on the partial records. It found a maximum early global inventory residual of approximately 5.62e-16 relative to initial liquid, zero crack inventory change, and no completed mesh comparison. This result applies only to the accepted first 18 ns. Do not submit another solver while any engineering computation or shared resource lock is active. Inspect resource ownership before submitting the separately labelled bounded diagnostic. Preserve partial failures; do not overwrite or silently retry them. No GCI calculation is justified solely by the presence of three meshes.
