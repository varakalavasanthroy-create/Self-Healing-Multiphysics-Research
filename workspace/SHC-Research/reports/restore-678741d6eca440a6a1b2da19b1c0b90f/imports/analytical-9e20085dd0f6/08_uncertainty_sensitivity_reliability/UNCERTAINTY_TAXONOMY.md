# UNCERTAINTY TAXONOMY — Stage 8

Per `planning.md`'s Stage 8 requirement, every uncertainty in this project is classified into exactly
one of four categories. Nothing here is invented — each entry is grounded in a specific, already-
existing artifact (the assumption register, the evidence-tier table, a real numerical convergence
result, or the standing absence of experimental data).

## MODEL UNCERTAINTY
Uncertainty from the choice of governing physics/mathematical form itself, independent of any
parameter's numeric value.

| Source | Where documented | Nature |
|---|---|---|
| Fixed pre-existing crack (no growth law) | Phase 2 `crackGeometry.m`, Stage 2 audit | The crack is a boundary condition, not simulated growth — a structural modeling choice (reaffirmed at Stage 6 when a literature search found no usable growth law for this material system) |
| Lognormal family for capsule diameter/thickness | Assumption A-07, `distributionShapeSensitivity.m` | The distribution *shape* is assumed, not measured (EV-E03 gives only mean+SD) |
| Diameter-thickness correlation form (Gaussian copula) | `CapsulePopulation.m` assumption register entry | The dependence structure between D and t is a modeling choice, not measured |
| Healing coverage = volume-filling upper bound, not efficiency | `healingCoverage.m`, Stage 6/7 checkpoints | A deliberate model-scope restriction, not an approximation error |
| Maximum-principal-stress (not von Mises) brittle criterion | `principalStressFailure.m`, Stage 6 `MATERIAL_FAILURE_MODEL_VERIFICATION.md` | A correct but still *chosen* failure model for a brittle shell |

## PARAMETER UNCERTAINTY
Uncertainty in the numeric value of a physical input, for parameters whose functional form is not in
question.

| Parameter | Tier | Admissible range/status | Source |
|---|---|---|---|
| shellSigma0 (DG-01) | F | [40, 400] MPa, sensitivity-only, NaN by construction | `parameterEvidenceTable.m` |
| shellWeibullM (DG-02) | F | [1.5, 8.0], sensitivity-only, NaN by construction | `parameterEvidenceTable.m` |
| fluidViscosity (DG-14) | F | [3, 15] mPa·s (binary-mixture data only) | `literatureEvidenceDatabase.m`, `ANSYS_CFD_STATUS.md` |
| fluidSurfaceTension (DG-12) | F | [30, 35] mN/m, no primary source | same |
| fluidContactAngleDeg (DG-13) | F | [10, 30] deg, no primary source | same |
| Shell thickness statistics (DG-15) | E | CV and D-t correlation are user-supplied sensitivity inputs (single SEM measurement, N=1) | `CapsulePopulation.m` |

These six are quantified this stage via Sobol/Morris (see `SENSITIVITY_ANALYSIS.md`) — the real, already-
executed Stage 6 Phase 10 result identifies shellWeibullM and shellSigma0 as dominant for the rupture
response, and capsuleDiameter/shellThickness/crackApertureScale as dominant for the transport response.

## NUMERICAL UNCERTAINTY
Uncertainty from finite sampling, mesh/grid resolution, or solver tolerance — present even if every
physical parameter were known exactly.

| Source | Real magnitude (this stage/Stage 6/7) |
|---|---|
| Monte Carlo sampling of the capsule population (N=100000) | 95% CI half-width on mean diameter = 6.26e-8 m (63 nm) against a 40.29 µm mean — negligible relative to parameter uncertainty above |
| PDE Toolbox FEA mesh convergence (Stage 7) | 1.03% relative change at the finest of 4 mesh levels |
| Transport marching-vs-ODE45 agreement (Stage 6) | ~8e-9 relative |
| Simulink-vs-MATLAB-reference agreement (Stage 6) | RMSE 1.54e-08 |
| Sobol/Morris estimator noise | Not separately quantified this stage (see Limitations in `STAGE_8_CHECKPOINT.md`) |

Numerical uncertainty is, in every case checked so far, orders of magnitude smaller than parameter
uncertainty — the dominant uncertainty in every headline result (rupture probability, coverage fraction)
is parameter uncertainty (DG-01/DG-02), not numerical error.

## EXPERIMENTAL UNCERTAINTY
Uncertainty in comparing model outputs to physical measurement.

**Status: not applicable — no experimental data exist anywhere in this project.** Every data gap
(DG-01, DG-02, DG-12, DG-13, DG-14, DG-15) remains open; the source MATLAB project's own `AGENTS.md`
(Section 15) and every prior Stage checkpoint confirm this independently. This category is listed here
only to satisfy the planning document's required taxonomy — it is empty by the project's own honest
accounting, not overlooked.
