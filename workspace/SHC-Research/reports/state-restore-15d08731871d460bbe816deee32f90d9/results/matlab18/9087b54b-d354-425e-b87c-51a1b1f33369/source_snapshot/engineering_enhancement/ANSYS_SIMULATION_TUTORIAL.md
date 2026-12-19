# ANSYS Mechanical and Fluent workflow for the microcapsule project

Prepared 30 October 2026 from the actual MATLAB configuration, exported APDL deck, CFD case specification, existing PDE comparison, and the primary ANSYS documentation linked below. This is a setup and verification tutorial. No ANSYS or Fluent calculation was executed for this report. UI wording follows the cited 2025 R1/R2 documentation; confirm availability in your installed release and license.

The recommended sequence is four separate studies: **A, elastic capsule verification; B, crack/interface failure; C, post-rupture capillary filling; D, measured cure and optional deformation coupling**. Advance after the simpler study agrees with its benchmark. A single calculation containing arbitrary crack growth, shell deletion, moving gas-liquid interfaces and cure is a poor first model because a discrepancy cannot be assigned to one mechanism.

## 1. Start with a reproducible case sheet

Use metres, pascals, seconds and kilograms consistently. Geometry tools may display micrometres, but check exported solver dimensions before meshing.

| Quantity | Current MATLAB input | How to treat it |
|---|---:|---|
| Outer radius `b` | 20.14 µm | Geometry working point |
| Inner radius `a` | 17.76 µm | `b - t` |
| Shell thickness `t` | 2.38 µm | Representative literature cross-section; population statistics unmeasured |
| Matrix `E, nu` | 3.40 GPa, 0.35 | Baseline inputs; retain their evidence IDs |
| PMMA shell `E, nu` | 3.12 GPa, 0.37 | Literature-supported quantities with material-transfer limitations |
| Core bulk modulus | 1.50 GPa | Baseline assumption; verify against the actual core |
| Applied `KI` | 0.4213 MPa√m | `0.766 × 0.55 MPa√m` |
| Capsule standoff `d` | 201.4 µm | `5D`; pre-existing crack geometry |
| Liquid `mu, gamma, theta` | 0.008 Pa·s, 0.032 N/m, 25° | Unmeasured sensitivity working point, not calibrated DCPD properties |
| Crack profile | `w(x)=k sqrt(x)` | `k=3.6769553e-4 m^(1/2)` |
| Fluid start `x0` | 201 µm | Slightly different from mechanical `d`; keep this distinction explicit |
| Aperture at `x0` | 5.21298 µm | Full gap, not half gap |
| Out-of-plane depth `B` | 40.28 µm | Assumed spreading width, not a measured crack depth |
| Available full core volume | 2.3465e-14 m³ | Before release efficiency, losses or trapped residual liquid |

Source: the sibling MATLAB project's `config/ProjectConfig.m` and `CFD/transport_case.json`. Strength, Weibull modulus, shell fracture energy, interface fracture energy, viscosity, advancing angle and cure kinetics need measurements appropriate to this material/chemistry. Do not fill a missing shell fracture energy using the matrix fracture toughness or copy a water contact angle into the healing-agent material.

## 2. Correct the existing APDL export before using it

The exported `ANSYS/self_healing_capsule.inp` is an incomplete setup, despite its readiness label. Inspection identifies these specific problems:

1. Three `MP` material definitions occur, but there is no `MAT`/`AATT` assignment of core, shell and matrix areas before `AMESH`. Defining a material does not assign it to the intended body.
2. `SFA,ALL,1,PRES,-p_far` supplies blanket pressure loading. It does not reproduce the required anisotropic far-field tensor or its tangential traction component.
3. `DL,ALL,,SYMM` is not restricted to the axis and equator. Symmetry conditions must be applied to explicitly selected symmetry boundaries only.
4. Four `ESIZE` settings before one `AMESH` produce one mesh using the final setting, not four independently solved meshes. Moreover, scaling by the outer radius does not directly guarantee adequate elements through the 2.38 µm shell.
5. The postprocessor only comments on the intended CSV; it does not actually write the required results.
6. The liquid surrogate uses `nu=0.4999` with a small shear modulus. Its liquid-limit and locking behaviour require verification; it is not automatically equivalent to an inviscid pressure-supporting core.
7. `ansysInterface.m` sets `feaValidated=true` when a results file exists. Presence alone does not establish correct columns, matching configuration, solver provenance, convergence, or agreement.

