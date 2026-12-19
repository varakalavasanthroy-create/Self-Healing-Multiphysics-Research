# Phase 1: derivation and verification plan for Mode I–II–III extension

Prepared 30 October 2026. **Status: research plan and mathematical specification; no new executable model, MATLAB test result, Mechanical result, or Fluent result is asserted here.** This document implements first-task items D–G in `C:/Users/vasan/OneDrive/文档/Downloads/prompt.md`. The next major phase requires the approval specified in that prompt, Section 18.

The material system remains epoxy matrix / PMMA shell / liquid DCPD core. The original concentric three-region elasticity architecture is retained. Established equations below are distinguished from proposed closures and experiments still required.

## 1. Existing interfaces that the extension must preserve

The following source files were inspected specifically for this specification, in the original model directory `C:/Users/vasan/OneDrive/Desktop/self healinh/matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2`:

| Existing component | Inspected behavior | Required mathematical extension, after approval |
|---|---|---|
| `phase3/williamsCrackField.m` | Mode I Cartesian stresses; plane-strain/plane-stress switch; optional Mode I displacements | Retain as the Mode I regression reference. Add independent signed Mode II and III fields and a full symmetric 3 × 3 stress tensor. |
| `phase3/crackTipStressState.m` | Evaluates Mode I at θ = 0 and a single distance; passes a mean stress and one axisymmetric deviator amplitude | Accept capsule position, crack-front coordinate frame, and signed KI/KII/KIII. Preserve the original specialization. |
| `phase4/threeRegionModeKernels.m` | Four Navier-derived n = 2 radial modes; axisymmetric angular functions | Reuse radial kernels. Rotate full tensor and displacement fields to assemble arbitrary uniform remote loading. |
| `phase4/solveThreeRegionDeviatoric.m` | Liquid-core six-unknown interface solve; far-field amplitude is the axial component S of diag(−S/2,−S/2,S) | Keep liquid and elastic-core options explicit. Add a tensor-loading wrapper, rather than replacing the interface solve. |
| `phase4/threeRegionShellField.m` | Hydrostatic + one axisymmetric deviator; principal-stress peak on radius/polar-angle grid | Extend evaluation to a common three-dimensional shell grid and perform tensor superposition before eigenanalysis or failure integration. |
| `phase4/shellStressCoefficient.m` | Scalar coefficient for the particular Mode I, θ = 0 loading ratio | Keep only for that ratio. A single coefficient cannot represent arbitrary mode mixity, capsule position, and material state. |
| Workspace `04_matlab_core/implementation/crackPlaneStressField.m` | Scalar p = KI/√(2πr), restricted to θ = 0; heuristic validity flags | Retain as a named special case. Its name denotes the crack-plane location; its stress state can be plane strain. Do not treat the flags as proof of K dominance. |

The inventory and core audit are companion Phase 1 deliverables. This document does not claim to independently re-audit every file or paper in the folder.

## 2. Coordinate, sign, and constitutive contract

Use a right-handed local crack frame: x points ahead of the tip, y is the crack-plane normal, and z follows the crack front. The original undeformed crack occupies x < 0, y = 0. Set r = √(x²+y²), θ = atan2(y,x), −π < θ ≤ π. The upper/lower face limits are θ = +π/−π. Tension is positive. Positive KII and KIII mean positive σxy and σyz immediately ahead of the tip:

\[
K_I=\lim_{r\to0}\sqrt{2\pi r}\,\sigma_{yy}(r,0),\quad
K_{II}=\lim_{r\to0}\sqrt{2\pi r}\,\sigma_{xy}(r,0),\quad
K_{III}=\lim_{r\to0}\sqrt{2\pi r}\,\sigma_{yz}(r,0).
\tag{1}
\]

These are signed amplitudes, in Pa√m. Define μ = E/[2(1+ν)] and

\[
\kappa=\begin{cases}3-4\nu&\text{plane strain},\\(3-\nu)/(1+\nu)&\text{generalized plane stress},\end{cases}
\qquad E'=\begin{cases}E/(1-\nu^2)&\text{plane strain},\\E&\text{generalized plane stress}.\end{cases}
\tag{2}
\]

