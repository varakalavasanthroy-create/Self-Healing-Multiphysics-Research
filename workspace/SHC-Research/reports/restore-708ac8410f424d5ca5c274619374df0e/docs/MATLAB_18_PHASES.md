# Desktop MATLAB phases 1–18: execution and limits

The complete 18-stage **software workflow executed successfully** on 6 November 2026 in MATLAB R2026a Update 5. It ran in one fresh process using one MATLAB thread, with 20,000 capsule samples, a unique source snapshot and preserved logs/results. All 92 required MATLAB verification checks passed. Two optional original optimizer checks remain excluded because Optimization/Global Optimization functions are unavailable.

This is not completion of target-material identification, independent ANSYS validation or experimental validation. Those claims require data and execution that software demonstrations cannot supply. The stage records keep `scientificValidation=NOT_ESTABLISHED`.

## Numbering

The archive has several incompatible numbering systems. This run follows the original **corrected_model phases 1–10**, followed by the **latest phase11_calibration / phases12_18 roadmap**. Phase 0 is a separate setup/evidence audit. It does not use the older framework's 13-row deliverable list, where phases 10 and 11 meant Mechanical and Fluent. The 18-phase run does not silently close those solver gates.

## Actual run and evidence

- Successful run: `results/matlab18/09745c7a-d259-4b67-aef0-2622db4f6605/`.
- Machine-readable board: `phase_status.csv` in that directory.
- Full execution report: `phase18_report.json`.
- Test details: `verification/`.
- Checked output hashes: `reports/matlab18/09745c7a-d259-4b67-aef0-2622db4f6605/acceptance.json` (488 artifacts at acceptance).
- Source preservation passed for the original working sources, drivers and isolated MATLAB source snapshot.
- First failed orchestration attempt: `results/matlab18/9087b54b-d354-425e-b87c-51a1b1f33369/`. An empty-structure append error in report assembly was corrected; the failed attempt is retained.

## Phase-by-phase results

Every row below has an actual `phase_NN/phase_results.mat` and `execution.json`, plus phase-specific numerical files where applicable. Legacy phase helpers also write their detailed tables/reports inside the isolated source snapshot's `corrected_model/results` and `docs` directories.

| Phase | Executed software | What remains scientifically open |
|---|---|---|
| 1 | Material records, elastic identities, fluid-state declaration and material sensitivity | Target fluid properties and grade-specific phase evidence are conditional. |
| 2 | Capsule/crack/RVE geometry, intersection classification and dimension checks | Geometry distributions/roughness/contact require measurements. |
| 3 | Williams crack fields, corrected hydrostatic/deviatoric decomposition and asymptotic-admissibility checks | Actual finite specimen K-dominance and plastic/contact effects are not established. |
| 4 | Evaluated three-region elasticity, six limiting checks and frozen stress/traction regressions | No runtime symbolic proof or local crack–capsule/rupture simulation is claimed. |
| 5 | Encounter statistics, outer-traction reconstruction and conditional rupture bands | Shell/competing interface failure parameters are uncalibrated. |
| 6 | Finite-reservoir transport, conservation, grid/closed-form agreement, wetting and regime checks | Actual neck, gas replacement, wetting and reactive transport are not measured. |
| 7 | 20,000-sample correlated population, spatial statistics, convergence and distribution-family comparison | Population shape/correlations are assigned assumptions, not fitted measurements. |
| 8 | Integrated chain, shell cross-check, probability bounds and nonnegative mass ledger | Missing rupture calibration is not replaced by an invented threshold; filling is not healing. |
| 9 | 86-check foundation gate and enhanced seven-mode/flow/cure/recovery/sensitivity study | Simulink, PDE, Mechanical and Fluent were not executed by this stage. |
| 10 | Low-budget conditional LHS/Morris/Sobol screening and a 27-design finite-grid ranking | Sampling is not a converged posterior; finite grid is not fmincon/gamultiobj or a global optimum. |
| 11 | Actual two-parameter Weibull fit on a deterministic synthetic fixture | Paired physical failure/geometry observations and verified stress mapping are absent. |
| 12 | Finite-supply flow and nonoverlapping mass-ledger demonstration | The ledger is model-derived, not an independently measured balance. |
| 13 | Effective ROMP rate fit using the identifiable constant-activity/isothermal synthetic subcase | Intrinsic reaction rate cannot be separated from active catalyst concentration; target kinetics remain unset. |
| 14 | Matched synthetic Mode I/II/III critical-energy reductions | No real matched virgin/healed observations, bonded area or adhesion calibration. |
| 15 | 2,000-draw propagation in declared log-viscosity/log-tension coordinates with failed-draw accounting | Assigned covariance is not a measured posterior. The response is a capillary driving-rate scale, not an actual front trajectory. |
| 16 | Versioned evidence categorization and missing-input/domain checks | Missing target evidence is explicitly NOT_IDENTIFIABLE; no source values are invented. |
| 17 | Finite-grid feasible ranking and nondominated coverage/volume-fraction trade-off | Manufacturing recommendation remains false; target optimization is blocked by missing calibration. |
| 18 | Locked synthetic held-out-time evaluation of the fitted conversion curve, with role/batch/unit guards | This is self-consistency at different times, not independent experimental validation. |

