# Phase 3 - Fracture and Crack Field

Generated 2026-11-06 13:39:03 UTC by the Self-Healing Microcapsule digital twin.

## Status

CONDITIONAL - Mode-I Williams field implemented for plane strain and plane stress. On the crack plane at nu = 0.35 the corrected decomposition gives sigmaM = 0.900*p and SXX = SYY = +0.100*p, SZZ = -0.200*p; the obsolete SZZ = -0.100*p is absent. Far-field admissibility: AMBER - violated: inside the K-dominant annulus

## Crack-plane state at the capsule

| quantity | value | unit |
|---|---|---|
| p at capsule | 1.18433e+07 | Pa |
| sigmaM/p | 0.9 | - |
| SXX/p | 0.1 | - |
| SYY/p | 0.1 | - |
| SZZ/p | -0.2 | - |
| max principal | 1.18433e+07 | Pa |
| von Mises | 3.55298e+06 | Pa |
| triaxiality | 3 | - |
| plastic zone radius | 1.4713e-06 | m |
| d / plastic radius | 136.886 | - |
| field variation across D | 0.1 | - |

## Asymptotic field admissibility

| condition | satisfied |
|---|---|
| outside the plastic zone | true |
| inside the K-dominant annulus | false |
| uniform far field across the capsule | true |
| geometric guard d/D > 1 | true |

## Admissibility notes

AMBER - violated: inside the K-dominant annulus K-dominance is tested against 2.0 percent of the crack length, a deliberately conservative fraction. Texts place the outer edge of the K-dominant annulus anywhere between 2 and 10 percent of the crack length, so this condition is a DECLARED SENSITIVITY CHOICE, not a sharp physical boundary. At 10 percent the capsule at d = 201.4 um would lie inside the annulus. Yield stress 80 MPa is a DECLARED SENSITIVITY INPUT for the plastic-zone estimate, not a measured property of this epoxy.