Preserve the old deck as a historical artifact. Create a new case and require a valid manifest plus numerical checks before changing its status. The already executed PDE comparison provides a useful target for an identical elastic boundary-value problem: analytical peak 16.8009 MPa versus PDE 16.7209 MPa. That agreement is a verification benchmark, not experimental proof. See [the existing PDE report](../07_multiphysics_validation/FEA_PDE_TOOLBOX_CROSSCHECK.md).

## 3. Study A: elastic capsule verification in Mechanical

### A1. Build an axisymmetric geometry

1. In Workbench, create a **Static Structural** system. Open **Engineering Data** and define separate isotropic linear-elastic matrix and shell materials.
2. In SpaceClaim or DesignModeler, draw the right-upper quarter of three concentric circles in a meridional plane: core `0<r<a`, shell `a<r<b`, matrix `b<r<Rdom`. The resulting areas are quarter-disks/annuli; revolution produces the spherical geometry.
3. Use the solver's axis convention. For PLANE183, the global Y-axis is the symmetry axis and geometry lies at positive X. Interpret X as `r` and Y as the axis coordinate `z`.
4. Use shared topology at interfaces that are **perfectly bonded in the analytical benchmark**. Assign and visually verify each body's material. Create named selections for `Axis`, `Equator`, `OuterArc`, `Shell`, `Matrix`, and each interface.
5. Start with `Rdom=40b`. Independently repeat at `20b` and `80b`; these are proposed domain-study values, not universal constants.

PLANE183 supports axisymmetric quadratic displacement interpolation and a mixed displacement-pressure option. Its documentation also lists product restrictions; do not assume fracture-parameter or element-death capabilities exist in every license. [ANSYS PLANE183 reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v251/en/ans_elem/Hlp_E_PLANE183.html).

**This axisymmetric problem is a locally uniform remote-stress surrogate. A real planar crack approaching a capsule is not an axisymmetric geometry.** Use Study B for that interaction.

### A2. Match the far-field tensor

Ahead of the Mode-I crack tip, the current plane-strain model supplies

\[
p=\frac{K_I}{\sqrt{2\pi d}}\simeq11.84\;\mathrm{MPa},\qquad
\boldsymbol\sigma^\infty=\operatorname{diag}(p,p,2\nu_m p).
\]

Choose the axisymmetric axis along the third principal direction. The outer-boundary load is the vector

\[
\mathbf t=\boldsymbol\sigma^\infty\mathbf n,\quad
t_r=p\sin\phi,\quad t_z=2\nu_m p\cos\phi,
\]

where `phi` is measured from the axis. It generally contains both normal and tangential traction. Uniform normal pressure is a different physical experiment.

An easier first implementation in a GUI is **affine far-field displacement** on `OuterArc`:

\[
u_r=\epsilon_r r,\quad u_z=\epsilon_z z,\qquad
\epsilon_r=\frac{p-\nu_m(p+2\nu_m p)}{E_m},\quad
\epsilon_z=\frac{2\nu_m p-\nu_m(2p)}{E_m}=0.
\]

This uses the matrix far-field strain, not MATLAB's capsule stress result. Its finite-domain error should decrease in the domain study. Choose traction or displacement loading; do not prescribe both on the same degrees of freedom. Apply `u_r=0` on the axis and `u_z=0` on the equator. Do not constrain all body edges as symmetry.

### A3. Represent the liquid core carefully

A liquid supports hydrostatic pressure but no static shear. For a linear benchmark, reproduce the existing PDE decomposition:

