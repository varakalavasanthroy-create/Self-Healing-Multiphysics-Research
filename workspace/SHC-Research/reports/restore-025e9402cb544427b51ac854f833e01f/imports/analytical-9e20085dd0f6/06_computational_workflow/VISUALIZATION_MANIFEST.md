# VISUALIZATION MANIFEST — Stage 6

Every image and animation listed here is a real MATLAB render of already-computed, already-validated
Stage 6 results (`STAGE6_master.mat`, the same successful run reported in `EXECUTION_LOG.md`) — nothing
is a mockup, and no figure was hand-drawn or description-only. Each item is labeled exactly as the source code
labels it: **[DATA]** (plotted straight from a computed number), **[SCHEMATIC]** (an illustrative shape
or sweep not fitted to a growth/time law), or **[ONE REALIZATION]** (a single disclosed random draw from
an already-validated ensemble probability, not a per-agent prediction).

## 1. 2D figures — 32 total, all pre-existing project code, generated for real this session

Full list and generation status: `visualizations/2d_figures/FIGURE_MANIFEST.csv` (all 32 report
`generated=1`). Highlights relevant to this request:
- `01_geometry.png` — capsule/crack cross-section **[DATA]**
- `08_shell_failure_probability.png`, `09_weibull_sensitivity.png` — brittle Weibull failure curves **[DATA]**
- `18_population_distribution.png`, `19_capsule_spacing.png` — random capsule population statistics **[DATA]**
- `20_MonteCarlo_convergence.png` — Monte Carlo convergence ladder **[DATA]**
- `21_healing_coverage.png` — healing coverage upper bound **[DATA, explicitly labeled upper bound]**
- `27_Sobol_indices.png`, `28_Morris_screening.png` — Phase 10 sensitivity analysis **[DATA]**
- `22_MATLAB_Simulink_comparison.png` — the real RMSE/gate-GREEN comparison from this session **[DATA]**
- `23_MATLAB_ANSYS_comparison.png`, `25_experimental_comparison.png` — honestly rendered as
  **NOT AVAILABLE** (no ANSYS run, no experimental data exist anywhere in this project)

## 2. Animations — 12 total, all pre-existing project code, generated for real this session

Full list: `visualizations/animations/ANIMATION_MANIFEST.csv`. Every title bar in these animations
already carries the project's own DATA/SCHEMATIC tag (quoted from source in `FAILURE_AND_REMEDIATION_LOG.md`-
adjacent review); the two most relevant to "random crack generation" and "healing":
- `animation_02_crack_propagation.mp4` — **[SCHEMATIC]** illustrative sweep of the loading scenario
  (crack approaching the capsule) using the real aperture law; explicitly NOT a simulated growth law —
  per your decision this session, no fitted crack-growth law was added (see Section 4).
- `animation_06_capsule_rupture.mp4`, `animation_07_healing_agent_release.mp4`,
  `animation_10_crack_filling.mp4`, `animation_11_healing.mp4` — **[DATA]**, driven by the real Phase
  5-8 rupture/release/transport/coverage results.
- `animation_12_multicapsule.mp4` — **[DATA]**, genuine 3D (this animation already used `scatter3`/3D
  view in the existing codebase; it is a real 3D multi-agent + crack-plane animation, not new this
  session, just generated for real for the first time in this project's Stage 6 record).

## 3. New this session: additional static 3D/2D figures and one new 3D animation

Written in `stage6_extra_3d_viz.m` (new file, additive only — no existing `.m` file was modified), using
only already-computed real data (`master.p2.rve`, `master.p7.hardCorePoints`,
`master.p7.chain.ruptureProbabilityGivenEncounter`, `master.p3/p4.crackTip`). No new equations, no new
fitted parameters.

| File | Shows | Label |
|---|---|---|
| `3d_figures/3D_01_random_capsule_placement_and_crack.png` | Real hard-core RSA capsule placement (Phase 2's `geometry3D`) in the 3D RVE, with the crack plane | **[DATA]** |
| `3d_figures/3D_02_multiagent_encounter.png` | Real 400-capsule hard-core population (Phase 7), colored by the project's own encounter criterion (within one capsule radius of the crack plane) | **[DATA]** |
| `3d_figures/3D_03_stochastic_rupture_and_release_realization.png` + `3D_03_realization_table.csv` | Every encountered capsule assigned ruptured/intact via ONE disclosed Bernoulli draw at the real, already-validated `ruptureProbabilityGivenEncounter`; full per-capsule table exported for inspection | **[ONE REALIZATION]**, seed disclosed (`cfg.seed + 1301`) |
| `3d_figures/3D_04_random_placement_multiple_seeds.png` | Four independent RSA placements (different seeds), side by side, proving the placement is genuinely randomized and not a fixed illustration | **[DATA]**, 4 seeds |
| `3d_figures/2D_05_brittle_vs_ductile_criterion_contrast.png` | Real computed max-principal-stress and von-Mises values at the same crack-tip state, side by side with the DG-01 strength band, showing why the brittle criterion (not von Mises) governs the shell | **[DATA]** |
| `animations/animation_13_3D_stochastic_healing_realization.mp4` | 360-degree rotating camera around the exact same Section-3 realization, 120 frames | **[ONE REALIZATION]**, same seed |

## 4. Crack-growth model — decision and rationale (your choice this session)

A literature search across all 39 corpus papers found: (a) D37, a real fitted Paris-type fatigue law,
but for an unrelated laminated composite, not this project's material system; (b) D19, the paper
actually about microcapsule/DCPD fatigue crack growth, reports growth only as graphs/qualitative trends
("crack propagation... proceeded at a constant rate," growth rate drops with reduced delta-K), never a
fitted equation. No paper supplies growth-rate material constants for this project's actual PMMA/
epoxy/DCPD system. You chose: **qualitative/schematic only, no invented constants** — consistent with
this project's existing Tier-F/DG discipline. No new crack-growth code was added; the existing
`animateCrackPropagation` schematic (already in the codebase, already labeled SCHEMATIC) remains the
project's only crack-advance illustration, and it is not re-labeled as anything more than that.

## 5. Related deliverables produced alongside these visuals

- `MATERIAL_FAILURE_MODEL_VERIFICATION.md` — re-verifies (against the live executed code) that the
  brittle PMMA shell is failed by maximum principal stress + Weibull, never von Mises, while von Mises
  is correctly reserved for the epoxy's plastic-zone/LEFM-validity check.
- `LITERATURE_VALIDATION.md` — three exact quantitative parameter matches against paper tables/text
  (shellE, matrixKIc, capsule geometry) plus the honestly-preserved D18 release-scaling discrepancy, and
  a disclosed limitation: this environment cannot render PDF pages as images (no `poppler-utils`, no
  configured PDF-viewer directory), so figure-level comparison uses the papers' own machine-extracted
  caption/axis text rather than pixel digitization.

## Source-project integrity

All generation happened inside the non-destructive working copy `C:\Users\vasan\shm_stage6` (excludes
`.git` from the original MATLAB project). No file in either source project (MATLAB project, Antigravity
project) was read, written, or executed in producing any image or animation listed here.
