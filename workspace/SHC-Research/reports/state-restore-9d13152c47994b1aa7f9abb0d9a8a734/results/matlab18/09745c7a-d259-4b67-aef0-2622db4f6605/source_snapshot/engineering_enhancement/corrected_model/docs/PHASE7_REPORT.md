# Phase 7 - Multicapsule Population and Robustness

Generated 2026-11-06 13:39:12 UTC by the Self-Healing Microcapsule digital twin.

## Status

CONDITIONAL - Population and spatial statistics verified: marginals and correlation recovered, Poisson g(r) = 0.9931, hard-core exclusion respected, and the joint chain drives every stage through its component model rather than a shared proxy. Convergence is demonstrated to N = 20000; a full N = 1e6 run remains available as a local high-resolution reproducibility run. CONDITIONAL because the thickness spread and the diameter-thickness correlation are user-supplied sensitivity inputs (DG-15), and the distribution shape is a tier-E assumption whose 99.9th percentile spans 17.8 percent across admissible families.

## Population status

p(D): PARAMETRIC lognormal - EV-E03 gives mean and sd only, no shape measured. p(t|D): EV-B05 is N = 1, so the thickness CV and the correlation are USER-SUPPLIED SENSITIVITY INPUTS. NEITHER IS CALIBRATED.

## Monte Carlo convergence

| sampleCount | meanDiameter | ci95HalfWidth | p95Diameter | sampleCorrelation | relativeChange |
|---|---|---|---|---|---|
| 100 | 3.93346e-05 | 1.51927e-06 | 5.14168e-05 | 0.584806 | NOT AVAILABLE |
| 1000 | 3.99048e-05 | 5.75016e-07 | 5.67434e-05 | 0.555157 | 0.0144947 |
| 10000 | 4.01559e-05 | 1.9365e-07 | 5.82984e-05 | 0.577957 | 0.00629257 |
| 20000 | 4.01716e-05 | 1.38001e-07 | 5.81636e-05 | 0.582026 | 0.000390243 |

## Distribution shape sensitivity

| family | mean | p95 | p99 | p999 | negativeFraction |
|---|---|---|---|---|---|
| normal | 4.02805e-05 | 5.68125e-05 | 6.35918e-05 | 7.12866e-05 | 2e-05 |
| lognormal | 4.02782e-05 | 5.85898e-05 | 6.92994e-05 | 8.39669e-05 | 0 |
| gamma | 4.02855e-05 | 5.81147e-05 | 6.72016e-05 | 7.89656e-05 | 0 |

## Correlation sensitivity

| requested | recovered | meanDiameter | p95Diameter | p95Thickness | meanThicknessRatio |
|---|---|---|---|---|---|
| 0 | -0.00130678 | 4.02108e-05 | 5.83865e-05 | 3.69811e-06 | 0.125821 |
| 0.3 | 0.290181 | 4.02108e-05 | 5.83865e-05 | 3.69323e-06 | 0.123054 |
| 0.6 | 0.588921 | 4.02108e-05 | 5.83865e-05 | 3.68928e-06 | 0.120335 |
| 0.9 | 0.895398 | 4.02108e-05 | 5.83865e-05 | 3.68406e-06 | 0.11766 |

## Spatial statistics

| pattern | pointCount | meanDistance | minDistance |
|---|---|---|---|
| Poisson | 600 | 2.58146e-05 | 3.40131e-06 |
| hard core | 193 | 6.27584e-05 | 6.0424e-05 |

## Summary

| quantity | value | unit |
|---|---|---|
| sampled diameter mean | 4.03204e-05 | m |
| sampled diameter CV | 0.250598 | - |
| sampled correlation | 0.590673 | - |
| 95 percent CI half-width on the mean | 1.40037e-07 | m |
| capsule volume fraction | 0.0408396 | - |
| Poisson mean g(r) | 0.993079 | - |
| hard-core capsules placed | 193 | - |
| encounter probability | 0.104 | - |
| core breach probability | 0.0902 | - |
| rupture probability given encounter | 0.00757084 | - |
| mean release fraction | 0.537336 | - |
| mean fill length over D | 1.72145 | - |
| healing coverage fraction | 0.000362134 | - |

