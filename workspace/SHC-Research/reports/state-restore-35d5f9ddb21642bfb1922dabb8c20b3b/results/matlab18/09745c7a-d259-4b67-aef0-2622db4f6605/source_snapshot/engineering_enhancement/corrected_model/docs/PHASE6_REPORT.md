# Phase 6 - Release and Finite-Reservoir Transport

Generated 2026-11-06 13:39:05 UTC by the Self-Healing Microcapsule digital twin.

## Status

CONDITIONAL - Transport model verified: mass conserved to 1.4e-28, grid convergence against the closed form reaches 1.3e-14, quadrature order 2.002. The reservoir cutoff fires and a non-binding reservoir becomes time-limited instead, confirming that the EXTENT is reservoir-limited while the RATE is capillary-driven and viscous-resisted (Da = 3.46e-07). The result is CONDITIONAL because viscosity (DG-14), surface tension (DG-12) and contact angle (DG-13) are all unmeasured, so these numbers are a working point inside a sensitivity band, not a prediction.

## Mandatory regression benchmarks

| quantity | observed | expected | unit | relativeError | tolerance | passed |
|---|---|---|---|---|---|---|
| fill length | 100.153 | 100.153 | um | 2.99027e-06 | 0.0005 | true |
| fill length over D | 2.48641 | 2.486 | - | 0.000165979 | 0.0005 | true |
| partial release fill over D | 1.40359 | 1.404 | - | 0.000288841 | 0.0005 | true |
| Reynolds | 0.0459254 | 0.0459 | - | 0.000554228 | 0.005 | true |
| Bond | 1.22281e-05 | 1.22e-05 | - | 0.00230615 | 0.005 | true |
| capillary | 0.0146884 | 0.0147 | - | 0.000786771 | 0.005 | true |
| Damkohler | 3.45694e-07 | 3.46e-07 | - | 0.000883661 | 0.005 | true |

## Grid convergence against the closed form

| steps | numericTime | exactTime | relativeError |
|---|---|---|---|
| 125 | 0.737435 | 0.737435 | 1.18521e-10 |
| 250 | 0.737435 | 0.737435 | 7.41529e-12 |
| 500 | 0.737435 | 0.737435 | 4.64302e-13 |
| 1000 | 0.737435 | 0.737435 | 3.11643e-14 |
| 2000 | 0.737435 | 0.737435 | 1.32486e-14 |

## Young-Laplace applicability

| location | apertureValue | bond | localTaper | pressure | verdict |
|---|---|---|---|---|---|
| at capsule | 5.21298e-06 | 8.16149e-06 | 0.0129676 | 12566.8 | GREEN - parallel-plate Young-Laplace applicable |
| at mouth | 2.6e-05 | 0.000203022 | 0.0026 | 3670.92 | GREEN - parallel-plate Young-Laplace applicable |

## Transport sensitivity

| parameterName | factor | transportTime | fillOverD | relativeFillChange |
|---|---|---|---|---|
| fluidViscosity | 0.5 | 0.000852309 | 2.48641 | 0 |
| fluidViscosity | 1 | 0.00170462 | 2.48641 | 0 |
| fluidViscosity | 2 | 0.00340924 | 2.48641 | 0 |
| fluidSurfaceTension | 0.5 | 0.00340924 | 2.48641 | 0 |
| fluidSurfaceTension | 1 | 0.00170462 | 2.48641 | 0 |
| fluidSurfaceTension | 2 | 0.000852309 | 2.48641 | 0 |
| crackApertureScale | 0.5 | 0.0122198 | 4.60876 | 0.853578 |
| crackApertureScale | 1 | 0.00170462 | 2.48641 | 0 |
| crackApertureScale | 2 | 0.000228114 | 1.3052 | -0.475068 |
| coreVolume | 0.5 | 0.000456227 | 1.3052 | -0.475068 |
| coreVolume | 1 | 0.00170462 | 2.48641 | 0 |
| coreVolume | 2 | 0.00610989 | 4.60876 | 0.853578 |
| contactAngleDeg | 5 | 0.00155081 | 2.48641 | 0 |
| contactAngleDeg | 25 | 0.00170462 | 2.48641 | 0 |
| contactAngleDeg | 45 | 0.00218483 | 2.48641 | 0 |
| contactAngleDeg | 70 | 0.00451701 | 2.48641 | 0 |
| contactAngleDeg | 85 | 0.0177258 | 2.48641 | 0 |

## Summary

| quantity | value | unit |
|---|---|---|
| released volume | 2.34648e-14 | m^3 |
| remaining volume | -2.52435e-29 | m^3 |
| mass residual | 1.41995e-28 | m^3 |
| fill length | 0.000100153 | m |
| transport time | 0.00170462 | s |
| front speed | 0.0587537 | m/s |
| flow rate at front | 7.34339e-12 | m^3/s |
| capillary pressure at front | 9090.21 | Pa |
| stop reason | NOT AVAILABLE | RESERVOIR_EXHAUSTED |

