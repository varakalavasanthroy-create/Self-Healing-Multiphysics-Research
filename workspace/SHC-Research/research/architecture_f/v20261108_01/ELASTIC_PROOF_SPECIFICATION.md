# Frozen elastic proof specification

Execution: architecture_f_20261108_01. Date: 2026-11-08. Exact versions and inputs are
recorded by the execution flow. Original models and historical evidence are preserved.

## Question and scope

Can the corrected single-sphere cubic geometry, conforming three-region mesh,
MATLAB SI calculation and actual Mechanical APDL solver reproduce a homogeneous
uniaxial elastic patch limit? This is a prerequisite verification benchmark, not
a heterogeneous PMMA-shell/liquid-DCPD prediction, proof of RVE representativity,
Workbench Mechanical GUI model, crack-triggered rupture or experimental validation.

The report supplies no executable code/results supporting its claimed MATLAB
tests or 2.708GPa reference. It also uses UF shell properties. Those values are
excluded from this proof. The existing target-specific evidence remains conditional.

## Approved mathematical fixture

- D=180um, t=1.8um, Vf=0.10 are explicitly synthetic verification geometry.
- L=(pi*D^3/(6*Vf))^(1/3)=312.5638247206827um. Outer sphere includes core and shell.
- All three geometrical regions deliberately share E=3.4GPa, nu=.35, the existing
  elastic verification working point. The core is a **fictitious elastic solid in
  a homogeneous limit**, never an adopted DCPD shear modulus or formulation.
- Small strain, intact perfect continuity, no body forces, no damage/contact/cure.
- Outer affine displacements u=(epsilon*x,-nu*epsilon*y,-nu*epsilon*z), epsilon=1e-4.
  These are kinematic uniform boundary conditions, not a heterogeneous periodic solve.
- Hooke law gives sigma=diag(E*epsilon,0,0), Rx=E*epsilon*L^2,
  U=0.5*E*epsilon^2*L^3. The full MATLAB Hooke tensor calculation is independent
  of Python's scalar expected values and FE extraction.

## Geometry and mesh verification before solve

The new deterministic cubed-sphere template is tested before solver use. Identical
canonical vertices are shared; each radial triangular prism has a globally
consistent tetrahedral split. Require positive signed volumes, no orphan nodes,
three positive-volume regions, matching internal faces, a closed outer surface and
cube-volume conservation within2e-12 relative. Capsule surfaces are piecewise
planar approximations; their actual volume fraction and error are reported.
Three levels use angular grids8/12/16 and3/4/6 radial shell layers. These resolve
the shell geometrically; they do not establish fracture-process-zone resolution.

Require finest capsule-volume geometric error<=0.5%, monotonically decreasing
geometry error, and exact cube volume conservation. The0.5% is a declared geometry
verification budget for this smooth idealization, not a manufacturing tolerance.

## Solver and numerical acceptance

Native ANSYS2026R1 Mechanical APDL batch, SOLID285 pure displacement formulation
(KEYOPT(1)=1), two CPU threads,1024MiB initial allocation, existing strict Prefect
heavy-job slot plus OS lock. No new gRPC listener. Existing licensed interfaces
and independently installed software are preserved. Check actual checkout/solver
logs; directory existence alone is not an entitlement check.

The element interpolates affine displacement and constant strain exactly in the
homogeneous limit. Require relative displacement, stress, reaction and energy
errors<=2e-6 (a generous numerical roundoff/solver tolerance budget, not model
discrepancy). Require force balance and actual RST fields; use in-process PyDPF.
Report all three meshes. If error is at roundoff, observed convergence order and
GCI are NOT IDENTIFIABLE; never manufacture an order from a0/0 ratio. No universal
p-window or mesh-size threshold is imported from Gemini.

## Source and evidence gates

Re-validate the existing three full-text source hashes and exact accepted quotations
before MATLAB. They provide mechanism/material context with target transfer
NOT_APPROVED; they do not measure the hypothetical180um capsule or this limiting
case. Sphere volume and homogeneous elasticity are independently derived here.
Source-to-equation/parameter handoffs retain this distinction explicitly.

Official element reference:
https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_SOLID285.html

The heterogeneous liquid-core cubic RVE, CZM, rupture and structural-to-Fluent
handoff remain separately gated. A separate slit transport calculation may be
audited, but it cannot prove finite-capsule release or recovery.
