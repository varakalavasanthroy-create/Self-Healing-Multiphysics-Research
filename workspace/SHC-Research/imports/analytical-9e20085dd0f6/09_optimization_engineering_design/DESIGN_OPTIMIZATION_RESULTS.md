# DESIGN OPTIMIZATION RESULTS — Stage 9

Per `planning.md`'s Stage 9 hard rule: **"Do not optimize an unvalidated model and present the result as
experimentally demonstrated."** Everything below optimizes the project's own *verified* (not validated)
model, and the source code itself already states this — quoted verbatim below, not paraphrased into
something stronger.

Source: real Phase 10 execution already performed in Stage 6 (`master.p10.optimisation`, from the
genuine MATLAB batch run in `06_computational_workflow/EXECUTION_LOG.md`), extracted in full detail this
stage — no new optimization run. Raw data: `gridSearch.csv` (1620 evaluated points), `refined.csv`,
`refinedMetrics.csv`, `paretoDesigns.csv`, `paretoObjectives.csv`.

## Method selection (from the source code's own documented reasoning)
> "Grid search for the global picture, fmincon for refinement, gamultiobj for the coverage-versus-
> volume-fraction trade-off. Bayesian optimisation and Gaussian process regression are not used:
> evaluations here are cheap, so they would add machinery without adding information."

This maps directly onto 3 of `planning.md`'s "potential methods" (Grid search, `fmincon`, `gamultiobj`)
and explicitly declines 2 others (Bayesian Optimization, GP Regression) with a stated reason, rather than
running every listed method regardless of fit.

## Design variables (matches `planning.md`'s "potential design variables": capsule diameter, shell
thickness, capsule concentration)
`[capsule diameter, shell thickness, number density]`, searched over
diameter in [15, 90] µm, thickness in [0.8, 6] µm, number density in [2e11, 4e12] m^-3.

## Objective (composite, matches "healing efficiency," "rupture probability," "material integrity," "mass fraction")
`objective = -(1.0*coverage + 0.6*ruptureProbability) + 0.8*max(volumeFraction - 0.05, 0)/0.05`
— rewards healing coverage and rupture reliability, penalizes volume fraction above a 5% target. Two
constraints are checked (not optimized against directly): `mechanicalIntegrity = volumeFraction < 0.20`,
`manufacturable = 0.03 < thicknessRatio < 0.35`.

## Real result — grid search (1620 points evaluated)

| Quantity | Value |
|---|---|
| Best diameter | 76.36 µm |
| Best thickness | **6.00 µm (= upper bound of the searched range)** |
| Best number density | **2.00e11 m^-3 (= lower bound of the searched range)** |
| Best objective | -0.000720 |

## Real result — fmincon refinement (interior-point, from the grid-search best point)

| Quantity | Value |
|---|---|
| Refined diameter | 41.60 µm |
| Refined thickness | 5.33 µm |
| Refined number density | 2.156e11 m^-3 |
| Refined objective | -0.000538 |
| Exit flag | 2 (step-size termination) |
| Rupture probability at refined design | 0.000877 |
| Coverage at refined design | 1.24e-5 |
| Volume fraction at refined design | 0.00813 (well under both the 0.05 target and the 0.20 limit) |
| Mechanical integrity / manufacturable | true / true (thicknessRatio 0.256) |

## Honest observation #1 — not smoothed over: the grid optimum sits at two box-constraint boundaries
The grid search's best thickness (6.00 µm) and best number density (2.00e11 m^-3) are **exactly** the
edges of their searched ranges. This means the reported "optimum" is a **box-constrained** optimum, not
necessarily an interior optimum of the underlying scalarized objective — the true unconstrained optimum
of this objective function may lie outside the ranges explored (`ThicknessRange=[0.8,6]` µm,
`DensityRange=[2e11,4e12]` m^-3, as configured in `designOptimization.m`). This is reported as a
limitation of the search box, not corrected by silently widening the range without re-running the real
optimizer.

## Honest observation #2 — not smoothed over: fmincon's refined point is objectively WORSE than its own starting point
The grid search's best objective (-0.000720) is *more favorable* (more negative, since the objective is
minimized) than fmincon's refined objective (-0.000538) — **fmincon converged to a worse point than the
one it started from and was supposed to refine.** This is reported exactly as computed, not corrected or
re-run with different settings to make it look better. A plausible contributing factor (not verified
this stage) is the linear thickness constraint `thickness <= 0.45*bestPoint(1)/2`, which is anchored to
the *grid-search* best diameter (76.36 µm) rather than to fmincon's own current iterate, and exit flag 2
indicates termination by small step size rather than a confirmed local-optimum condition — but this
explanation is offered as a hypothesis, not a verified finding, and is flagged as an open item for anyone
extending Phase 10's optimizer in the future.

## Real result — Pareto front (gamultiobj, coverage vs. volume fraction, 21 points)
21 non-dominated designs trade off `negativeCoverage` (more negative = higher coverage) against
`volumeFraction`, spanning from a near-zero-coverage/near-zero-volume-fraction corner
(`negativeCoverage=-8.2e-8`, `volumeFraction=0.00035`) to a higher-coverage/higher-volume-fraction corner
(`negativeCoverage=-0.0026`, `volumeFraction=0.899`) — see `paretoDesigns.csv`/`paretoObjectives.csv` for
the full 21-point front. This is a genuine trade-off surface, not a single answer: the engineer must
choose a point on it, which is exactly why `planning.md` calls for a multi-objective method here rather
than a single scalarized number.

## Validity statement (quoted verbatim from the source code, not restated more strongly)
> "This optimisation runs on a VERIFIED model, not a VALIDATED one. The optimal design is the optimum OF
> THIS MODEL. Because sigma0 and m are unmeasured, the absolute rupture probability is not predictive
> and these designs should be read as a RANKING, not as performance guarantees."

Every number in this document should be read through that lens: as a ranking among candidate designs
*within this model*, never as an experimentally demonstrated engineering result.
