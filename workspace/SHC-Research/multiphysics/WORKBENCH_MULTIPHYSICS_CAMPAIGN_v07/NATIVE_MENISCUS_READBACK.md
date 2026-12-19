# Native straight-vent meniscus verification

## Equilibrium reference

A03's planar CFD01 geometry has a 20 µm gas vent and a 10 µm crack passage. The two native pressure outlets both specify 0 Pa gauge pressure and gas-only backflow. The stationary walls use 60° contact angle with `σ = 0.032 N/m`. In a straight two-dimensional passage, the wetting liquid pressure is below the adjacent gas pressure by `2σ cos(θ)/H`. MATLAB MCP recovered 1,600 Pa for the vent and 3,200 Pa for the crack passage. Two nominal straight-passage menisci spanning those widths cannot share a uniform liquid pressure with equal outside gas pressures at rest. The reservoir transitions can introduce other shapes or corner pinning. The straight-passage argument establishes why the original checkpoint cannot be treated as a static analytical solution.

The independent test retained both outlets, all wall and physical phase properties, and all 14,981 native A03 cells. It initialized a finite liquid slug within the straight part of the actual vent, with gas on both sides and wall-contact locations at −133 and −102 µm. The two circular arcs each have radius 20 µm. Analytic triangular area integration reproduced the target liquid area per unit depth of 5.475311410351368e−10 m² to floating-point precision. The accepted 15 ns A03 case and data stayed intact. Source hashes, actual phase settings and dimensional references are saved in `FLUENT_STATIC_VENT_MENISCUS`.

## Solver results

| Fixture time | Continuity | Bulk gas-minus-liquid pressure at the two arcs | Peak speed |
| ---: | ---: | ---: | ---: |
| 1.5 ns | 9.45731e−6 | 1552.712 and 1552.558 Pa | 0.02205 m/s |
| 3 ns | 7.94747e−6 | 1546.807 and 1546.513 Pa | 0.04284 m/s |

The two ends passed the 1e−5 continuity criterion and the 5% bulk jump diagnostic. The initial rest condition has zero theoretical speed. The increasing native speed and curvature errors leave full equilibrium unresolved. Across the 57 sampled mixed cells, magnitude curvature RMS error was approximately 285%. The 10 mixed cells within 1.5 µm of either wall contributed 89.82% of its squared error at both saved times. The RMS error in the contact-line-adjacent left and right bins was about 639% and 650%. These bins span the near-wall distance in the existing mesh and do not represent segmented arc-wise quadrature. The approximately 15.6 µs liquid inertia-capillary time based on vent height is far longer than the 3 ns check. Saved CFF setup variables disable additional curvature smoothing and its wall-adhesion setting. A separate setting `vof/surf-tens/smooth/num` is 2, so the CFF record alone cannot establish that all interface smoothing is off.

## Phase transport and residual normalization

The 1.5 ns endpoint had unchanged cell volume fractions and `SV_FLUX`, while the native current mixture `SV_VFLUX` and velocity field were nonzero. Registration of the CFF zone topology and exported face velocities isolates a kinematic volume rate with an outward sign on each outlet face. It is separate from the VOF update's saved mass flux. At 3 ns, liquid volume fractions changed by at most 6.302e−5 in 61 cells. The second endpoint's mixture mass flux on all 23 gas-only outlet faces equals the 1.5 ns mixture `SV_VFLUX` multiplied by the configured gas density, down to the saved values.

| 1.5–3 ns interval, kg/m per unit depth | Liquid | Gas |
| --- | ---: | ---: |
| Cellwise L1 using right-end `SV_FLUX` | 1.801e−23 | 3.235e−23 |
| Cellwise L1 using two-sample trapezoid | 4.724e−14 | 5.966e−17 |
| Signed global closure using right end | 1.405e−23 | −3.138e−23 |

For this measured first-order explicit step, the right-end mass-rate report reproduces the actual cell storage update to numerical roundoff, while trapezoidal treatment of the reported values does not. This empirical timing check cannot establish exact internal VOF transport history or an accumulator supported across settings and cases. The fixture continuity history was scaled by its own persisted first-five maximum of 1.00231568998284e−6, while the original A03 and its V06 continuation trials shared 9.767554455264712e−7. Their A03 denominators and predecessor history were verified identical through iteration 596. The original A03 15 ns status remains the last qualified checkpoint.

## Next control

Reuse the existing CFD01 L2 straight-vent geometry and recompute the same conservative initial fractions for its actual native mesh. Keep the same physical and solver controls, compare both vent arcs, retain the same 1.5 µm wall bands and report pressure jump, curvature, growth of spurious velocity, and matched inventory-to-native-flux closure at the two times. This varies spatial resolution while avoiding another A03 restart. If near-wall error persists under that control, compare a documented contact-angle-aware curvature discretization on the same fixture. Treat the actual vent contraction and moving contact line as further independent tests before any continuation from 15 ns. [Afkhami and Bussmann, contact angle treatment on 2D VOF meshes](https://web.njit.edu/~shahriar/download/AB_IJNMF08.pdf) · [Popinet, balanced pressure and surface tension discretization](https://doi.org/10.1016/j.jcp.2009.04.042)

## Deterministic evidence

`audit_native_meniscus_v07.py` independently reads CFF faces, cell connectivity and continuity histories without launching Fluent. Its reports are `NATIVE_MENISCUS_READBACK_1P5NS.json`, `NATIVE_MENISCUS_READBACK_3NS.json` and `NATIVE_MENISCUS_TRANSPORT_TIMING.json` inside `FLUENT_STATIC_VENT_MENISCUS`. Raw phase flux CSVs, native solution snapshots and native monitor transcripts remain with each execution. `A03_RESIDUAL_SCALING_READBACK.json` records direct CFF residual history checks on the old cases.
