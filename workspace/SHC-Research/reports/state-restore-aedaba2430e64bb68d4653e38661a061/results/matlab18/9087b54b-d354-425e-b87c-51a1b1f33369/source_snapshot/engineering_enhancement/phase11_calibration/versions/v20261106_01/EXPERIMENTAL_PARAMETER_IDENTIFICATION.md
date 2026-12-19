# Phase 11 — Experimental parameter identification

Execution identifier: v20261106_01, 6 November 2026. Baseline: formal run_c9e315ec-c470-4c95-b927-1bf1101fa23e; MATLAB R2025a Update 1. Input configuration: frozen 171-source manifest, OPEN target formulation, fixed-reference-volume Weibull model. Exact execution software/version and results are in executions/*/execution.json. Target observations: none supplied.

## Five critical unknowns

| Priority | Known and currently calculated | Analytically accessible | Laboratory / inverse identification | Evidence before accepting target prediction |
|---|---|---|---|---|
| A: shell failure statistics | PMMA elasticity/geometry have provisional literature working points; nonuniform shell tensor and assumed hazard calculate | Proportional-load stress scaling, integrated hazard and likelihood at fixed V0 | Paired D/t/defect maps, processing survival and capsule tests; inverse stress calibration then sigma0/m likelihood | Traceable force/geometry; reviewed contact/stress maps; censor/competing-event labels; independent batches and precision/identifiability |
| B: crack-driven activation | Formal rupture quantile exceeds matrix initiation; intact incident crack field already exists | Initiation candidate and geometry-dependent stresses under current assumptions | Track crack, capsule and interface together; classify rupture/debond/deflection/penetration and connected release | Time-resolved registered path, load, capsule position and neck/access; actual specimen geometry; do not extrapolate the stationary crack above KIc |
| C: DCPD wetting/delivery | Finite reservoir, neck and static-slit flow calculate under explicit conditions | Conservation, slit resistance, conditional filling, negative controls | Actual grade phase/viscosity/tension/advancing-receding angles, gap/neck/vent/retention; inverse mobility only with independently constrained properties | Independent mass ledger, liquid identity, gap/contact and connected-path evidence; held-out front/release histories |
| D: ROMP/rheology | Candidate activation/propagation/network/viscosity law and analytic fixtures exist | Parametric histories, dimension checks and structural confounding | Finalize DCPD/catalyst; activity, multirate/isothermal DSC, assigned FTIR/NMR conversion and multifrequency rheology; joint inverse fitting | Identifiable parameter combinations, phase-basis catalyst concentration, residual/postgel reaction, withheld thermal/contact histories |
| E: mode recovery | Mode energies and candidate bonded-area energy law exist; coefficients synthetic | Mode-dependent ratios, modulus-to-toughness conversion and conditional closures | Matched virgin/damaged/healed specimens, measured mode partition, independently measured bonded area/cure/stiffness | Separate I/II/III critical energies; friction/closure/no-agent/no-catalyst controls; independent batches and mixities |

No confirmed target shell strength, neck law, wetting law, kinetics or healed mode energy is available. Literature priors, inverse estimates and measurements have different statuses in the generated matrix. All uncertainty entries without a measured budget remain OPEN.

## Model and evidence trace

The existing framework and dependency audits are preserved, not copied into a new mechanics implementation. See PROJECT_INSPECTION.md for current inventory/review depth. The estimator reads **reviewed numerical reductions**, not unvalidated raw force data. Use the existing acquisition schemas/import validator before constructing the estimator table. Evidence-ID strings are references, not authentication or scientific approval.

Published source reconciliation remains essential: F26/D27 is Peng PMMA/n-octadecane, F30/D31 is UF/DCPD, and F31/D26 is bulk PMMA rate-dependent indentation. Do not join F/D identifiers by numeric suffix. The 39-paper applicability matrix records targeted review versus screening; this phase does not claim a new full equation review of every PDF.

## Acceptance decision

Phase 11 preparation/inference-software verification can finish with real parameters OPEN. Experimental parameter identification is not complete until the relevant observations, uncertainty/precision targets, identification and independent evidence are accepted. Phase 12 target transport calibration cannot enter before its formulation/geometry/liquid evidence gate. Stop at that gate; no Phase 12–18 fitting, optimization or validation is represented here.
