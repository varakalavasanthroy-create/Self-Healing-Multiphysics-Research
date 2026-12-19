# Pressure identifiability in the saved cylinder

Stage 6C5 · final native result at TIME 1 · 45 paired sites

| Pair class | Sites | Matrix observation | Saved solver pressure |
| --- | ---: | --- | --- |
| Independent duplicated pairs | 21 | One native multiplier equation and two nonzero normal entries per column | About 5.456790 MPa |
| Duplicated pairs with both normal displacements prescribed | 19 | No free coefficient and no native multiplier equation | 0.02201043436400596 Pa |
| Shared crack-front node | 5 | Opposite incidence terms cancel on the same node | Exactly 0 Pa |

All 21 retained incidence rows involve disjoint free pairs and have singular value √2 in the unweighted closure operator. The 24 absent rows have zero coefficients in its free columns. Its transpose therefore has a 24-dimensional pressure nullspace on the full candidate set. Changing the pressure at a fixed duplicate moves an equal and opposite force between its two support-reaction entries. Applying the conditional affine pressure on the 19 fixed pairs would shift the support vector by 1.00884 N in Euclidean norm, with zero change to free equilibrium. At a shared node a paired perturbation cancels even in the unreduced vector. The imposed affine stress field can therefore coexist with different pressure and reaction allocations.

For the 19 fixed duplicates, subtracting the independently assembled bulk force from the saved support reaction on each side and differencing the opposing terms recovers the solver allocation to within 9.33×10⁻⁹ Pa. This calculation explicitly uses the solver's support reactions. The 19 rows remain status 2 and give the same small positive pressure at every saved result set. The five shared rows are status 1 at the final set with zero recorded pressure. These statuses show why equation absence is insufficient to decide whether the faces are physically open. The overconstraint guidance permits internal penalty handling. Positive native contact stiffness fields and the equation pattern are consistent with this mechanism. The available logs do not identify the internal branch for every omitted row or the exact origin of the repeated small pressure. The product of the saved stiffness and current signed penetration does not reproduce this value. [MAPDL 2026 R1 Contact Technology Guide, Lagrange multipliers and overconstraint handling](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_ctec/Hlp_ctec_realkey.html)

The complete map retains coordinates, both node IDs, prescribed and free axes, native element IDs, statuses, raw pressure, and pressure reconstructed from available equations. The unsmoothed pressure integral for this final pure-Lagrange diagnostic is 7.16203685 N, including the near-zero boundary values. The 10.91358025 N affine section-traction integral assumes uniform traction assigned to the whole 2 mm² plane. [Paired sites](NATIVE_MULTIPLIER_EQUATION_MAP.csv) · [Reaction allocation](NATIVE_BOUNDARY_REACTION_ALLOCATION.csv) · [Native pressure samples](ORIGINAL_CONTACT_RAW_SAMPLES.json)

## Finite-matrix stability

Each saved HBMAT matrix, RHS, ASCII equation ordering, and FULL/RST identity was verified. RSA records store one symmetric triangle. For pure LM, the retained multiplier block is zero and the normalized pressure coupling has full column rank over the retained coordinates. With $L$ the benchmark length and $E$ in native stress units, the displacement block is scaled by $EL$, and the pressure coupling by $\alpha L^2$ with $\alpha$ the verified multiplier conversion. The cylinder permits a direct dimensionless Schur complement over 21 pressure coefficients. Before contact, the disconnected flat blocks permit three upper-body rigid motions, namely normal translation and rocking about two axes. The flat Schur diagnostics project to pressure changes carrying zero generalized load on these three modes. The independent checks retain their small directional stiffness and projected balance residuals.

| Saved system | Equations | Active multipliers | Scaled tangent condition | Scaled pressure Schur condition | Prior finite trace-dual minimum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Augmented Lagrange N4 | 719 | 0 | 2.9512×10⁸ | — | — |
| Pure Lagrange N4 | 744 | 25 | 8.4702×10³ | 4.6044 | 1.43094 |
| Pure Lagrange N8 | 4,368 | 81 | 5.8677×10⁴ | 6.3671 | 1.43277 |
| Pure Lagrange N12 | 13,176 | 169 | 1.8402×10⁵ | 10.1310 | 1.43311 |
| Original cylinder | 1,605 | 21 | 414.73 | 3.4498 | — |

The Schur solve residuals are under 6×10⁻¹⁵. The flat finite trace-dual minimum is nearly constant in the prior H¹ and discrete surface H⁻¹ᐟ² norms while the tangent and Euclidean pressure Schur conditions worsen. These observations characterize finite saved systems. General mixed-space inf-sup stability is conditional because basis identity away from the constant-pressure state and a mesh-uniform estimate are missing. The cylinder's low reduced condition number provides no information about the pressure nullspace on omitted pairs. [Brezzi, 1974](https://www.numdam.org/item/M2AN_1974__8_2_129_0/) · [Complete numerical diagnostics](FINITE_SYSTEM_STABILITY_ANALYSIS.csv)
