# Why the current contact-pressure trace has edge layers

Execution v20261116_06C3; 2026-11-16 Asia/Calcutta. Software: ENVIRONMENT.json. Native sources, units, material/BC and mesh provenance: NATIVE_EXPORT_MANIFEST.json and native_exports/*.json. Baseline hashes: BASELINE_SOURCE_MANIFEST.json. Predeclared limits: DIAGNOSTIC_PLAN.json.

## Conditional continuum reference, derived from the actual input

Every external boundary node was checked against the actual native deck. All three translations are prescribed there with u=(0,-epsilon*y,0), epsilon=0.001. All solid elements have homogeneous material1 and global ESYS0. E=3.4GPa,nu=0.35,NLGEOM OFF; no additional body/surface/nodal load is present. These are existing benchmark assumptions, not new target-material measurements.

For isotropic small-strain elasticity, sigma=2*mu*strain+lambda*tr(strain)*I. The uniform strain has e_yy=-epsilon and other components zero. Thus

`p_* = -sigma_yy = E(1-nu)/[(1+nu)(1-2nu)] * epsilon = 5,456,790.12345679 Pa`.

This field has zero divergence, zero tangential traction on the planar crack, zero normal gap and positive compressive pressure. It satisfies frictionless contact complementarity and all imposed affine outer displacements, including the intact ligament/front continuity. Positive-definite elasticity and the prescribed boundary remove rigid modes. It is an admissible bounded solution of this homogeneous stationary compressive patch problem. No physical pressure singularity is required by this fixture. This conclusion is not generalized to shear,opening,heterogeneous capsules,partial contact or crack growth.

The full rectangular contact area is2e-6m2, so the conditional continuum plane-traction resultant is10.9135802469N. That is a reference contact-patch resultant, not the net external reaction of the whole compressed body. Reference strain energy uses the actual faceted native mesh volume, not an ideal cylinder volume: U_*=0.5*M*epsilon^2*V_mesh, M=E(1-nu)/[(1+nu)(1-2nu)].

## Actual discrete normal-trace operator

Let B evaluate the four Gauss-point normal closures from free paired-face nodal gap DOFs. Shared global front nodes and both-prescribed normal DOFs have zero relative gap and are eliminated. W contains the actual positive quadrature areas. Native K=1.36000004096e17Pa/m is spatially constant for all four saved configurations. Native p-K*PENE is below7.15e-8 relative, and native p/K plus reconstructed gap is below2.67e-18m. Thus the saved response is penalty dominated to record precision.

Up to small bulk compliance and stored precision effects, free-DOF equilibrium against uniform compression requires

`B^T W p ~= B^T W p_*`, with `p = K B delta`.

Consequently the independently predicted pressure is

`p_h = K B (B^T W K B)^(-1) B^T W p_*`.

For constant K this is the weighted L2 projection of the constant traction into the **zero-perimeter gap-trace space**. The pressure representation inherits the essential zero gap trace, although the physical continuum compressive traction need not vanish there. K cancels from the projected shape. Arbitrarily increasing stiffness does not enrich this trace space. The code scales K only to solve the small reduced matrix numerically; it does not alter the native K or any physical input.

The fine patch has1152 pressure samples but only253 independent normal-gap columns. Rank253 leaves899 pressure components invisible to the free-DOF force test B^T W. The difference p_*-p_h has weak-force residual1.28e-16 relative, yet changes the one-sided integral by0.774988N. This explains how nearly affine solid fields and apparently good global energy coexist with biased/nonuniform contact output. These are reduced contact-trace matrix properties; full native system conditioning is not computed.

## Independent tensor derivation and refinement

On this Cartesian QUAD4 patch the mass projection separates into x and z. For each1D mesh, assemble M_ij=int N_i*N_j ds and b_i=int N_i ds; solve the interior system with q at both endpoints zero. For uniform h:

`q_(i-1) + 4*q_i + q_(i+1) = 6`, `q_0=q_N=0`.

Its closed form is `q_i=1-[r^i+r^(N-i)]/[1+r^N]`, `r=-2+sqrt(3)`. The2D predicted field is `p_* q_x q_z`. An independent tridiagonal implementation matches the assembled actual-mesh operator to1.24e-15 relative, including the nonuniform cosine z mesh. The raw native pressures are predicted without fitting a pressure maximum,force total,material constant or reference value from the pressure data.

At a refined first interior corner,h_f=h_c/2,the fine pressure tends to p_*q_1^2 while the coarse first-cell interpolant tends to one quarter of that value. The mesh-pair whole-patch relative essential maximum therefore tends to0.75. The layer width shrinks but its amplitude persists. The derived sequence is not a series of native ANSYS solves.

A fixed161-point grid can eventually miss that layer: the reduced1024->2048 axial-cell pair reports1.50452% sampled Linf while its true whole-patch mesh-pair maximum remains75%. This is a demonstrated sampling failure in the reduced model, not new native convergence. The existing frozen161-grid failures remain unchanged. Mesh-aware extrema and conserved physical integrals are additional diagnostics, not a replacement criterion or a reason to lower the original5% requirements.

## Nonunique pressure families are not an approved correction

A separate candidate adds the weak-null component of native solid stress to native contact pressure, preserving B^T W p while changing constrained reaction allocation and the one-sided contact integral. It is explicitly DERIVED, nonunique, and **not conservative to the original total pressure integral**. It cannot replace the frozen observable or authorize Gate6A. This demonstration shows why free-force agreement or a smooth recovered plot alone is insufficient.

The element/algorithm definitions are checked against [ANSYS261 CONTA174](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_CONTA174.html). The trace/rank analysis above is an independent derivation supported by actual saved fields. It is not a claim about identical internal native multiplier domains or undocumented solver internals.
