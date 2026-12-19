# Self-healing composite enhancement framework

Current follow-up: [independent audit and prioritized laboratory readiness](../priority_validation/README.md), with [audit revision provenance](AUDIT_REVISION.json). The preceding-release execution summary/manifest below are retained historical records. Current audit verification is 16/16 independent checks and 53/53 framework regressions; the sensitivity peak search was revised. Both ANSYS validation tracks are now deferred by the user.

Target: **epoxy matrix / PMMA shell / proposed DCPD core**. Original source and research files are preserved. This separate package implements and verifies the available mathematical/software phases, supplies reviewable simulation inputs, and leaves unexecuted physical/calibration gates explicit. It is **not a calibrated or experimentally validated digital twin**.

The user authorized all remaining phases after the Phase-1 audit, then explicitly confirmed that DCPD composition and metathesis catalyst identity/generation/loading/location remain **OPEN PARAMETERS**. See [formulation scope](documentation/FORMULATION_SCOPE.md) and [machine-readable formulation](formulation/open_formulation.json). No specific Grubbs generation or target catalyst loading is assumed.

## Delivered work in the requested order

| Deliverable | Files and evidence |
|---|---|
| 1 — Existing project audit | [Phase-1 overview](../phase1_audit/README.md), [source reconstruction/dependency map](../phase1_audit/CORE_AUDIT.md), [additional implementation audit](../phase1_audit/SUPPLEMENTAL_SOURCE_AUDIT.md) |
| 2 — Corrected scientific formulation | [Baseline corrections](documentation/BASELINE_CORRECTIONS.md), [mechanics implementation](documentation/MECHANICS_IMPLEMENTATION.md), [transport/ROMP/recovery equations](documentation/TRANSPORT_ROMP_HEALING.md) |
| 3 — Mode I, II and III derivations | [Signed fields, displacements, face jumps, energy and assumptions](../phase1_audit/MODE_EXTENSION_PLAN.md), executable `+shm/+mechanics` functions |
| 4 — Mixed-mode framework | Full symmetric-tensor three-region response, separate shell failure candidates, conditional 3D energy measure, planar MTS, and fixed-direction three-mode cohesive/recovery laws; see the same implementation documents |
| 5 — MATLAB enhancement | Separate [corrected source copy](../corrected_model/README_ENHANCEMENT.md), `+shm` packages, `tests`, `examples`, `setupFramework.m`, and [phase manager](runEnhancementStudy.m) |
| 6 — ANSYS implementation | [Mechanical/Fluent tutorial](documentation/ANSYS_ALL_MODES.md), `ansys/generate_cases.py`, eight generated representative APDL cases, Fluent specification and measurement templates |
| 7 — Research validation report | [Execution and limitations report](documentation/VALIDATION_REPORT.md), [phase-status matrix](PHASE_STATUS.csv), [actual results index](RESULT_INDEX.md), [independent review](documentation/INDEPENDENT_REVIEW.md) |
| 8 — Publication strategy | [Research/publication strategy](documentation/RESEARCH_PUBLICATION_STRATEGY.md), [primary literature update](documentation/LITERATURE_UPDATE.md), [experimental plan](documentation/EXPERIMENTAL_VALIDATION_PLAN.md) |

## Run the software

In MATLAB, navigate to this `framework` directory, then:

```matlab
setupFramework();
report = runEnhancementStudy();
disp(report.outputDirectory);
```

The manager creates a unique output directory, executes the test suite, preserves its actual result, stops on failed/incomplete tests, and then runs the conditional seven-mode/transport/cure/recovery/sensitivity study. It records a later study failure separately from a test failure. It does not start ANSYS/Fluent, select a catalyst or claim experimental validation.

Optional independent studies:

```matlab
cfg = ProjectConfig();
cfg.crackApertureMode = "derived_plane_strain";
precision = shm.validation.populationPrecisionStudy(cfg, report.outputDirectory);

design = designOptimization(cfg, GridPoints=5, ...
    ParetoPopulation=24, ParetoGenerations=8);

% Explicit synthetic thresholds test causality, not actual PMMA strength.
simcheck = shm.validation.simulinkCausalityStudy(cfg);
```

The new package uses MATLAB R2025a in the executed record. Optimization tests require Optimization/Global Optimization toolboxes, the binomial sampling study uses Statistics Toolbox, and the respective independent checks require licensed Simulink/PDE Toolbox. Missing execution is reported, never substituted by invented results. `setupFramework` deliberately puts the corrected copy on the path and checks `ProjectConfig` resolution. Use a separate MATLAB session when another project has a different loaded `ProjectConfig` class.

Every example's kinetic, neck, thermal and recovery coefficients are marked **SYNTHETIC**. Update the parameter structures only from compatible formulation evidence. Updating endo/exo metadata does not manufacture a composition-to-rate relationship; measured/fitted coefficients must be updated separately.

## What was actually executed

- Combined enhancement suite: **51 passed, zero failed/incomplete** in its final record.
- Copied original regression suite: **29/29 passed**, including an explicitly decoupled Simulink numerical comparison.
- Three actual synthetic physical-release/population Simulink scenarios: **46/46 checks passed**. Transient convergence and calibrated rupture-neck dynamics remain separate.
- Actual PDE Toolbox four-mesh and domain-size studies: peak stress difference **0.476%**, interface C0 **0.310%**, C2 **0.842%** in the corrected same-observable comparison. This is independent numerical verification, not ANSYS or physical validation.
- Seven equal-energy loading families, tapered-profile and ODE refinement, 20-input local conditional sensitivity, gel-deadline sensitivity and three-seed Monte Carlo sampling through one million capsules per seed.
- A conditional feasible design search: 80 grid designs, normalized refinement with incumbent retention and nine feasible returned Pareto rows (eight distinct designs). These are rankings under declared assumptions, not manufacturing/performance recommendations.
- Python input-generator checks passed; **no ANSYS Mechanical or Fluent solver was executed**.

See [execution summary](EXECUTION_SUMMARY.json) and [results index](RESULT_INDEX.md) for exact files, seeds, tolerances, failed attempts and actual output values. The source/content manifest and preservation check are supplied alongside this README.

## Main implementation boundaries

The intact concentric three-region linear elasticity architecture is retained. Arbitrary **uniform** remote stress is assembled from hydrostatic and rotated deviatoric tensor responses; stresses are added before eigenanalysis and volume hazard. A general actual crack/capsule configuration is not assumed axisymmetric. Finite crack gradients, contact/friction, branching and rupture-neck evolution still require the explicit structural model and calibration identified in the tutorials.

Smooth pure Mode II/III has no normal aperture in this model; the example correctly predicts no connected slit flow. Shear-mode transport needs a measured/solved accessible gap. The flow code assumes static walls, a homogeneous chemistry clock, incompressible pre-gel liquid and declared gas/reservoir conditions. Catalyst dissolution/species transport, moving-wall Reynolds flow, shrinkage, full thermal fields and two-way FSI are not solved by the reduced ODE.

The ROMP activation/propagation/network model, rheology and area/cohesive recovery are **candidate constitutive hypotheses** with explicit parameters. They are verified against mathematical limits, not fitted to the target formulation. MT estimates effective moduli of a declared equivalent spherical inclusion; it is not a local shell/crack solver. The damage compliance hypothesis has no calibrated crack-growth evolution law. The proportional cohesive law is not a general nonproportional fracture solver.

The authorization/gate history is documented in [AUTHORIZATION_AND_GATES.md](documentation/AUTHORIZATION_AND_GATES.md). All remaining external and formulation prerequisites are stated in the validation and experimental reports; no further approval is needed merely to continue already authorized software work.
