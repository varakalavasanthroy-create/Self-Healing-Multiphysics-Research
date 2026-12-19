# Phase 8 - Complete Digital Twin

Generated 2026-11-06 13:39:13 UTC by the Self-Healing Microcapsule digital twin.

## Status

CONDITIONAL - End-to-end pipeline executes in one call and reproduces every standalone module to 0.0e+00 relative. Mass is conserved to 0.0e+00 and all stage probabilities are admissible. CONDITIONAL because the chain inherits the unmeasured Weibull parameters and fluid properties, and because the coverage figure is a volume-filling UPPER BOUND: cure conversion is BLOCKED for lack of kinetics evidence, so filled is not healed. 4 stage dependencies are documented rather than assumed away.

## Digital twin output

| quantity | value | unit |
|---|---|---|
| crack-plane stress p | 1.18433e+07 | Pa |
| peak shell principal stress | 1.68009e+07 | Pa |
| nominal rupture probability | 0.000384166 | - |
| release fraction | 0.539992 | - |
| released volume | 0 | m^3 |
| fill length | 0 | m |
| fill length over D | 0 | - |
| transport time | 0 | s |
| coverage fraction | 0 | - |

## Success chain stages

| stage | probability |
|---|---|
| encounter | 0.104 |
| ruptureGivenEncounter | 0.00757084 |
| releaseGivenRupture | 0.539992 |
| transportGivenRelease | 1 |
| healingGivenDelivery | 0 |

## Declared stage dependencies

- The exact chain rule uses probabilities conditioned on all earlier events.
- Conditioning only on the immediately previous stage requires an explicit Markov/history assumption.
- Release fractions and filling ratios are not automatically event probabilities.
- Dependence alone does not determine the direction of error in a product of marginal probabilities.