## Verification and numerical examples

| Required suite | Passed |
|---|---:|
| Framework (excluding 2 unavailable optimizer tests) | 51 |
| Independent mechanics | 16 |
| Weibull inference | 6 |
| Phase12–18 tools | 11 |
| Portable kernel equilibrium/poles | 2 |
| New orchestration/distribution/evidence/held-out/grid checks | 6 |
| Total | 92 |

The additional gamma sampler uses an independent MATLAB RandStream, tests positivity, seed reproducibility/RNG isolation and theoretical moments at shapes 0.5, 1 and 16. It is explicitly a portable rejection sampler, not a claim of bit-identical `gamrnd` output. No MATLAB product or license protection was bypassed.

The original two optimizer tests (`testNormalizedMapAndPhysicalFeasibility`, `testGridIncumbentAndObjectiveArePreserved`) remain excluded. Separate checks establish finite-grid selection and nondominance; they do not certify the unavailable continuous/genetic optimizers.

Observed synthetic examples:

- Phase 11: fitted Weibull scale `1.199955024e8 Pa`, shape `4.012323834`, fixed reference volume `1e-15 m³`. These recover a deliberately generated fixture, not PMMA calibration.
- Phase 13: effective propagation `0.000999999999943 s^-1`, effective network rate `0.000500000000165 s^-1`.
- Phase 14: synthetic energy ratios `[1.2, 0.5, 0.2]` for I/II/III; values above one are retained rather than clipped.
- Phase 15: all 2,000 assigned-coordinate draws returned finite responses. The stored 95% interval is a sampling percentile interval under assigned inputs, not a confidence interval on material performance.
- Phase 17: 27 grid candidates and 6 nondominated returned rows. Processing survival and matrix integrity remain unestablished.
- Phase 18: 40 synthetic held-out times, conversion RMSE `1.416073471e-11`, MAE `1.295944532e-11`. No observed physical measurement is used.

The Python acceptance checker separately rejects duplicate/missing phase IDs, mismatched output paths, failed test counts, invalid effective rates, invalid capsule geometry/units, and attempts to promote synthetic results to scientific validation. The desktop Python test suite passed 23 tests after this work.

## Reproduce

From `C:/Users/Admin/Desktop/vasanth_25mem4r27/SHC-Research`:

```powershell
.\.venv\Scripts\python.exe scripts\run_matlab_18_phases.py
.\.venv\Scripts\python.exe scripts\summarize_matlab18.py
```

The runner creates a new UUID directory, copies a fresh source snapshot, runs the required tests first and stops on failure. It enforces one local analytical process, requires 8 GiB free RAM and 20 GiB free disk, uses a one-hour observation deadline and never automatically retries a timed-out/live job. An earlier RUNNING or timed-out 18-phase attempt requires inspection before another run.

No continuous schedule or additional startup task was enabled by this work. These model runs are manual and local. Existing service startup configuration is separate from model qualification.

## Physical completion inputs

`config/matlab18_target_inputs.template.json` lists the missing formulation, observations, uncertainty/covariance, calibration, feasibility and held-out acceptance inputs with null values. It is disabled. It is a preparation template, not an implemented real-data importer or authorization gate.

To advance physical phases 11–18, provide traceable compatible measurements and lock the actual formulation. Refit only calibration batches; preserve independent held-out observations and predeclare error/coverage targets. Mechanical/Fluent model-specific verification, mesh/time convergence and matched observable comparison remain separate required activities.

## Recovery

State backup and isolated restore succeeded at `D:/SHC-Research-Backups/state-f7edad7dae8545cd8cf0da49d83a0c04.zip`: 1,001 files restored with matching hashes, and all three SQLite snapshots passed integrity checks. It includes terminal success/failure analytical and 18-phase attempts, source snapshots and original status labels. It does not establish a Windows crash/reboot test.

On interruption, inspect `state.json`, the recorded PID and `matlab.log` before doing anything. A timed-out process may still be alive. Preserve its directory; do not overwrite it or start another ID to evade the local reconciliation check. Restores go into isolated directories; existing ANSYS/MATLAB/application configurations are not replaced.
