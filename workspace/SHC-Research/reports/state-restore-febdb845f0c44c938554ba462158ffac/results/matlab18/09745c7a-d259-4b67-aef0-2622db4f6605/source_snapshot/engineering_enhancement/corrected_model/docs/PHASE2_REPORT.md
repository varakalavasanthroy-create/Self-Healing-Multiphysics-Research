# Phase 2 - Geometry

Generated 2026-11-06 13:39:03 UTC by the Self-Healing Microcapsule digital twin.

## Status

GREEN - Capsule, crack and RVE geometry constructed and checked. t/R = 0.1182 (thin shell). Local taper at the front is 0.0130, so the parallel-plate curvature assumption holds; the global taper is 0.7995, which is why a uniform-aperture Lucas-Washburn description is rejected. RSA placed 64 of 64 capsules at volume fraction 0.0342.

## Geometry summary

| quantity | value | unit |
|---|---|---|
| capsule diameter | 4.028e-05 | m |
| outer radius | 2.014e-05 | m |
| core radius | 1.776e-05 | m |
| shell thickness | 2.38e-06 | m |
| thickness ratio t/R | 0.118173 | - |
| core volume | 2.34648e-14 | m^3 |
| shell volume | 1.07541e-14 | m^3 |
| core volume fraction | 0.685726 | - |
| Weibull stressed volume | 1.07541e-14 | m^3 |
| aperture at front start | 5.21298e-06 | m |
| aperture at mouth | 2.6e-05 | m |
| local taper at front | 0.0129676 | - |
| global taper | 0.799501 | - |
| open crack volume | 3.4628e-12 | m^3 |
| RVE edge | 0.0004 | m |
| capsules placed | 64 | - |
| capsule volume fraction | 0.034219 | - |

## Crack-capsule intersection cases

| case | offsetOverR | intersects | chordOverR | exposedArea | classification |
|---|---|---|---|---|---|
| centred | 0 | true | 1 | 1.27429e-09 | CENTRED |
| partial | 0.5 | true | 0.866025 | 9.55719e-10 | PARTIAL |
| tangent | 1 | false | 0 | 0 | TANGENT |
| beyond | 1.2 | false | 0 | 0 | NO INTERSECTION |

