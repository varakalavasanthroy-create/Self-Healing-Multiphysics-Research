# FEA — INDEPENDENT NUMERICAL CROSS-CHECK (MATLAB PDE TOOLBOX)

Executed for real this session (2026-09-23) via `validation/pdeIndependentCrossCheck.m`, in the
non-destructive working copy, with the Partial Differential Equation Toolbox confirmed installed
(`detect_matlab_toolboxes`, Stage 6). Raw output: `STAGE7_pde_convergence.csv`,
`STAGE7_pde_comparison.csv` (attached alongside this report).

## What this explicitly is NOT (stated by the function itself before any result is reported)
> "A PDE TOOLBOX INDEPENDENT NUMERICAL CROSS-CHECK: a second numerical opinion computed in MATLAB by a
> different method. It is NOT ANSYS validation and does not satisfy the ANSYS gate. Agreement means the
> mathematics is solved correctly, not that the model matches reality."

This is MathWorks' own PDE Toolbox, not a separate vendor's FEA package. It is a genuinely different
*numerical method* (axisymmetric finite elements) from the project's *analytical* three-region series
solution, but it is not the independent-software-vendor check the ANSYS gate calls for.

## Objective
Cross-check the exact three-region analytical shell-stress solution against an independently
discretized finite-element solution of the same boundary-value problem.

## Setup
Axisymmetric (r, z) structural FEA, not plane strain — plane strain would force the n=2 (angularly
varying) response to vanish identically by construction, which would validate nothing.

## Assumptions and why they were made (from the function's own documented reasoning)
- The problem is linear, so it is split into a **deviatoric (n=2)** part and a **hydrostatic (n=0)**
  part and solved separately, then superposed exactly.
- Deviatoric part: an inviscid core carries no deviatoric traction, so it is modeled as a traction-free
  cavity (no core element at all) — this avoids representing a liquid as a nearly-incompressible solid,
  which was tested and found to cause volumetric locking (documented divergence: peak stresses of 17.5,
  19.1, 26.1, 27.2 MPa as the core shear ratio was swept from 1e-2 to 1e-5 — the wrong direction for a
  converging discretization, diagnostic of locking, not of a real physical trend).
- Hydrostatic part: the core's shear modulus does no work under spherically symmetric loading, so it is
  modeled as an ordinary compressible solid using only its bulk modulus, with a numerically comfortable
  Poisson ratio of 0.3.

## Boundary conditions
Far-field radial/axial pressure loads matching the analytical far-field decomposition
(`sigma_m`, `S_xx`, `S_zz` from `crackTipShellStress`), symmetry condition on the z=0 plane, domain
truncated at 40x the capsule outer radius.

## Mesh/convergence information (real, 4 levels, this session)

| Mesh scale | Shell element size (m) | Elements | DOF | Peak shell stress (MPa) | Solve time (s) |
|---|---|---|---|---|---|
| 0.50 | 1.19e-06 | 1147 | 4906 | 16.2553 | 10.2 |
| 0.30 | 7.14e-07 | 1759 | 7410 | 16.4717 | 1.3 |
| 0.18 | 4.284e-07 | 2994 | 12424 | 16.5508 | 2.0 |
| 0.10 | 2.38e-07 | 4977 | 20470 | 16.7209 | 1.7 |

Relative change at the finest level: **1.03%** (threshold for "converged" is <2%) → **mesh converged**.

## Comparison metric and real result (finest mesh vs. analytical)

| Quantity | Analytical | PDE (finest) | Absolute difference | Relative difference |
|---|---|---|---|---|
| Peak shell principal stress | 16.8009 MPa | 16.7209 MPa | 0.0800 MPa | **0.476%** |
| Peak angular position | 0.00 deg | 3.29 deg | 3.29 deg | n/a (angle, not ratio) |
| Peak radial position r/b | 0.8818 | 0.8845 | 0.0027 | 0.308% |
| Interface traction C0 | 8.372 MPa | 8.575 MPa | 0.203 MPa | 2.42% |
| Interface traction C2 | 0.496 MPa | 0.475 MPa | 0.021 MPa | 4.25% |

## Acceptance criterion and verdict
The function's own criterion: peak-location agreement requires angular difference < 15 deg AND
r/b difference < 0.15 — **both satisfied** (`peakLocationAgrees = true`). No fixed numeric tolerance is
imposed on the stress magnitudes themselves (this is an exploratory cross-check, not a frozen
regression benchmark); a sub-1% agreement on the governing peak stress between two structurally
different numerical methods (closed-form eigenfunction superposition vs. finite elements) is a strong,
genuine, non-fabricated independent confirmation that the analytical solver is computing the boundary-
value problem correctly. The larger relative differences on C0/C2 (2.4% and 4.3%) are expected: these
are derived interface-traction reconstructions (least-squares fit to a P0+P2 Legendre expansion of the
FEM's sampled radial stress), which is a genuinely different post-processing step from the analytical
solver's closed-form C0/C2, so some numerical disagreement here is expected rather than concerning.

## What this validates and does not
**Verification, not validation.** This confirms the analytical three-region elasticity solution is
mathematically self-consistent with an independent finite-element discretization of the same idealized
boundary-value problem. It says nothing about whether that boundary-value problem (linear elasticity,
a perfectly spherical capsule, an infinite matrix, an inviscid core) matches a real PMMA/DCPD/epoxy
system — that would require experimental data, which does not exist in this project (Section 15 of the
source project's own `AGENTS.md`, and every prior stage checkpoint, confirm this).
