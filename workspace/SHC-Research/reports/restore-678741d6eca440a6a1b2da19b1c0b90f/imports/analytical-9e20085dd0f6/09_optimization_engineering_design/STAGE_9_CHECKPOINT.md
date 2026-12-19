# STAGE 9 CHECKPOINT — OPTIMIZATION & ENGINEERING DESIGN

Status: **REAL DATA EXTRACTED AND FORMALIZED, TWO GENUINE ANOMALIES FLAGGED HONESTLY. Stage 9 approval
NOT YET GRANTED — awaiting your review. Stage 10 NOT started.**

## WHAT WAS REVIEWED FIRST
`planning.md`'s Stage 9 section (objective; the DOE/LHS/grid/Bayesian/GP/NSGA-II/gamultiobj/Pareto/
fmincon/surrogate method list; the design-variable and objective lists; the hard rule "do not optimize
an unvalidated model and present the result as experimentally demonstrated"). Stage 8's checkpoint and
commit `e38c742`. Current git state of all three repositories, verified directly.

## WHAT THIS STAGE ACTUALLY DID
No new optimization was run. Stage 6's Phase 10 (`master.p10.optimisation`, `master.p10.maps`) already
genuinely executed a grid search (1620 points), an `fmincon` gradient refinement, a `gamultiobj` Pareto
front (21 points), and six 2D design maps — all real, from the batch run reported in
`06_computational_workflow/EXECUTION_LOG.md`. Stage 8 established the pattern of extracting full detail
from already-real Stage 6 Phase 10 work rather than re-running it; Stage 9 applies the same pattern to
the optimization side of Phase 10 (Stage 8 covered the uncertainty/sensitivity side).

## REAL RESULTS
- **Method selection matches `planning.md` exactly**: grid search + `fmincon` + `gamultiobj`, with
  Bayesian optimization and GP regression explicitly declined (cheap evaluations don't justify their
  cost) — a deliberate, documented choice, not an oversight.
- **Design variables**: capsule diameter, shell thickness, number density — matching `planning.md`'s
  "capsule diameter / shell thickness / capsule concentration."
- **Composite objective**: rewards coverage and rupture probability, penalizes volume fraction above a
  5% target — matching "healing efficiency / rupture probability / material integrity / mass fraction."
- **Grid search best**: diameter 76.36 µm, thickness 6.00 µm, density 2.00e11 m^-3, objective -0.000720.
- **fmincon refined**: diameter 41.60 µm, thickness 5.33 µm, density 2.156e11 m^-3, objective -0.000538,
  rupture probability 0.000877, volume fraction 0.00813 (both constraints satisfied).
- **Pareto front**: 21 non-dominated designs trading off coverage against volume fraction.
- **Six design maps**: thickness-vs-rupture, density-vs-coverage, reservoir-fill, aperture-transport,
  load-vs-rupture (with the full DG-01/DG-02 uncertainty band, spanning ~10 orders of magnitude at full
  load), diameter-vs-spacing — all real, monotonic, physically sensible trends.

See `DESIGN_OPTIMIZATION_RESULTS.md` and `DESIGN_MAPS.md` for full detail.

## HONEST, UNRESOLVED OBSERVATIONS (not smoothed over)
1. **Box-constrained grid optimum**: the grid search's best thickness and density sit exactly at the
   edges of their searched ranges (6.00 µm and 2.00e11 m^-3), meaning the reported optimum may not be an
   interior optimum of the true objective — the search box itself may be limiting the result.
2. **fmincon regression**: the `fmincon`-refined objective (-0.000538) is *worse* than the grid search's
   starting point it refined from (-0.000720) — reported exactly as computed, with a plausible but
   unverified hypothesis (a linear thickness constraint anchored to the grid-search point rather than the
   current iterate, combined with a step-size termination rather than a confirmed optimality condition)
   offered as a lead for future investigation, not as an accepted explanation.

Both are reported per this project's standing discipline (Stage 8 flagged an analogous unresolved Morris
anomaly) rather than silently re-run with different settings until they look better, which would itself
be a form of fabrication.

## VERIFICATION vs VALIDATION vs CALIBRATION
- **Verified**: the optimizer's method choices are internally justified and documented; the design maps
  reproduce trends consistent with already-verified module behavior (e.g. thickness-vs-stress matches
  the Phase 4 shell-stress-coefficient relationship).
- **Validated**: nothing — restated explicitly, quoting the source code's own `validityNote`: "This
  optimisation runs on a VERIFIED model, not a VALIDATED one... these designs should be read as a
  RANKING, not as performance guarantees."
- **Calibrated**: nothing — no objective weight or constraint threshold was tuned this stage.

## FILES CREATED
`09_optimization_engineering_design/`: `DESIGN_OPTIMIZATION_RESULTS.md`, `DESIGN_MAPS.md`,
`STAGE_9_CHECKPOINT.md` (this file), plus real extracted evidence CSVs (`gridSearch.csv`,
`refined.csv`, `refinedMetrics.csv`, `paretoDesigns.csv`, `paretoObjectives.csv`, six `map_*.csv` files,
`summary.txt`).

## FILES MODIFIED
`00_governance/PROJECT_POSITION_TRACKER.md` only.

## SOURCE-PROJECT INTEGRITY (verified via git, not assumed)
All extraction happened by reading the already-saved `STAGE6_master.mat` in the non-destructive working
copy `C:\Users\vasan\shm_stage6`; no new phase execution, no source-project access at all this stage.
MATLAB source project: zero modified tracked files, commit unchanged at `421862c`. Antigravity project:
same 21 pre-existing paths, mtimes unchanged since 2026-09-15/16.

## BLOCKERS
- No experimental data exist to validate any design recommendation — unchanged.
- The two honest anomalies above (box-constrained optimum, fmincon regression) remain unresolved and
  are explicitly not this stage's job to fix, per the "no unapproved scope changes" instruction —
  fixing them would mean re-running Phase 10's optimizer with different settings, which is a Phase 10
  code change requiring its own review, not a Stage 9 documentation task.

## NEXT-STAGE REQUIREMENTS
Per the hard-gate rule, Stage 10 (Final Verification, Validation & Handover) does not begin until you
review this checkpoint and explicitly approve.

---

**Stage 9 is complete: real Stage 6 Phase 10 optimization and design-map data extracted in full detail,
documented against `planning.md`'s exact requirements, and two genuine anomalies flagged honestly rather
than hidden or silently re-run. Awaiting explicit approval for Stage 10.**
