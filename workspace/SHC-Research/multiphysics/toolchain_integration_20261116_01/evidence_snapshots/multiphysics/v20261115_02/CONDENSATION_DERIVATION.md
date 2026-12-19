# Uniform-pressure condensation: correction of the resource bottleneck

Execution family v20261115_02,2026-11-16. Source: condensed.py; exact native input and version are retained per basis solve. This changes the numerical formulation of the existing conditional small-strain problem, not the target material calibration or fracture law.

The finest coupled HSFLD242/SOLID187 attempt needed25.117GB estimated in-core equation memory. Its out-of-core factorization reached the900s owned deadline without a completed result. The unknown-outcome attempt and zero-length RST remain evidence. No output from it was admitted.

For a connected elastic matrix/shell with a sealed uniform-pressure cavity, let b be the consistent cavity volume-change vector, V its initial discretized volume, and Kf its bulk modulus. The solid equilibrium equation is Ks*u=fD+b*p. The small-strain volume change is dV=b'*u and the constitutive relation is p=-(Kf/V)*dV. Cavity b has units m², u metres, dV m³ and Kf/V Pa/m³. Pressure is a signed increment; an absolute pressure and vapor-pressure context is still required for physical cavitation assessment.

Compute two native solid-only solutions: uD under the actual external displacements and zero internal pressure, and uP under zero external displacements and a reference cavity pressure P=100000Pa. Linearity gives u=uD+(p/P)*uP. Substitution yields:

    p = -(Kf/V)*(b'*uD) / (1 + (Kf/V)*(b'*uP)/P)

The denominator is dimensionless. For a stable cavity with positive compliance it exceeds one, avoiding a subtractive cancellation. Both native basis result files, their actual convergence logs and hashes are retained. The combined solution is explicitly saved as a derived NPZ with both RST hashes; no combined native HSFLD result file is fabricated.

condensed.py computes solid strain energy independently from quadratic shape-function gradients using a four-point tetrahedral rule, which is exact for the quadratic energy density of straight-sided quadratic tetrahedra. Fluid energy is0.5*Kf*dV²/V. The independent test checks the full quadratic energy routine against an affine analytical strain state and rigid rotation. Reaction work, force balance and the scalar pressure closure are checked separately. Stress centroids are computed from the same gradient field; centroid maximum principal stress is not silently equated with an average of integration-point principal stresses.

The coarse condensed displacement differs from the actual coupled HSFLD242 result by4.0576e-5 in relative L2 norm. Its independent strain-energy/reaction-work difference is3.07e-13. This small difference is retained: the linear volume relation and the native liquid implementation with its nonlinear iteration/tolerances are not claimed to agree identically. The earlier pressure-equivalent solve independently showed a5.81e-6 displacement discrepancy when using the native core pressure directly. None of these checks is experimental validation.

The original coupled solves, new basis solves and their parameter sets remain separate records. The improved method's three-level refinement series uses the same1.5GPa bulk modulus, geometry, material constants, nominal load and quadratic solid formulation. It avoids the globally coupled pressure DOF in the native factorization. A pass on displacement/energy/stress change screens does not validate SIFs, contact, crack propagation or material healing. The previously rejected contour integrals remain rejected.