For the in-plane solution, σzz = ν(σxx+σyy) under plane strain; σzz = 0 under generalized plane stress. The full three-dimensional constitutive law is σ = 2με + λ tr(ε)I, λ = 2μν/(1−2ν). A true plane-stress element cannot supply anti-plane displacement. Combining the plane-stress I/II formula with an anti-plane idealization is not a substitute for a three-dimensional thin-plate calculation. Interior points of a sufficiently straight three-dimensional crack front ordinarily use the local plane-strain I/II auxiliary fields; free-surface corner behavior requires separate treatment. [Original Williams crack eigenfield paper](https://authors.library.caltech.edu/records/ty906-me279), [official ANSYS interaction-integral and auxiliary-field documentation](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_frac/frac_parmcalctypes.html).

## 3. Independent fields to establish before coupling

Write c = cos(θ/2), s = sin(θ/2), c3 = cos(3θ/2), s3 = sin(3θ/2), q = 1/√(2πr), and A = √[r/(2π)]/(2μ). All formulas are the leading small-strain, isotropic, traction-free, stationary-crack asymptote; rigid displacements and higher Williams terms are omitted.

### 3.1 Mode I

\[
\sigma_{xx}^{I}=qK_Ic(1-ss_3),\quad
\sigma_{yy}^{I}=qK_Ic(1+ss_3),\quad
\sigma_{xy}^{I}=qK_Ics c_3,
\tag{3}
\]
\[
u_x^{I}=AK_Ic(\kappa-1+2s^2),\qquad
u_y^{I}=AK_Is(\kappa+1-2c^2),\qquad u_z^{I}=0.
\tag{4}
\]

Equation (3) matches the inspected Mode I implementation. The displacement brackets both equal κ−cos θ; that identity is an independent algebraic check of signs. The existing default load must be tested without changing its expected values to conceal an error. [Williams original paper](https://authors.library.caltech.edu/records/ty906-me279).

### 3.2 Mode II

\[
\sigma_{xx}^{II}=-qK_{II}s(2+cc_3),\quad
\sigma_{yy}^{II}=qK_{II}sc c_3,\quad
\sigma_{xy}^{II}=qK_{II}c(1-ss_3),
\tag{5}
\]
\[
u_x^{II}=AK_{II}s(\kappa+1+2c^2),\qquad
u_y^{II}=-AK_{II}c(\kappa-1-2s^2),\qquad u_z^{II}=0.
\tag{6}
\]

The negative sign in uy is essential under convention (1). Derivation route: select the antisymmetric λ = 1/2 Williams Airy eigenfunction, impose zero σθθ and σrθ at θ = ±π, normalize σxy(r,0), differentiate to Cartesian stresses, and integrate the isotropic strain-displacement equations. A final derivative check must recover (5) from (6); an imported formula using the opposite KII convention must be transformed explicitly. [Williams original symmetric/antisymmetric eigenfields](https://authors.library.caltech.edu/records/ty906-me279).

### 3.3 Mode III

Anti-plane equilibrium gives ∇²uz = 0 in the x–y section. Its traction-free half-angle solution, normalized by (1), is

\[
u_z^{III}=\frac{2K_{III}}{\mu}\sqrt{\frac r{2\pi}}\sin\frac\theta2,
\qquad u_x^{III}=u_y^{III}=0,
\tag{7}
\]
\[
\sigma_{xz}^{III}=-qK_{III}\sin\frac\theta2,\qquad
\sigma_{yz}^{III}=qK_{III}\cos\frac\theta2.
\tag{8}
\]

Indeed μ∂xuz and μ∂yuz give (8); σyz vanishes on both crack faces. This mathematical anti-plane benchmark can be checked with a scalar two-dimensional Laplace solver. Standard two-dimensional structural elements, which omit uz, cannot validate it. A finite capsule and a general mixed crack front require three-dimensional structural analysis. [Rice's original anti-plane discussion, including the KIII energy normalization](https://esag.harvard.edu/rice/014.1_Rice_DiscKnaussStressInfiniteStrip_JAM67.pdf).

### 3.4 Full tensor and face jumps

Superpose stress components, then construct

\[
\boldsymbol\sigma=
\begin{bmatrix}
\sigma_{xx}^{I}+\sigma_{xx}^{II}&\sigma_{xy}^{I}+\sigma_{xy}^{II}&\sigma_{xz}^{III}\\
\sigma_{xy}^{I}+\sigma_{xy}^{II}&\sigma_{yy}^{I}+\sigma_{yy}^{II}&\sigma_{yz}^{III}\\
\sigma_{xz}^{III}&\sigma_{yz}^{III}&\sigma_{zz}^{I+II}
\end{bmatrix}.
\tag{9}
\]

At θ = 0 under local plane strain this reduces to

\[
\boldsymbol\sigma(r,0)=q
\begin{bmatrix}K_I&K_{II}&0\\K_{II}&K_I&K_{III}\\0&K_{III}&2\nu K_I\end{bmatrix}.
\tag{10}
\]

Let ℓ = −x > 0 denote distance **behind** the tip on a crack face, distinct from the capsule-to-tip distance ahead of it. Subtract lower-face displacement from upper-face displacement at the same reference point:

\[
\boxed{\begin{aligned}
\Delta u_y&=\frac{K_I(\kappa+1)}\mu\sqrt{\frac\ell{2\pi}}
=\frac{8K_I}{E'}\sqrt{\frac\ell{2\pi}},\\
\Delta u_x&=\frac{8K_{II}}{E'}\sqrt{\frac\ell{2\pi}},\\
\Delta u_z&=\frac{4K_{III}}\mu\sqrt{\frac\ell{2\pi}}.
\end{aligned}}
\tag{11}
\]

The first is the full Mode I opening; the other two are sliding and tearing. Neither is a normal aperture. For KI < 0 the traction-free solution predicts interpenetration and must be replaced by contact. KI ≥ 0 alone does not establish that an entire finite crack is open.

### 3.5 Energy relation, derived using the same normalization

For an infinitesimal straight coplanar advance Δa, the reversible crack-closure work is

\[
G=\lim_{\Delta a\to0}\frac1{2\Delta a}
\int_0^{\Delta a}\!\left[
\sigma_{yy}(x,0)\Delta u_y(\Delta a-x)
+\sigma_{xy}(x,0)\Delta u_x(\Delta a-x)
+\sigma_{yz}(x,0)\Delta u_z(\Delta a-x)\right]dx.
\tag{12}
\]

Use ∫₀^Δa √[(Δa−x)/x] dx = πΔa/2 and (1), (11). Orthogonality of the traction/jump components removes cross terms:

\[
\boxed{G=G_I+G_{II}+G_{III}
=\frac{K_I^2+K_{II}^2}{E'}+\frac{K_{III}^2}{2\mu}.}
\tag{13}
\]

This result assumes homogeneous local linear elasticity, open traction-free faces, and the specified coplanar virtual advance. Frictional dissipation, interfaces, residual/thermal strains, and a twisting front require the corresponding generalized formulation. Use J = ∫Γ[Wnx−(σn)·∂xu]ds only within its applicability; a contour passing through the capsule interface must not be interpreted using a homogeneous crack-tip formula. [Rice original J-integral report](https://esag.harvard.edu/rice/015B_Rice_PathIndepInt_BrownUnivRept67.pdf), [Rice anti-plane relation](https://esag.harvard.edu/rice/014.1_Rice_DiscKnaussStressInfiniteStrip_JAM67.pdf).

## 4. Extend the existing three-region solution by tensor covariance

### 4.1 Uniform remote loading is analytically representable

For a capsule centered at Xc, first evaluate the **undisturbed** crack stress Σ = σcrack(Xc) in the global frame. Decompose

\[
q_h=\tfrac13\operatorname{tr}\Sigma,\qquad
S=\Sigma-q_hI=\sum_{i=1}^{3}s_i n_i\otimes n_i,\qquad \sum_i s_i=0.
\tag{14}
\]

Use a different symbol qh from the LEFM prefactor q. Let D = diag(−1/2,−1/2,1), matching the inspected `solveThreeRegionDeviatoric` amplitude convention. Choose proper rotations Qi with Qiez = ni. Then

\[
S=\sum_i\frac{2s_i}{3}Q_iDQ_i^T,
\qquad Q_iDQ_i^T=\tfrac32 n_i\otimes n_i-\tfrac12I.
\tag{15}
\]

Equation (15) follows directly by expansion and Σsi = 0. It provides a constructive extension using the current axisymmetric radial solution. If σD(ξ;A) is the existing full Cartesian tensor field for remote AD and σH(ξ;qh) the existing hydrostatic field, then at **each common physical shell point** ξ = X−Xc,

\[
\boxed{\sigma_s(\xi;\Sigma)=\sigma_H(\xi;q_h)
+\sum_iQ_i\,\sigma_D\!\left(Q_i^T\xi;\frac{2s_i}{3}\right)Q_i^T.}
\tag{16}
\]

Likewise u = uH + Σi Qi uD(Qiᵀξ;2si/3). Convert each reference solution from spherical components into its Cartesian tensor before rotating it. The reference spherical field has rr, rθ, θθ, φφ components; φφ cannot be discarded. The polar basis at a pole needs a regular analytic limit. Evaluate all rotated responses at the same point, add them, and only then calculate eigenvalues. Summing the three individual maximum principal stresses is mathematically incorrect.

This derivation uses linearity, isotropic constituent laws, concentric spherical boundaries, and rotational covariance of the Navier/interface equations. It preserves both shell radii, both material interfaces, and the pressure-only liquid core. It does **not** assert that an arbitrary crack-containing geometry is axisymmetric. A hydrostatic plus five-dimensional traceless symmetric tensor basis is an equivalent fixed-basis implementation and avoids eigenvector discontinuities when remote eigenvalues repeat. The spectral representation above must give a result independent of the basis chosen inside a repeated eigenspace.

At r = b, retain displacement and traction continuity with epoxy. At r = a, the liquid has σc = −pcI and zero tangential traction; a small-strain core-volume law is Δpc = −KcΔVc/Vc. Hydrostatic core pressure and shell displacement must be solved together. Under the spherical linear decomposition the deviatoric problem has zero incremental liquid pressure, not a fictitious liquid shear modulus. Cavitation, gas, finite deformation, or a breached shell invalidate that decomposition and require a new core boundary-value problem. No nearly incompressible solid surrogate is automatically accepted.

### 4.2 Necessary limits and outputs

The locally uniform approximation has omitted stress-gradient scale

\[
\varepsilon_{\nabla}=\frac{b\|\nabla\sigma_{\rm crack}(X_c)\|}
{\|\sigma_{\rm crack}(X_c)\|},
\tag{17}
\]

with a declared norm and a separate treatment when its denominator is small. For a nonvanishing leading LEFM field this generally scales with b/d, but angular gradients and cancellation matter. At nominal b = 20.14 µm, d = 201.4 µm, b/d = 0.10; this is a length ratio, **not a proven 10% stress error**. The capsule must lie outside the process zone and within the finite-specimen K-dominant region, and its perturbation must not strongly alter the driving crack field. Neither d/b ≥ 2 nor d/crack-length ≤ 0.1 is a universal certificate.

A gradient expansion needs additional spherical harmonics with compatible boundary fields; evaluating the uniform solver independently at points across a single capsule is not an exact nonuniform-loading solution. Close approach, intersection, debonding, or path competition requires an explicit crack–capsule Mechanical model.

For every mode case report σs(ξ), ordered principal stresses, maximum positive tensile stress, τmax = (σ1−σ3)/2, strains, displacement, inner/outer tractions, and candidate failure location/orientation. A principal direction indicates a candidate tensile opening direction, not a proven propagated shell-crack path.

An exact useful benchmark: at θ = 0, equal-amplitude pure Mode II and III remote fields in (10) are rotated versions of pure shear. The isotropic concentric uniform-loading model must predict equal shell peak stress and isotropic volumetric hazard after rotating the complete field. This does not imply equal specimen energy release, crack path, face aperture, or healing.

## 5. Separate shell failure, matrix propagation, and interface debonding

For the PMMA shell, compare measured applicability of Rankine tensile stress, maximum principal strain, maximum shear stress, a flaw-based shell fracture calculation, and the existing tensile stress-volume Weibull model:

\[
H_V=\frac1{V_0}\int_{\Omega_s}
\left(\frac{\langle\sigma_1(\xi)\rangle_+}{\sigma_0}\right)^m dV,
\qquad P_f=1-e^{-H_V}.
\tag{18}
\]

Use full three-dimensional quadrature dV = ρ²sinϑ dρ dϑ dφ for a general mixed field; the existing axisymmetric 2π reduction does not apply to every superposed field. Exact shell volume is 4π(b³−a³)/3. Pure shear already has a positive tensile principal stress; tensile shell fracture is possible under shear-mode loading, but must not be assumed to exhaust PMMA failure mechanisms. A separate shear hazard requires evidence of a distinct calibrated flaw population and dependence assumptions; do not simply add tensile and shear probabilities. Rate, temperature, manufacturing defects, shell thickness, and reference volume must accompany fitted strength parameters.

Matrix crack propagation and shell rupture are different decisions. Assess shell-matrix debonding with a separate traction-separation law. A debonded interface need not breach the shell or create a hydraulic path into its core. A local maximum-stress threshold does not by itself propagate a mesh-independent crack or open a rupture neck.

For a fixed straight coplanar matrix crack, define signed mixities and energy fractions:

\[
\psi_{II}=\operatorname{atan2}(K_{II},K_I),\quad
\psi_{III}=\operatorname{atan2}\!\left(\sqrt{E'/(2\mu)}K_{III},\sqrt{K_I^2+K_{II}^2}\right),
\quad f_i=G_i/G.
\tag{19}
\]

The angles are undefined at their zero-vector origins; fi loses shear signs. Store signed K values as well. An energy-equivalent amplitude is

\[
K_G=\sqrt{E'G}=\sqrt{K_I^2+K_{II}^2+\frac{E'}{2\mu}K_{III}^2}.
\tag{20}
\]

It measures energy, not a universal fracture criterion. Comparing KG with KIc silently assumes a mode-independent critical energy, which is not established for epoxy, PMMA, or a healed interface.

| Candidate | Derivation/calibration to perform | Limit |
|---|---|---|
| Maximum tangential stress (MTS) | In 2D I–II, Kθ(θ) = KI cos³(θ/2) − 3KII sin(θ/2)cos²(θ/2); select the positive maximum, with stationary condition KI sin θ + KII(3cos θ−1) = 0. Compare its critical value with a calibrated tensile kink criterion. | A planar kink criterion. Pure positive KII gives candidate θ ≈ −70.53°; it does not resolve Mode III front twisting. |
| Maximum principal stress/strain | Evaluate complete tensors on a declared finite material/process scale. Compare measured failure thresholds and orientation. | A singular LEFM point stress is not a finite material threshold without that scale. |
| Strain-energy density | Derive W = [σ:σ − ν(tr σ)²/(1+ν)]/(4μ) using the full 3D tensor; assess angular rW and a separately calibrated direction/initiation rule. | Energy density alone does not specify crack surface growth or a universal critical distance. |
| Energy release | For each admissible kink/twist candidate, compute the new-front G and compare with Gc(mode mixity, orientation, history). | Original-plane (13) alone cannot select a three-dimensional path. |
| Mixed-mode CZM | Independently calibrate normal and two tangential stiffnesses/strengths/critical energies, compression/contact, and irreversible damage. | Predetermined cohesive seams constrain possible crack paths; arbitrary growth support must be checked for the installed software/material law. |
| Benzeggagh–Kenane (BK) | Original I–II relation Gc = GIc + (GIIc−GIc)[GII/(GI+GII)]^η. | Derived empirically for glass/epoxy delamination. Replacing GII with GII+GIII assumes equivalent shear resistance and requires evidence; unequal GIIc/GIIIc needs another fitted surface. |

The MTS starting point is the [original Erdogan–Sih paper](https://doi.org/10.1115/1.3656897); the BK system and scope are given in the [original mixed-mode bending study](https://ww3.cad.de/foren/ubb/uploads/emad.sdp/Benzeggagh2.pdf). Neither supplies target PMMA/epoxy cohesive constants.

## 6. Mode-dependent fluid access: aperture is a solved geometry

Define opening gN and relative tangential displacement Δut on matching reference faces. For ideal smooth linear faces, (11) gives gN = Δuy, while Δux and Δuz only change tangential registration. Under pure II or III, gN = 0 at leading order. A ruptured capsule can discharge locally into a cavity, but transport along a zero-aperture crack is not established.

The future mechanical closure should impose contact complementarity

\[
g_N\ge0,\quad p_N\ge0,\quad g_Np_N=0,
\qquad \|t_T\|\le\mu_f p_N
\tag{21}
\]

with sticking/sliding evolution, measured friction, and separate cohesive tractions while bonded. For rough faces, compute the gap from the deformed upper/lower height maps after tangential sliding. Roughness dilation, pre-existing gap, mixed Mode I loading, capsule-induced cavities, or fluid pressure can create connected access. These mechanisms are hypotheses until measured or solved, not a positive-aperture offset inserted for numerical convenience. Geometric separation and effective hydraulic aperture need not coincide in a rough/contacting fracture.

For an open thin slit with in-plane coordinates X = (x,z), a proposed lubrication stage is

\[
\partial_t w+\nabla_\parallel\cdot Q=s_V,\qquad
Q=-\frac{w^3}{12\mu_l(\alpha,T)}
(\nabla_\parallel p-\rho_l g_\parallel)
+w\frac{U_++U_-}{2}.
\tag{22}
\]

Here w is full gap, Q is volume flow per unit width, and moving walls require the Couette contribution and consistent geometry conservation. Equation (22) assumes fully flooded Newtonian pre-gel flow, small gap/slope, and negligible inertia; an advancing partly filled region additionally needs its saturation/front condition. At closed contact, no continuum open-slit flow is inferred from w³. Capillary suction in the simplest broad parallel slit is pg−pl = 2γcosθa/w; a finite-width/curved meniscus, dynamic angle, gas trapping, and a rupture neck change the pressure balance. A finite reservoir must satisfy an independent volume/mass ledger, with trapped liquid and any gas replacing the discharged core volume accounted for.

Start with static aperture fields from approved mechanics/contact cases. Progress to Fluent VOF when interface shape, branching, gas, or inertia invalidates lubrication; VOF does not create a missing aperture. Continuous rupture/topology change is not promised as an automatic Mechanical–Fluent coupling. Nonreacting mass-conservative flow must pass verification before viscosity/cure coupling.

## 7. ROMP and recovery: symbolic hypotheses only

The exact DCPD stereoisomer composition, catalyst generation/ligands, loading and morphology, dissolution, inhibitors, aging, temperature, and contact with epoxy remain required inputs. Early DSC work found catalyst-dependent kinetics and conversion-dependent activation behavior; a 2025 DCPD/G1 study resolves multiple exothermic processes. A single universal cure constant cannot be justified from these observations. [Kessler–White original ROMP kinetics](https://citeseerx.ist.psu.edu/document?doi=fde2508528f1f809096875f4e460598a1f74e0d4&repid=rep1&type=pdf), [Özeroğlu–Özkan 2025 primary study](https://doi.org/10.1021/acsapm.5c00740).

Candidates to investigate, not approved kinetics, are

\[
\dot\alpha=F(\alpha,T,c_{\rm cat,active};\beta),\qquad
k_j(T)=A_j e^{-E_j/(RT)},
\tag{23}
\]
\[
\partial_t c_{\rm cat}+u\cdot\nabla c_{\rm cat}
=\nabla\cdot(D_c\nabla c_{\rm cat})+S_{\rm dissolution}-S_{\rm loss},
\qquad
\rho c_p\frac{DT}{Dt}=\nabla\cdot(k_T\nabla T)+\rho\Delta H\dot\alpha.
\tag{24}
\]

Multistep conversions αj and heat source ΣjρΔHj α̇j may be necessary; heat conversion, network conversion, and catalyst activity must not be conflated. Determine whether a phenomenological fit is sufficient or an initiation/propagation/deactivation model is identifiable. Fit using several dynamic and isothermal DSC conditions at matching catalyst levels; independently measure conversion spectroscopically, induction/dissolution time, oscillatory rheology, gel time, and viscosity before gel. Quantify reaction heat and thermal properties. Post-gel reaction may continue even though a Newtonian liquid-flow description has failed. No epoxy–amine constants, generic Kamal–Sourour fit, or arbitrary viscosity cap is accepted as DCPD evidence.

For healing, distinguish wetted area, supplied volume, conversion, connected bonded area, adhesion, stiffness, and fracture energy. A provisional local cohesive healing hypothesis could have

\[
t_{j,h}^{0}=F_j(\alpha,\text{adhesion},T,\text{history}),\qquad
G_{jc,h}=H_j(\alpha,\text{adhesion},T,\text{history}),\quad j=I,II,III.
\tag{25}
\]

A bonded-area indicator may weight the local traction law; averaging energy over area is a hypothesis requiring a specimen-level comparison. Do not assume equal three-mode critical energies. Report a declared energy-recovery metric, for example ηGj = Gjc,healed/Gjc,virgin, with both protocols and baseline stated. Toughness recovery is √ηG only if the same elastic factor relates both tests; changes in effective modulus require their actual factors. Use independent mode-specific specimens and mixed-mode tests, including friction/contact characterization for shear; identify parasitic opening and front twist in the proposed Mode III experiment.

## 8. Allocation and dependencies for later phases

| Task | Analytical / mathematical work | MATLAB numerical work | Mechanical | Fluent |
|---|---|---|---|---|
| Independent I/II/III fields | Equations (1)–(13), face/energy checks | Field sampling and independent differentiation/energy quadrature | Capsule-free 2D I/II; 3D III and combined benchmarks | Not needed |
| Uniform three-region tensor response | Interface equations, rotation proof (14)–(16) | Reuse kernels, 3D tensor evaluation/quadrature | Independent elastic sphere benchmark under six tensor basis loads | Not needed |
| Near-tip capsule interaction | Bound approximation; define path competition | Position/mode sweep, parameter studies | Explicit 3D crack, capsule, shell/interface damage; contact | Only receives a documented open geometry |
| Release and thin-gap flow | Connectivity, reservoir and lubrication derivation | Finite-volume/ODE front model with ledger | Aperture, neck state and pressure-compliance information | VOF when justified; gas/interface effects |
| DCPD ROMP | Candidate chemistry hypotheses and experiment design | Fit/uncertainty, independent cure integration | Cured-property consequences later | Species/energy/reactive viscosity only after nonreacting checks |
| Fracture recovery | Define cohesive law and mode-specific observables | Calibration and uncertainty | Healed-specimen response against independent experiments | Provides filling/cure fields, not toughness directly |

No program files are added by this plan. Later approved functions should follow the requested mechanics/damage/transport/cure/healing/validation responsibilities without duplicating working functions needlessly. Their contracts must specify SI units, tensor basis, coordinate frame, mode sign, pressure reference, assumptions, invalid regimes, numerical errors, and provenance.

## 9. Prioritized gates and required acceptance evidence

These are proposed evidence gates, not claims that they have passed. Quantitative tolerances must be set before running the relevant study; mesh/time/domain tolerances are engineering targets tied to the observable and expected measurement uncertainty, not literature material constants.

| Order / gate | Required evidence | Blocks if unresolved |
|---|---|---|
| P0: Phase 1 review | Complete inventory, dependency map, issue classification, formulation/evidence review; user approval for the next major phase | All new implementation |
| P1: Foundational corrections | Independently derive exact shell volume, population estimator, pressure-shell equations, opening consistency, Weibull normalization; preserve original baseline | Recomputed healing, uncertainty and optimization |
| P2: Independent fields | Differentiate (4), (6), (7) to recover stresses; equilibrium/traction-free face checks; limits (1); jumps (11); sign reversal and r scaling; crack-closure energy (13) for plane stress/strain | Mixed-mode capsule loading |
| P3: Tensor three-region extension | Existing Mode I recovery; hydrostatic/deviatoric limits; six independent uniform tensor loads; rotation covariance; repeated eigenvalues; interface and liquid-volume residuals; 3D stress-volume quadrature convergence | Mixed-mode rupture/population claims |
| P4: Capsule-free FE verification | Same material/load/coordinates; KI/KII/KIII and J versus analytical reference; displacement/stress errors away from the singularity; contour, mesh, domain and front-length convergence | Crack–capsule interaction interpretation |
| P5: Crack–capsule interaction | Explicit shell and debonding competition; distances/offsets/mixities; contact/energy balance; stress-gradient approximation error quantified against P3 | Hydraulic release probability and aperture export |
| P6: Independent nonreacting transport | Constant slit Washburn limit; variable slit; finite supply and neck; static Laplace pressure; mass ledger; mesh and time refinement; pure-shear closed-face case returns no invented access | Cure-coupled transport |
| P7: ROMP calibration and verification | Matching catalyst/formulation experiments; independent DSC/rheology/gel/spectroscopy prediction; kinetics integration tolerance; thermal/viscosity sensitivity | Quantitative cure and recovery claims |
| P8: Mode-dependent recovery validation | Measured bonded interface properties; I/II/III and mixed-mode specimen predictions; independent held-out measurements with uncertainty | Claims of mechanical healing efficiency |

For seven loading families—I, II, III, I–II, I–III, II–III, I–II–III—preserve signed load histories and evaluate rupture, hydraulic access, filling, cure, and recovery separately. Introduce stochastic positions and Mori–Tanaka effective properties only with clear separation between effective stiffness and local shell stress. Crack-induced directional damage is not represented by a scalar effective modulus; a later anisotropic damage law needs its own thermodynamic statement and calibration.

Mathematical agreement establishes verification; fitted parameters establish calibration; predictions compared with independent physical observations establish experimental validation. A contour image, generated deck, or existing CSV filename cannot replace these evidence levels. The present deliverable stops at the Phase 1 audit/derivation plan.
