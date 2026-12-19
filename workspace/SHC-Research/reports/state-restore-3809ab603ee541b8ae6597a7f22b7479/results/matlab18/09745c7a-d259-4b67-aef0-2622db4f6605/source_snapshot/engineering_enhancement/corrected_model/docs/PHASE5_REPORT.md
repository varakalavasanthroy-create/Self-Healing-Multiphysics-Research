# Phase 5 - Crack-Capsule Encounter and Rupture

Generated 2026-11-06 13:39:04 UTC by the Self-Healing Microcapsule digital twin.

## Status

CONDITIONAL - Computational framework complete and verified: the encounter estimator matches the exact geometric expectation to 6.75 percent, and the outer traction reconstructs from the three-region field to 4.2e-16 relative. The rupture PREDICTION remains conditional because sigma0 (DG-01) and m (DG-02) are unmeasured. At sigma1 = 16.801 MPa the probability spans [9.687e-12, 0.2383] across the admissible Weibull space. Weibull sensitivity: sigma0 is the 63.2 percent reference-volume stress, not deterministic strength.

## Encounter geometry

| case | offsetOverR | intersects | coreBreached | chordOverR | classification |
|---|---|---|---|---|---|
| full intersection | 0 | true | true | 1 | CENTRED |
| partial | 0.5 | true | true | 0.866025 | PARTIAL |
| shell clip | 0.9 | true | false | 0.43589 | PARTIAL |
| tangent | 1 | false | false | 0 | TANGENT |
| no intersection | 1.2 | false | false | 0 | NO INTERSECTION |

## Encounter probability: exact versus Monte Carlo

| activationOverD | analytic | monteCarlo | relativeError |
|---|---|---|---|
| 0.5 | 2.5175e+09 | 2.6875e+09 | 0.0675273 |
| 1 | 5.035e+09 | 5.2e+09 | 0.0327706 |
| 2.5 | 1.25875e+10 | 1.29875e+10 | 0.0317776 |
| 5 | 2.5175e+10 | 2.5e+10 | 0.00695134 |

## Weibull rupture probability over the admissible space

| sigma0MPa | m_1.5 | m_4.0 | m_8.0 |
|---|---|---|---|
| 40 | 0.238307 | 0.0306441 | 0.000968198 |
| 120 | 0.0510387 | 0.000384166 | 1.4764e-07 |
| 400 | 0.00857116 | 3.11234e-06 | 9.68667e-12 |

## Weibull size effect

| diameter | thickness | stressedVolume | volumeRatio | strengthScale_m1p5 | strengthScale_m8 |
|---|---|---|---|---|---|
| 2e-05 | 1.5e-06 | 1.61635e-15 | 0.1503 | 3.53748 | 1.2673 |
| 4.028e-05 | 2.38e-06 | 1.07541e-14 | 1 | 1 | 1 |
| 8e-05 | 5e-06 | 8.84882e-14 | 8.22829 | 0.245354 | 0.768398 |

## Summary

| quantity | value | unit |
|---|---|---|
| peak shell principal stress | 1.68009e+07 | Pa |
| nominal rupture probability | 0.000384166 | - |
| rupture probability lower bound | 9.68667e-12 | - |
| rupture probability upper bound | 0.238307 | - |
| peak outer normal traction | 8.86786e+06 | Pa |
| peak outer shear traction | 1.11539e+06 | Pa |
| critical distance d/D for sigma0 lower bound | 0.882092 | - |
| crack aperture at front | 5.21298e-06 | m |
| release fraction | 0.539992 | - |
| released volume | 1.26708e-14 | m^3 |

