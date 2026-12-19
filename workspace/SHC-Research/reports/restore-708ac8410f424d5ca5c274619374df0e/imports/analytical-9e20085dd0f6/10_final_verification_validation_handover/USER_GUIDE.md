# USER GUIDE — Stage 10

How to run the MATLAB self-healing microcapsule digital twin and interpret its outputs. Written for
someone who wants to *use* the model, not modify it (see `DEVELOPER_GUIDE.md` for that).

## Prerequisites

- MATLAB R2025a (this project was executed on R2025a Update 1).
- Required toolboxes: Symbolic Math, Statistics and Machine Learning, Optimization, Global Optimization.
- Optional: Simulink (dynamic twin runs `NOT_EXECUTED` if absent, everything else still runs).
- ANSYS and a CFD solver are **not required to run the model** — they are only used for independent
  validation, which this project's environment does not have installed (see `VALIDATION_REPORT.md`).

## Running the model

```matlab
cd <project root>          % SelfHealingMicrocapsule_PHASE0_PHASE10_v2/
setupProject                % adds paths, reports toolbox availability
runAllTests                 % 29 verification tests — all must pass before trusting any result
master = runAllPhases       % runs Phase 0 through Phase 10, figures, animations
```

For a different sample size or resolution:
```matlab
cfg = ProjectConfig(McSamples=1e6);
master = runAllPhases(Config=cfg);
```
For full resolution (slower — 1e6 Monte Carlo samples, 240-frame animations):
```matlab
cfg = ProjectConfig(FullResolution=true);
master = runAllPhases(Config=cfg);
```

## What you get back

`master` is a struct containing every phase's results (`master.p0` through `master.p10`), the test
results, the final GO-gate verdict (`master.final`), and generated figures/animations manifests. Two
outputs matter most for a first-time user:

- **`master.final.overallNote`** — one sentence stating the computational, independent-numerical, and
  experimental status separately (never merged).
- **`master.final.questions`** — 8 plain-language questions ("Does the analytical model work?", "Is the
  Phase 10 optimisation based on a validated model?", etc.) each with a mechanically-determined answer.

## Reading a rupture probability or coverage number

Every rupture probability in this project is reported as a **band**, not a point estimate, because the
shell strength (`shellSigma0`) and Weibull modulus (`shellWeibullM`) are unmeasured (data gaps DG-01/
DG-02). A single "nominal" number exists for convenience but should never be read as a precise
prediction — see `08_uncertainty_sensitivity_reliability/RELIABILITY_AND_CONFIDENCE_INTERVALS.md` for the
full band and its width (spans up to ~10 orders of magnitude at full load in the Stage 9 design maps).

## Design optimization outputs

`master.p10.optimisation` and `master.p10.maps` contain grid-search, `fmincon`-refined, and Pareto-front
design recommendations (see `09_optimization_engineering_design/`). These rank designs *within the
current verified model* — they are not experimentally demonstrated engineering guarantees. Two honest,
unresolved anomalies in this output are documented in that stage's checkpoint and should be read before
trusting the `fmincon`-refined point over the grid-search point.

## If something looks wrong

If a rerun produces different regression-benchmark values than the frozen ones in
`validation/regressionBenchmarks.m`, **stop and investigate** — do not proceed and do not overwrite the
benchmark. This is a hard project rule (see `AGENTS.md` §10, §13.7).

## Where to look next

- Physical model summary: `SCIENTIFIC_MODEL_REPORT.md`
- What has and has not been verified/validated: `VERIFICATION_REPORT.md`, `VALIDATION_REPORT.md`
- Uncertainty and reliability: `08_uncertainty_sensitivity_reliability/`
- How to reproduce this exact project state: `REPRODUCIBILITY_GUIDE.md`
