# A computational framework for microcapsule based self healing polymer composites
## Elastic stress verification, fracture benchmarks and preliminary capillary transport

Professor review draft in preparation. Author and affiliation details have not yet been verified. Numerical evidence classes: A, independently verified calculations; B, historical traceable solver records; C, preliminary observations; D, unexecuted proposals; E, unavailable experimental validation.

## 1 Introduction and objectives

Microcapsule-based healing requires a sequence of mechanically and chemically distinct events. A crack must encounter a capsule, transfer enough traction to rupture its shell or activate a suitable release path, receive a sufficient liquid supply, and permit the healing chemistry to develop a load-bearing connection. Success at one stage cannot establish success at the next. In particular, liquid entry into a prescribed opening is evidence about transport under that opening condition; it does not establish mechanically triggered rupture or recovered toughness.

This study assembles the project's analytical MATLAB models, historical structural benchmarks and native Fluent flow records into an evidence-based computational framework. Its immediate objectives are to establish the scope of each model, quantify available numerical agreement, examine unresolved transport sensitivity, and identify the conditions required for a defensible mechanical-to-fluid transfer. The resulting contribution is a transparent verification architecture and a set of conditional numerical findings. A validated prediction of self-healing efficiency is outside the demonstrated scope.

## 2 Evidence and computational architecture

The Stage 1 execution record stage1_20261115_01 reports 240 registered candidate cases. These comprise twelve legacy composite configurations, five path definitions and four nominal loading modes. They are planned cases, not completed simulations. That increment reports eight new MATLAB verification tests, five pre-existing capillary tests and 86 portable regression tests. Two optimizer-dependent tests were excluded. No new production Mechanical or Fluent cases were completed in that increment, and experimental validation remains pending.

The models are independent or partially coupled. The available historical Fluent geometry contains a prescribed opening. No demonstrated field mapping transfers the deformed crack surfaces of a production capsule-fracture calculation into those Fluent runs. A software contract that rejects invalid aperture files is a useful admission control, but it is not an executed geometry-transfer algorithm or a fluid–structure interaction solution.

The twelve G01–G12 identifiers are configurations rather than twelve unique capsule shapes. G01–G04 use spheres with differing crack or mode labels; G05/G06 use prolate capsules; G07 is oblate; G08 is irregular; G09 contains three spheres; G10 contains three prolates; G11 is a mixed cluster/network; G12 prepares prescribed-open CFD geometry. Spherical formulas apply only to the applicable concentric spherical problem. Subtracting semiaxes to generate a nonspherical inner surface does not generally produce constant true-normal shell thickness.

## 3 Mathematical models

### 3.1 Concentric core–shell–matrix elasticity

In each elastic solid region, equilibrium without body forces is div σ = 0, strain is ε = (grad u + grad uᵀ)/2, and isotropic stress is σ = 2Gε + λ tr(ε)I. Here u is displacement, σ is Cauchy stress, G is shear modulus and λ is the first Lamé constant. These linear relations require small strains and a specified material state. A liquid core must not be assigned an arbitrary shear stiffness and subsequently interpreted as a validated liquid model.

For the historical spherical benchmark, the remote axisymmetric load is decomposed into hydrostatic and deviatoric contributions. The corresponding angular dependence uses Legendre harmonics P₀ and P₂. Interface displacement compatibility and traction equilibrium determine the region coefficients, with liquid-core shear traction treated consistently with the assumed inviscid constitutive response. The historical PDE cross-check separately solves the n = 0 and n = 2 contributions and superposes them. Its deviatoric core is represented by a traction-free cavity, while the hydrostatic contribution uses the core bulk response. This avoids interpreting numerical locking in a nearly incompressible solid approximation as a physical stress trend.

The PDE model truncates the matrix at forty capsule outer radii and uses an axisymmetric structural discretization. This is a comparison between different numerical methods within MATLAB, not an independent ANSYS result or an experimental test. Peak stress, peak position and fitted interface-traction harmonics must be compared separately because they have different discretization and sampling sensitivities.

### 3.2 Fracture quantities

Under linear elastic fracture mechanics, the leading crack-tip field is parameterized by stress-intensity factors K_I, K_II and K_III. For an isotropic material, the energy-release rate is G = (K_I² + K_II²)/E′ + K_III²/(2μ), where E′ is E for plane stress or E/(1−ν²) for plane strain, μ is shear modulus and ν is Poisson's ratio. Applicability requires a valid elastic crack-tip field and the appropriate local constraint. Capsule-free leading-field benchmarks can verify extraction procedures but cannot establish the rupture strength of an embedded shell or its interface.