- Solve the deviatoric loading with a traction-free core cavity, representing zero liquid deviatoric traction.
- Solve hydrostatic loading with the measured/assumed core bulk response. A hydrostatic-only solid surrogate can use a comfortable Poisson ratio and `E=3K(1-2nu)` because spherical uniform dilation creates no deviatoric strain in the core.
- Add the two **stress tensors at matching coordinates**, then calculate principal stresses. Do not add separately calculated peak principal stresses.

This superposition applies only to linear elasticity. Alternatively use an appropriate fluid-pressure/volume formulation and verify it against a closed spherical-cavity benchmark. If using a nearly incompressible solid approximation, conduct a shear-modulus limit study and use an appropriate mixed formulation; locking can produce inaccurate or non-convergent results. [ANSYS mixed u-P discussion](https://ansyshelp.ansys.com/public/views/secured/corp/v252/en/ans_elem/Hlp_E_continuumelems.html).

### A4. Mesh, solve and inspect

1. Prefer a mapped, graded mesh with quadratic solid elements for this intact elastic model. Start with 4–6 elements through the shell and refine to 8–12; this is a starting study, not a guarantee.
2. Refine near the inner shell surface and expected angular stress maximum. Smooth the transition to the coarse remote matrix.
3. Solve small-deformation linear elasticity with **Large Deflection Off**, matching MATLAB. Reaction-force balance and interface traction continuity should be checked before any failure model is added.
4. Export unaveraged/integration-point stresses as well as displayed nodally averaged results. Record how peak stress was extracted.
5. For at least three meshes, record element count, shell peak first principal stress, peak location, interface radial/shear tractions, and displacement.
6. Repeat the domain study separately. Do not compensate a wrong load or material assignment by changing the domain size until the answer resembles MATLAB.

A proposed working acceptance target is <2% change in the non-singular shell peak between the two finest meshes and <2% change in the domain study, followed by comparison to the same analytical problem. Tighten tolerances for the final uncertainty budget. There is no universal requirement that every interface coefficient agree to the same percentage as the peak stress.

## 4. Study B: actual crack interaction and shell opening

### B1. Add a real crack in 3D

1. Duplicate the verified elastic input set into a new Static Structural or appropriate transient structural system. A transient structural calculation also needs measured solid densities; the liquid density is not a substitute for shell density.
2. Model a finite specimen with a planar crack, a capsule at the stated standoff/offset, and an explicitly defined interface. Use the real test specimen geometry when available.
3. First remove the capsule and verify the specimen's `KI`, displacement or compliance against the appropriate fracture benchmark. Remote stress is not interchangeable with `KI` without a geometry factor.
4. Reintroduce the capsule. Sweep crack offset and standoff. For sufficiently large standoff, compare with Study A; near the capsule, differences quantify the local-uniform-field approximation.
5. Monitor tensile principal stress, the shell's stored/available fracture energy, and interface traction. A maximum-stress contour indicates an initiation criterion; it does not physically open the shell.

### B2. Choose the failure mechanism explicitly

For a first controlled fracture calculation, split the shell along a proposed fracture plane and insert a cohesive seam there. Assign shell-cohesive strength and fracture energy from shell tests. This constrains the crack path and must be documented. A second cohesive surface between shell and matrix represents **debonding**, a competing failure mechanism; it is not shell rupture. A fully bonded interface cannot answer a question about interface separation.

In Mechanical's documented contact-debonding workflow, define the potential separating **Contact Region**, add cohesive properties in **Engineering Data**, then insert **Fracture → Contact Debonding** and select that contact and material. The documented supported contact types/formulations must be respected. [Mechanical contact-debonding application](https://ansyshelp.ansys.com/public/Views/Secured/corp/v251/en/wb_sim/ds_contact_debond_apply.html).

Define the chosen bilinear law from its own supported parameterization: peak normal/shear tractions, separation distances or fracture energies, and a supported mixed-mode interaction law. Check units: traction in Pa, separation in m, energy per interface area in J/m², penalty stiffness in Pa/m when expressed as traction/separation. Do not assume every ANSYS cohesive option uses the same mixed-mode rule or that a material named “PMMA” automatically includes brittle cracking. [ANSYS cohesive material law](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_mat/cozonemats.html).

For an unconstrained shell crack path, investigate the fracture methods actually supported by your release, element type, material law and license. Do not assume an XFEM, remeshing, or element-deletion option is automatically available in a standard Workbench material. Validate a simple notched specimen first. Contact/interface elements have their own interpolation requirements; quadratic intact-solid advice does not automatically apply to every cohesive discretization. [Interface element guidance](https://ansyshelp.ansys.com/public/Views/Secured/corp/v251/en/ans_frac/strmodintdelam.html).

### B3. Resolve damage and establish objectivity

1. Estimate the cohesive process-zone scale `lcz ~ E' Gc/Tmax²`; the coefficient depends on the law and geometry. Resolve it with several elements, then refine further.
2. Enable automatic substepping with small load increments near damage initiation. Use Large Deflection only when the actual kinematics require it; document that change from the linear benchmark.
3. Review force convergence, reactions, cohesive dissipation, strain energy and any artificial stabilization energy. Reduce artificial damping/regularization and repeat; stabilization must not supply the apparent fracture resistance.
4. Compare initiation load, crack-opening history and energy versus mesh. A point stress at an ideal sharp crack tip is singular and is not a convergent failure metric.
5. Export rupture opening area, residual shell fragments/obstruction and crack aperture. Mechanical pseudo-time from a static load ramp is not a measured release-time history.

Do not transplant concrete fracture or interface parameters into PMMA/epoxy. Recent XFEM work highlights that microcapsule/crack geometry and clustering affect SIFs, and that crack-path response requires more than a single isolated-shell stress multiplier. Use its methodology as a comparison, not its material constants. [Song et al., 2024 study](https://www.sciencedirect.com/science/article/abs/pii/S2352012424006222).

## 5. Study C: post-rupture filling in Fluent

### C1. Begin with a planar-slot benchmark

Create a **Fluid Flow (Fluent)** system and first simulate a straight 2D planar slot of full gap `w`, with a gas-liquid meniscus and known reservoir pressure. This geometry corresponds to the parallel-plate lubrication equation. Do not select 2D axisymmetric: it creates a tube/annulus with a different resistance and curvature.

Next replace the straight slot with the current `w(x)=k sqrt(x)` channel, extending from `x0` past the expected reservoir-limited front. The half-gap walls are `y=±w(x)/2`. A long empty 5 mm domain is unnecessary for the first 100 µm filling comparison.

For a physical release case, include the capsule interior, the actual rupture opening and a path for gas replacement, shell collapse or specified reservoir compliance. A pressure inlet continuously supplying liquid is an infinite reservoir. It cannot reproduce depletion of a 2.3465e-14 m³ capsule merely by renaming the inlet.

### C2. Choose VOF and materials

Use transient, pressure-based, double-precision **VOF** for the connected liquid region and gas separated by a resolved meniscus. Use **Laminar** initially and check the resulting Reynolds number. Eulerian-Eulerian dispersed-phase modeling is generally a different description: it requires interphase closures and is not the first choice for tracking this single crack-filling interface. [Fluent VOF setup](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/flu_ug/flu_ug_sec_mphase_using_steps_vof.html).

Define liquid density and viscosity for the actual agent and temperature. Define gas properties and a consistent pressure reference. If the gas is sealed and compressed, its compressibility/backpressure must be modeled; an incompressible trapped gas in a rigid closed domain will prevent displacement. For a vented crack, use a gas-connected pressure outlet and specify gas, rather than liquid, for appropriate backflow conditions.

Enable surface tension and wall adhesion. Use measured advancing/receding wetting data for liquid against the fractured matrix/shell, and verify which phase the specified contact angle is measured through. A static sessile-drop angle may not represent an advancing meniscus. Fluent provides CSF/CSS surface-force treatments and wall-contact-angle treatment; compare parasitic currents in a stationary benchmark before selecting a formulation. [Fluent surface tension and adhesion](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/flu_th/flu_th_vof_surf_tens.html).

A 2025 VOF study found improved capillary predictions with dynamic contact angle, but its validation involved water in much wider concrete cracks. It supports testing dynamic wetting; it does not calibrate DCPD in micron-scale epoxy cracks. [Yip et al., 2025](https://link.springer.com/article/10.1007/s41024-025-00663-z).

### C3. Mesh and initialization

1. Prefer structured quadrilateral cells in 2D and swept hexahedra in 3D near the meniscus. Begin with 8–12 cells across the gap; refine to 16–24 and beyond as needed.
2. Resolve the rupture throat and interface curvature, not just the reservoir body. Avoid abrupt size jumps or severely skewed cells at the neck.
3. Patch initial liquid volume fraction to one inside the reservoir and finite initially wetted region; patch zero in gas. Save the initial liquid-volume integral.
4. Use a finite resolved initial meniscus/prewet length. The ideal zero-filled-length lubrication singularity is not a resolvable initial condition. Include the initial wetted volume in both CFD and MATLAB ledgers.
5. Check a stationary droplet/meniscus case for correct pressure jump and small spurious speed before allowing filling.

### C4. Solver and time-step study

For an iterative transient pressure-based calculation, PISO is a documented starting choice. Begin with robust spatial schemes if needed, then assess higher-order time/momentum discretization for the final comparison. Choose the volume-fraction interface scheme compatible with your explicit/implicit VOF option; do not copy a scheme name that is unavailable for the selected formulation. [Fluent transient calculation guide](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/flu_ug/flu_ug_sec_solve_calc_time.html).

Estimate the advective and capillary time scales,

\[
\Delta t_{adv}\sim C\frac{h_{min}}{U_{interface}},\qquad
\Delta t_\sigma\sim C_\sigma\sqrt{\frac{(\rho_l+\rho_g)h_{min}^3}{\gamma}}.
\]

Coefficients are method-dependent. These are estimates, not universal Fluent limits. Explicit VOF/surface-force treatment can require very small steps; implicit volume-fraction treatment does not automatically remove all capillary accuracy/stability restrictions. Check the release's multiphase-specific/adaptive physics constraints. At `hmin≈0.5 µm`, the capillary scale for the present working point is about `6e-8 s`, illustrating why an arbitrary millisecond step would be unsuitable for resolving the interface.

Start with an interface Courant number below approximately 0.25 for an explicit-VOF trial, then demonstrate temporal convergence using `dt`, `dt/2`, `dt/4`. Select iterations per time step so monitored flow and mass balance converge. Residuals around `1e-5` can be an initial stopping target, but low residuals alone do not establish accurate capillary filling. Report actual schemes, time-step distribution and iteration counts.

### C5. Compare the same physical problem

1. **Static Laplace test:** a spherical 3D drop has `Δp=2gamma/R`; a circular 2D cylindrical interface has `Δp=gamma/R`. Do not compare the two curvature geometries interchangeably.
2. **Straight-slot filling:** under vented, Newtonian, no-gravity assumptions and after the inertial startup, verify `L²-L0²=gamma*w*cos(theta)*t/(3mu)` for full gap `w`.
3. **Tapered slot:** compare front coordinate and transported volume with the distributed-resistance MATLAB model using identical `x0`, aperture, initial volume and reference pressures.
4. **Finite reservoir:** compare the liquid-volume integral and depletion event. Once volume is exhausted, adding more time must not create more liquid.
5. **Mass residual:** evaluate `(M0+Min-Mout-Mstored)/Mref` from independently integrated solver quantities. Use actual initial/injected liquid mass as `Mref`, not a numerical constant of one kilogram or cubic metre.

For 3D no-slip sidewalls, depth matters. Here `B/w0≈7.73`; the rectangular-duct mobility correction is already about 8% at the inlet. Either compare the planar model with 2D CFD or include finite-width resistance in MATLAB. For slowly varying rectangular sections with `w≤B`,

\[
f_{rect}=1-\frac{192w}{\pi^5B}\sum_{n=1,3,5,\ldots}\frac{\tanh(n\pi B/(2w))}{n^5},\qquad
R_h=\int\frac{12\mu}{Bw^3 f_{rect}}dx.
\]

Do not tune contact angle to hide a geometry/resistance mismatch.

## 6. Study D: add measured cure or one-way mechanics

For a first mechanics/flow link, export aperture profiles at selected load states, generate a separate static Fluent geometry for each, and compare post-rupture filling. This is one-way coupling. It avoids claiming that a continuously tearing shell can be transferred automatically into a moving VOF mesh.

For an actual prescribed aperture history `w(x,t)`, use a verified mesh-motion/interpolation method and enforce geometric conservation; the lubrication model must also include the aperture-volume source term. For two-way coupling, establish which surface motions, forces and multiphase options your System Coupling version supports using a small supported tutorial first. Topology changes, element deletion and opening a new fluid passage require an explicit strategy.

Add cure only after fitting the actual agent's kinetics/rheology. An epoxy-amine kinetic model is not automatically a DCPD/Grubbs ROMP model. First fit isothermal and non-isothermal data, then implement conversion, viscosity and temperature coupling through supported scalar/UDF mechanisms and verify them in a zero-dimensional or uniform-temperature case. Gelled material should not remain an arbitrarily mobile Newtonian liquid. Volume filled is an upper bound on a possible healed region; recovered stiffness/fracture energy needs a separate calibrated constitutive law.

## 7. Proposed acceptance table and handover files

These are proposed starting engineering criteria, to be agreed and tightened for the final study—not constants taken from literature.

| Check | Initial criterion |
|---|---|
| Elastic shell mesh/domain sensitivity | <2% change in chosen non-singular response |
| Interface traction continuity/reaction equilibrium | Quantify and reduce with refinement |
| Fluent front/time mesh and time-step studies | <2% change over final refinements |
| Finite-reservoir liquid-mass ledger | <1% normalized imbalance; target lower for benchmark cases |
| Stationary meniscus | Correct Laplace jump; spurious speed negligible relative to later front speed |
| Fracture study | Stable initiation load/energy versus mesh and regularization |
| Physical validation | Independent measured loads, rupture openings, wetting/front histories and recovered properties |

Keep `case_manifest.json` with geometry/material versions, evidence IDs, solver version, mesh controls, load/pressure references and model assumptions. Export:

- Structural: `load_fraction,KI_Pa_sqrt_m,mesh_id,sigma1_shell_Pa,peak_position,opening_m,cohesive_energy_J`.
- Flow: `time_s,front_position_m,liquid_volume_m3,reservoir_volume_m3,inlet_mass_kg,outlet_mass_kg,pressure_jump_Pa`.
- Cure when modeled: `time_s,temperature_K,conversion,viscosity_Pa_s,gelled_flag`.

Interpolate common quantities onto a common coordinate/time basis before calculating errors. Report absolute and normalized error, parameter uncertainty and measurement uncertainty separately. Matching ANSYS/Fluent to MATLAB verifies solution methods for the stated assumptions; comparing against experiments tests whether those assumptions describe the physical system.

## 8. Troubleshooting order

| Symptom | First checks |
|---|---|
| All bodies show almost identical constitutive behaviour | Actual material assignments and body IDs |
| Elastic shell stress far from MATLAB | Tensor boundary condition, coordinates, symmetry selection, core formulation |
| Stress increases without convergence as core shear tends to zero | Locking/ill-conditioning and fluid-limit representation |
| Debond occurs instead of capsule opening | Competing interface strength/energy; do not rename debonding as rupture |
| VOF does not enter a wetting crack | Angle convention, gas venting/compressibility, initial interface, sign of pressure reference |
| Meniscus oscillates strongly | Static-drop spurious currents, curvature mesh, time step, dynamic angle and inertial startup |
| Liquid volume keeps increasing after capsule empties | Infinite inlet or phase/backflow boundary condition |
| Filled distance disagrees but mass is conserved | Gap versus half-gap, sidewalls, initial wetted volume, aperture integral and trapped gas |
| Cure appears to produce high mechanical recovery automatically | Missing calibrated conversion-to-bond/property relation |