### 3.3 Slit transport and finite supply

For a wide, rigid slit of aperture h and width w, the viscous resistance of a liquid-filled length x is 12μx/(wh³). With constant driving pressure Δp and a positive neck resistance R_n, integration of Q = wh dx/dt gives Δp t = 6μx²/h² + whR_n x. Each term has units Pa s. The solution is bounded by the domain length and the finite-supply limit V₀/(wh), where V₀ is initial available liquid volume. Terminal supply or domain saturation imposes zero further advancing flux in this idealized benchmark.

For a saturated network, edge conductance is wh³/(12μL). Nodal pressure continuity and flux conservation produce a weighted graph Laplacian system. Stage 1 tests check series/parallel conductance, internal residuals and equality between viscous dissipation and boundary power. This solves a saturated hydraulic graph; it does not yet compute advancing two-phase menisci at branch junctions. Contact-line dynamics, inertia, gas displacement, evolving aperture and curing can invalidate a simple constant-pressure Washburn interpretation.

## 4 Results and discussion

### 4.1 Historical spherical elasticity verification

The preserved Stage 7 comparison CSV records an analytical peak shell principal stress of 16.8008718 MPa and a finest-grid PDE value of 16.7209115 MPa. Their absolute difference is 0.0799603 MPa, or approximately 0.476% relative to the analytical peak. These values are traceable historical records (class B), not newly rerun results. Figure 5 plots the four recorded discretizations: 4906, 7410, 12424 and 20470 degrees of freedom. Their peak stresses are 16.2553, 16.4717, 16.5508 and 16.7209 MPa.

The finest successive change is about 1.03%, satisfying the historical report's chosen 2% screen. However, the sequence of successive changes is not monotonically decreasing. Passing that screen alone does not establish an asymptotic convergence rate or a rigorous extrapolation uncertainty. Peak angular positions also differ: the analytical record gives 0° and the finest PDE sample approximately 3.29°. Interface-traction harmonics show larger relative discrepancies, about 2.42% and 4.25%. The result supports agreement for a specified spherical boundary-value problem while retaining post-processing and discretization qualifications.

### 4.2 Historical structural benchmarks

The preserved STRUCTURAL_EXECUTION.json identifies executed conditional capsule-free leading-field benchmarks for Modes I, II and III and several mixed-mode combinations. The record includes element counts, signed stress-intensity comparisons, J-integral comparisons, contour spread, displacement errors and warning counts. Figure 7 plots recorded pure-mode benchmark errors rather than inventing target capsule-fracture results. Native result association and mesh-quality warnings require case-specific review before promoting these records to independently verified present calculations.

### 4.3 Preliminary finite-capsule Fluent transport

The CFD01_L0_A07 historical diagnostic records 1200 physical steps to 30 μs. Initial liquid inventory is 2.874008575 nL. At the final state, capsule, crack and other opening/vent reporting regions contain 2.869692809, 0.002064382 and 0.002251384 nL respectively. The recorded crack filling is 0.877248%, with volume-equivalent occupied length 1.755427 μm. A saved-cell threshold measure gives a different maximum advance of 3.061635 μm. These definitions are not interchangeable.

The maximum reported global liquid mass residual is 1.23290741 × 10⁻¹², while the original spatial-resolution screen fails. Thus, conservation is excellent within the reported numerical inventory but transport accuracy is not established. Approximately 99.85% of the initial liquid remains in the core; exhaustion of the finite reservoir does not explain the limited release in this run. All quoted three-dimensional-equivalent volumes use a fixed 117.6 μm reporting depth for an actual two-dimensional solution. Fixed walls and prescribed openings preclude interpreting this result as mechanically predicted shell rupture.

## 5 Verification, limitations and conclusions in preparation

The completed manuscript will distinguish mathematical consistency, code tests, mesh and timestep sensitivity, iterative solver convergence, benchmark agreement and experimental validation. Current evidence supports a spherical elasticity comparison, conditional crack-tip benchmarks, verified idealized hydraulic kernels and native preliminary flow histories. It does not yet support completed execution of the 240-case production campaign, validated rupture-driven coupling, calibrated curing or recovered mechanical properties. Literature metadata, complete source-level parameter tracing, matched-time CFD comparisons and final claim-by-claim review remain in progress.
