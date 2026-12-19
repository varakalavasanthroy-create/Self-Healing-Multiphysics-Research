# Phase 1 — audit of the original MATLAB mechanics and healing chain

Audit date: 30 October 2026. This document is a source review and derivation plan, not an implementation release or a new validation claim. Original MATLAB files have not been edited. Production source root, denoted `P/` below, is:

`C:/Users/vasan/OneDrive/Desktop/self healinh/matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2/`

## 1. Source scope and evidence discipline

There are 128 original `.m` files outside generated `slprj`/cache content. This reviewer fully read the 115 files outside `simulink/` and `phase9/`, including the complete 29-case test-suite source. The root reviewer owns the 10 Simulink sources; the document reviewer owns the 3 Phase 9 figure/animation/runner sources. See `CORE_SOURCE_COVERAGE.csv` for file-level allocation, size and SHA256. A full source reading is not a claim that every possible path has been executed or proved correct. `AGENTS.md` was inspected for instructions and project identity, but its very large, repeated/corrupted historical body is not used as authoritative evidence of current correctness.

The workspace `04_matlab_core/` add-on and `05_integration/` reports preserve the original external project. Stage 4 added a documented Mode I stress helper and regression checks, rather than replacing the three-region solver. Its delivery-versus-diameter discrepancy was explicitly left open. The separate `engineering_enhancement/matlab/` examples are additive prototypes; their verified examples are not patches already installed in production. Root's supplemental audit covers these sources and the original Simulink code.

No original MATLAB suite, ANSYS job, Fluent job or experiment was run by this reviewer in this phase. Existing test logs and the earlier 11-test example verification remain historical evidence with their original scope. Source-level problems below mean that an old GREEN status cannot certify the complete extended framework.

## 2. Reconstructed architecture and dependency map

```mermaid
flowchart TD
  CFG[ProjectConfig: physical primitives and derived geometry] --> MAT[Phase 1: material records and state gate]
  CFG --> GEO[Phase 2: capsule, crack, RVE geometry]
  CFG --> W[Phase 3: Mode I Williams field at capsule centre]
  W --> H[Phase 4: hydrostatic n=0, 4x4 system]
  W --> D[Phase 4: axisymmetric deviator n=2, 6x6 liquid / 8x8 elastic system]
  H --> F[Stress tensor reconstruction on shell grid]
  D --> F
  F --> FAIL[Phase 5: maximum tensile stress, Weibull bands]
  GEO --> ENC[Encounter and core-breach geometry]
  FAIL --> MC[Phase 7: joint Monte Carlo chain]
  ENC --> MC
  GEO --> REL[Aperture-dependent empirical release]
  REL --> TR[Phase 6: finite-reservoir tapered-slit transport]
  TR --> COV[Phase 8: filling upper bound]
  MC --> COV
  CFG --> QOI[Phase 10: separate single-capsule QoI]
  QOI --> UQ[Morris / Sobol / design exploration]
  F --> TEST[Tests, limits, residuals and regression]
  TR --> TEST
  TEST --> GATE[Verification gate reports]
  GATE --> EXP[ANSYS / CFD / experiments: separate evidence required]
```

| Layer | Existing functions | Equations and controlling inputs | What it actually supplies |
|---|---|---|---|
| Entry/config | `setupProject`, `projectPaths`, `runAllPhases`, `ProjectConfig` | Primitive material/geometry/fluid inputs; derived `KI`, radii and volumes | Sequential P0–P10 execution; not a crack-growth solver |
| Evidence | P0 database, parameter/evidence/assumption/uncertainty registers | Explicit A–F evidence tiers; unknown values separated from sensitivity intervals | Traceability mechanism; individual source descriptions still need correction |
| Materials | `getMaterialProperties`, `validateMaterial`, `fluidPropertyStatus`, `dcpdPhysicalState` | Isotropic elastic identities; core bulk modulus; physical-state gate | Reference-temperature elasticity and provisional fluid inputs |
| Geometry | `capsuleGeometry`, `crackGeometry`, `intersectionGeometry`, `geometry2D/3D` | Spherical radii, exact core/shell volumes, `w=k*sqrt(x)`, intersection band, RSA | Prescribed geometry and separately generated point patterns |
| Crack field | `williamsCrackField`, `crackTipStressState`, `finiteFieldValidity` | Leading Mode I LEFM stresses/displacements; centre-field uniformity assumption | Prescribed stationary crack-tip loading; no crack deflection/branching evolution |
| Inclusion | `threeRegionModeKernels`, `solveThreeRegionHydrostatic/Deviatoric`, `threeRegionStressField`, `threeRegionShellField` | Navier elasticity; interface traction/displacement continuity; zero liquid-core deviatoric traction | Axisymmetric full shell stresses, peak location, core pressure and residuals |
| Stress reduction | `shellStressCoefficient` | `sigma1max=C(h/b)*p`; interpolation of exact solver evaluations | Fast Mode I on-axis coefficient for fixed materials/loading ratio |
| Failure/release | `principalStressFailure`, `weibullFailure`, `weibullSizeEffect`, `ruptureProbability`, `releaseFraction` | Rankine-type threshold; scalar Weibull; assumed evacuation law | Conditional failure/release sensitivity; no propagated fracture or evolving hole |
| Transport | `TransportModel`, `youngLaplaceGate`, `dimensionlessGroups` | Distributed slit resistance; fixed tapered aperture; constant viscosity; finite supply | Reservoir-limited extent and analytical arrival time for the assumed geometry |
| Population | `CapsulePopulation`, `monteCarloHealingChain`, RSA/spatial-statistics helpers | Correlated lognormal diameter/thickness; uniform normal offsets; random failure | Joint event samples; spatial diagnostics are not yet coupled into the healing chain |
| Recovery | `healingCoverage`, `successChain`, `runSelfHealingDigitalTwin` | Filling-volume ratio and illustrative stage product | Explicitly labelled filling upper bound; no ROMP or recovered mechanical resistance |
| UQ/design | `uncertaintyQuantityOfInterest`, `uncertaintyQuantification`, `morrisScreening`, `sobolIndices`, design functions | Separate single-capsule map and assumed parameter intervals | Conditional rankings requiring repairs described below |
| Verification/export | `runAllTests`, limit/residual/grid checks, ODE/PDE cross-check, `ansysInterface`, `cfdInterface` | Algebraic limits, frozen regressions, numerical comparisons; exported cases | Several useful verification layers; file existence and contour similarity do not validate physics |

`runAllPhases.m:35–43` stops when its test table reports failures. `runAllPhases.m:121–128` blocks phase statuses `BLOCKED` and `RED`; `CONDITIONAL` and other statuses can continue. P9/P10 have separate handling. This is reasonable for exploratory calculations only when the final claim remains conditional and missing mandatory evidence cannot become GREEN.

## 3. Exact existing three-region formulation

Use tensile-positive stress and compressive-positive core pressure. Let `s` be distance from the capsule centre; it differs from crack-tip distance `r`. The default geometry is `b=20.14 um`, `a=17.76 um`, `h=2.38 um`. Default matrix properties are `E=3.40 GPa`, `nu=.35`; shell `E=3.12 GPa`, `nu=.37`; assumed liquid bulk modulus `Kc=1.5 GPa`. `KI=.766*.55e6=421300 Pa sqrt(m)` and centre standoff `d=5D=201.4 um`.

On the Mode I symmetry line, the source correctly supplies

\[
p={K_I\over\sqrt{2\pi d}},\quad
\boldsymbol\sigma^\infty=p\,\mathrm{diag}(1,1,2\nu_m),\quad
\sigma_H={(2+2\nu_m)p\over3},\quad
S_{zz}={(4\nu_m-2)p\over3}.
\]

At `nu=.35`, `sigmaH=.9p`, `Sxx=Syy=.1p`, `Szz=-.2p`. The old `-.1p` error is already corrected in production (`P/phase3/crackTipStressState.m:41–46`); do not reintroduce it.

For hydrostatic loading (`P/phase4/solveThreeRegionHydrostatic.m:31–56`),

\[
u_s=A_s s+B_s/s^2,\quad
u_m={\sigma_H\over3K_m}s+D_m/s^2,\quad
u_c=-{p_c\over3K_c}s,
\]

\[
\sigma_{ss}=3KA-4GB/s^3,\qquad
\sigma_{\theta\theta}=\sigma_{\phi\phi}=3KA+2GB/s^3.
\]

At `a`, radial displacement and normal traction match the pressure-only liquid. At `b`, radial displacement and traction match the matrix. Four equations determine `pc,As,Bs,Dm`. The finite core compressibility is retained, and the resulting pressure increment can be tensile (negative compressive-positive pressure). Such a result must be checked against absolute pressure, cavitation and loading history before asserting a stable homogeneous liquid.

The deviatoric solution (`P/phase4/threeRegionModeKernels.m:53–78`) uses

\[
u_s=A_k s^kP_2(\cos\vartheta),\quad
u_\vartheta=A_k c_k s^k P_2'(\vartheta),
\]

with

\[
(k,c_k)=\left(1,{1\over2}\right),\left(3,{7-4\nu\over12\nu}\right),
\left(-2,{2\nu-1\over4\nu-5}\right),\left(-4,-{1\over3}\right).
\]

Four shell modes and two decaying matrix modes form a `6x6` liquid-core system. The inner normal and shear deviatoric tractions vanish; four outer continuity conditions close it. An elastic-core diagnostic adds two regular core modes and four inner continuity conditions, producing `8x8`. Radii are normalized by `b` and the linear system is equilibrated. Hydrostatic and deviatoric **stress tensors** are added before taking principal stresses. Retain this architecture.

Important limits: small strain, concentric isotropic sphere, intact shell/perfect matrix bonding, infinite surrounding matrix, uniform imposed stress at the capsule scale, quasistatic inviscid liquid and the selected axisymmetric loading. Exactness of the inclusion solution does not remove the approximation used to replace the varying crack-tip field by a uniform centre stress.

## 4. Findings classified against the master prompt

Categories are the prompt's categories. `P1` means repair before relying on downstream quantitative results; `P2` means repair before the indicated extension or claim. These priorities do not certify the rest of the project.

| ID / priority | Category | Source evidence | Finding and required treatment |
|---|---|---|---|
| C01 / P1 | Critical mathematical error | `P/phase7/monteCarloHealingChain.m:38–40,59–70,99–102` | All-sample released volumes already include encounter, core breach and rupture zeros. Multiplying their mean by `n*mean(D)` counts interception again. Use `n*H*mean(Vreleased)` for this sampling convention. Recompute coverage, density/design comparisons and all dependent figures. |
| C02 / P1 | Numerical implementation issue | `P/phase10/uncertaintyQuantityOfInterest.m:36,47`; `P/phase10/uncertaintyQuantification.m:26–29` | Sampled `local.shellE` never reaches the coefficient solver: it receives original `cfg`. Thus PMMA-modulus sensitivity is artificially absent. Pass the complete sampled material configuration and verify a perturbation against direct `crackTipShellStress(local)`. `matrixE` exists in the general uncertainty register but is excluded from the active UQ set and is not assigned in the QoI; its influence has not been established there. |
| C03 / P1 | Numerical implementation issue | `P/phase10/designOptimization.m:64–66,79–80`; `P/phase10/designObjective.m:27–32` | The intended bound `h<=.45D/2` is replaced by a constant bound based on grid-best/upper-bound diameter. The objective silently clips `h`, so reported inputs can differ from evaluated geometry. Use the coupled inequality `h-.225D<=0`, enforce chosen feasible-volume/manufacturing constraints explicitly, and reject invalid candidates rather than changing them silently. |
| C04 / P1 | Missing validation / numerical implementation issue | `P/validation/goGate.m:61–81`; `P/tests/runAllTests.m:429–431` | A gate with GREEN and NOT EXECUTED rows falls through to GREEN. An unavailable Simulink test is counted as passed. Retain pass/fail/skip/incomplete separately; mandatory missing comparisons must keep the dependent gate incomplete. No fresh run is claimed here. |
| C05 / P1 | Incorrect physical assumption / unverified parameter | `P/phase5/ruptureProbability.m:11–14,62–67`; `P/phase5/runPhase5.m:75–76`; `P/phase8/runSelfHealingDigitalTwin.m:59` | Weibull characteristic strengths are interpreted as deterministic rupture strengths. At uniform reference-volume stress `sigma0`, `Pf=1-exp(-1)`, not certain failure. A deterministic strength requires independent calibration; low stress relative to an assumed `sigma0` range does not establish a universal no-rupture regime. |
| C06 / P1 | Incorrect physical assumption / numerical implementation issue | `P/phase1/dcpdPhysicalState.m:4–15`; `P/phase1/fluidPropertyStatus.m` | The claim that every DCPD grade is solid below292.15K is incompatible with the reviewed primary stereoisomer study. Supply actual grade/isomer composition and phase evidence; do not use one universal cutoff. See prior literature review for Mauldin2007. |
| C07 / P1 | Numerical implementation issue / missing validation | `P/ANSYS/ansysInterface.m:44–47,85–124` | Material definitions are not region assignment; blanket pressure is not the tensor remote traction; symmetry is applied indiscriminately; mesh commands do not execute independent levels; promised CSV output is comments. Mere result-file existence sets `feaValidated=true`. Repair and independently solve a benchmark before structural agreement claims. |
| C08 / P1 | Missing validation / numerical implementation issue | `P/CFD/cfdInterface.m:63–66` | Any readable result CSV sets `cfdValidated=true` without schema, units, provenance, convergence or discrepancy checks. Separate results-present, numerically-verified and physically-validated states. |
| C09 / P2 | Numerical implementation issue | `P/phase2/capsuleGeometry.m:19,25`; `P/phase7/monteCarloHealingChain.m:55–57`; `P/phase5/runPhase5.m:106–108`; `P/phase10/designObjective.m:39–42`; `P/phase10/uncertaintyQuantityOfInterest.m:51–54` | Exact geometry already exists, but Weibull paths use `4*pi*b^2*h`. At defaults its absolute volume is12.8054% too large. Replace consistently by exact volume; reference/sample errors can partially cancel at equal `h/b`. Existing size-scaled strength alone is algebraically equivalent to a uniform-stress volume hazard; there is not already a second size multiplier in this path. The improvement is nonuniform stress integration and documented calibration. |
| C10 / P2 | Incorrect physical assumption / missing physical mechanism | `P/config/ProjectConfig.m:47,50,136–141`; `P/phase2/crackGeometry.m:15–26` | Aperture coefficient and KI are independent. Use the load-consistent COD for the appropriate geometry or measured aperture explicitly identified as a separate boundary condition. Current coefficient is about5.95675% above the local plane-strain value from configured KI/E/nu. Near-tip COD is not a global finite-specimen opening solution. |
| C11 / P2 | Missing physical mechanism | `P/phase7/monteCarloHealingChain.m:46–50,67–68,79–96` | Per-capsule diameter/thickness are sampled, but mechanical standoff and evacuation use nominal diameter; transport calculates reservoir exhaustion without a gel-time or crack-mouth gate. Those omissions are innocuous only within a demonstrated regime. Add physical centre positions and finite-time/domain delivery before general mixed-mode or cure-limited predictions. |
| C12 / P2 | Numerical implementation issue | `P/phase6/TransportModel.m:137–147`; `P/phase6/runPhase6.m` | `flowRate` has unitsm²/s (per unit width), but downstream reporting labelsm³/s. The integrated time law includes the width correctly through volume conservation. Multiply by depth for volumetric output or rename/document per-width flux and verify integralQdt against delivered volume. |
| C13 / P2 | Numerical implementation issue / missing validation | `P/phase6/TransportModel.m:203–218` | Algebraically constructed ledger is not an independent mass check. Tolerance `1e-15*max(1,Vcore)` permits approximately4.3% of default core volume. Use stated dimensional absolute plus relative tolerances and an independent integrated flux balance. |
| C14 / P2 | Numerical implementation issue | `P/phase5/releaseFraction.m:5,18–20` | Documentation says `etaMax*(1-exp(...))`, implementation clips `min(etaMax,1-exp(...))`; they differ when `etaMax<1`. Choose and document one hypothesis, then calibrate it. |
| C15 / P2 | Numerical implementation issue | `P/phase4/shellStressCoefficient.m:29–40` | Cache key omits stress-grid sizes and verification option. A changed convergence/verification request can reuse an old table. Include all solution-affecting options or force rebuilding and record the grid used. |
| C16 / P2 | Incorrect physical assumption / missing physical mechanism | `P/phase7/runPhase7.m`; `P/phase7/monteCarloHealingChain.m:38` | Spatial RSA/hard-core diagnostics are separate from the uniform-offset healing-chain sampling. The chain does not propagate actual clustering, spacing or crack-path interactions. Do not infer that the displayed point process already determines healing coverage. |
| C17 / P2 | Missing physical mechanism / unverified parameter | `P/phase8/healingCoverage.m:6–9`; absence of production ROMP/recovery functions | Production explicitly blocks chemistry and labels filling an upper bound. Preserve that honest limit. The new generic example cure/recovery functions are not calibrated DCPD ROMP or measured Mode I–III healing laws. |
| C18 / P2 | Numerical implementation issue / missing validation | `P/phase10/sobolIndices.m:44–45`; `P/phase10/uncertaintyQuantification.m:42,61,75` | Clipping raw finite-sample Sobol estimates to[0,1] hides estimator diagnostics. Preserve raw estimates and sampling uncertainty. Current transport QoI is final reservoir-limited extent, not arrival time, so viscosity/tension/angle may properly be inert for that QoI; this does not establish their irrelevance to transport rate or cure-limited delivery. |
| C19 / P2 | Numerical implementation issue | `P/config/ProjectConfig.m:144–151` | Configuration ID omits several physical inputs including gel time, temperature, distribution CVs, RVE size, strength parameters and crack-mouth position. Distinct physical runs can receive the same ID. Store the complete configuration and a canonical content hash, together with code version. |
| C20 / P2 | Numerical implementation issue / incorrect physical explanation | `P/phase8/successChain.m:17–37`; `P/phase8/runSelfHealingDigitalTwin.m:87–93` | The chain rule product with fully conditioned event probabilities is exact and needs no independence assumption. Inputs here condition on only the previous stage; that requires explicit history/Markov assumptions. Moreover release fraction and filling fraction are volume ratios, not automatically event probabilities. A correlation does not guarantee that a product always understates joint success. Define events and conditionals before using this illustrative product quantitatively. |
| C21 / P2 | Missing physical mechanism | `P/phase3/williamsCrackField.m`; `P/phase4/threeRegionStressField.m:10–12`; `P/phase3/principalStresses.m` | Only Mode I and an axisymmetric inclusion tensor are implemented. Mode III requiresxz/yz components and a general symmetric3x3 eigensystem. Shear displacement is not aperture; contact/dilation must determine fluid access. |
| C22 / P2 | Optional research enhancement / numerical implementation issue | `P/phase4/threeRegionModeKernels.m:54`; `P/utils/checkPoisson.m` | General Poisson guard permitsnu=0 but this particular k=3 basis is singular there. Currentnu values are nonzero. A generalized materials API needs a regular rescaled/limiting basis or a documented restricted domain. |

The root supplemental audit additionally examines the Simulink release gate and its filling denominator. That issue is also visible in the stationary twin: `P/phase8/runSelfHealingDigitalTwin.m:81–82` supplies inlet aperture as the mean aperture over its own filled length. For an increasing taper, actual filled volume divided by `fillLength*w0*depth` exceeds one, so clipping tends to return1 after any positive filling. It is not whole-crack healed coverage. The target crack area/volume must be defined independently of the fluid's computed extent.

## 5. Independent pressure derivation and correction of the earlier thin-limit wording

This is an analytical audit, not a change to the embedded three-region solver. A radial elastic solution has `u=A_u*s+B_u/s^2`, strains `err=A_u-2B_u/s^3`, `ett=epp=A_u+B_u/s^3`, and stresses `srr=3K*A_u-4G*B_u/s^3`, `stt=3K*A_u+2G*B_u/s^3`. Define `A=3K*A_u`, `B=4G*B_u`, then impose `srr(a)=-pi`, `srr(b)=-po`:

\[
\sigma_{ss}=A-B/s^3,\quad \sigma_{\theta\theta}=A+B/(2s^3),
\]
\[
A={p_i a^3-p_o b^3\over b^3-a^3},\quad
B={(p_i-p_o)a^3b^3\over b^3-a^3}.
\]

Writing `Delta p=pi-po` gives the exact equivalent form

\[
\sigma_{\theta\theta}(s)=-p_o+
{\Delta p\,a^3\over b^3-a^3}\left(1+{b^3\over2s^3}\right).
\]

Thus a standalone `-po` is a real hydrostatic baseline in this exact rearrangement. If `pi=po`, the entire shell is at `sigma=-po I`. Deleting that term from the exact solution would be wrong.

For the thin membrane leading order, define midsurface `R=(a+b)/2`, `epsilon=h/R`. Expanding the midpoint hoop stress yields

\[
\sigma_{\theta\theta}(R)
= {\Delta p R\over2h}-p_o-{\Delta p\over2}
+O(\Delta p\,h/R).
\]

Consequently the leading enhanced differential-pressure term is

\[
\boxed{\sigma_{\theta}\sim{(p_i-p_o)R\over2h}}.
\]

Retaining only an extra `-po` does not give the complete next-order midpoint approximation: the same-order curvature term `-Delta p/2` is missing. The next-order constant also depends on evaluation surface and radius convention. The earlier report's shorthand `Delta p R/(2h)-po` should therefore be read as the exact common-pressure baseline plus a leading differential-pressure approximation with `O(Delta p)` truncation error, not as a complete higher-order shell formula. Use the exact Lamé expressions for verification at this project's finite thickness. Lamé uniform-pressure loading is not a replacement for the embedded shell's angularly varying mixed traction.

## 6. Population and probability repair derivation plan

For uniform centre sampling through thicknessH, the expected number of sampled centres per crack area is `nH`. LetV include every event mask and loss, including zeros for nonencountered and nonruptured capsules. Then

\[
{\mathbb E[V_{\mathrm{delivered}}]\over A}
=nH\mathbb E[V],\qquad
\widehat{V/A}=nH{1\over N}\sum_iV_i.
\]

At nominal values `H/D=9.93049`, so the old all-sample normalization is smaller by approximately that ratio. The corrected factor follows from this sampling convention, not from an empirical capsule efficiency. A conditional-on-encounter estimator can instead use encounter density times the correctly conditioned mean; the two conventions must not be combined.

Separate reported quantities:

* `P(E)` is the fraction geometrically intersecting the shell.
* `P(C|E)` represents core breach where that geometric condition is the chosen release hypothesis.
* `P(R|E,C,load,geometry)` is failure conditional on relevant geometry and stress.
* `P(Vrelease>0|R,fluid access)` is a release event; released-volume fraction is a different variable.
* Filling is delivered volume divided by independently defined fluid-accessible crack volume, with spatial overlap accounted for.
* Mechanical recovery requires conversion, bonding, adhesion and mode-dependent resistance.

The code's `ruptureProbabilityGivenEncounter` averages intrinsic Weibull probabilities without the core-breach condition although its actual rupture mask includes that condition. Rename it or include the corresponding conditional mask. Freeze a synthetic all-sample estimator benchmark before correcting production output. Do not rerun optimization until this change and the separate UQ/design issues are verified.

For nonuniform Weibull hazard, use

\[
\mathcal H={1\over V_0}\int_{V_s}
\left({\langle\sigma_1(\mathbf x)\rangle_+\over\sigma_0}\right)^m dV,
\quad P_f=-\operatorname{expm1}(-\mathcal H).
\]

For axisymmetric loading `dV=2*pi*s^2*sin(theta) ds dtheta`; general loading needs azimuthal integration too. Replacing the field by its maximum everywhere is an upper hazard bound for fixed parameters, rather than an exact nonuniform calculation. The reference volume, flaw population, loading rate and tensile/shear failure interpretation must come from compatible shell tests. Keep epistemic uncertainty in common distribution parameters separate from per-capsule variability; independently redrawing uncertain model parameters for every capsule conflates these levels.

## 7. Minimum analytical changes for I–II–III and arbitrary uniform stress

The sphere's isotropy offers a controlled extension without discarding the existing solution. At each capsule centre construct the complete symmetric remote tensor from consistent Mode I,II,III LEFM fields. Split

\[
\boldsymbol\sigma^\infty=\sigma_H\mathbf I+\mathbf S,
\quad \mathbf S=\sum_i\lambda_i\mathbf n_i\otimes\mathbf n_i,
\quad\sum_i\lambda_i=0.
\]

Define the axisymmetric deviator basis `B(n)=3*n*n'/2-I/2`; it has axial component1 and transverse components-1/2, matching the existing amplitude convention. Then

\[
\mathbf S=\sum_i{2\lambda_i\over3}\mathbf B(\mathbf n_i).
\]

For each axisni, evaluate the existingn=2 solution at the **same physical query point expressed in that axis frame**, transform the full stress tensor and displacement back to the common Cartesian frame, and add them with amplitudes `2lambda_i/3`. Add the hydrostaticn=0 response once. Only then calculate principal stresses, tensile/shear/strain diagnostics and stress-volume hazard. Never superpose separately maximized principal stresses. This is exact for a uniform remote symmetric tensor in the concentric isotropic linear problem, subject to correct rotations and the existing boundary conditions. A fixed orthonormal five-deviator basis is an alternative to eigendecomposition.

Required new verification includes homogeneous material, pure hydrostatic, five independent deviator bases, linear superposition, rotation covariance, tensor symmetry, interface continuity, and recovery of the current Mode I axisymmetric result. Degenerate eigenvalues must not alter the reconstructed field. General full-tensor stress/strain outputs and azimuthal quadrature replace the current special principal-stress shortcut.

This extension does not solve spatial crack-tip gradients, capsule interactions, contact, debonding, postrupture deformation or propagation. When `b/d` is not small, use a verified finite-domain3D problem or a separately derived higher-harmonic/gradient solution. At defaults `b/d=.1`, radial centre-to-surface variation is of order5% and front-to-back variation of order10%; these estimates do not replace a domain/gradient convergence check. Current `finiteFieldValidity` uses declared heuristic bounds and reports a conservative K-dominance warning; the inclusion solver's algebraic exactness must not override that warning.

Pure Mode II/III crack-face displacement is tangential in ideal LEFM. A positive aperture must instead come from measured roughness/dilation, a mechanical contact solution, local capsule geometry or Mode I contribution. Shell shear loading can create tensile principal stresses, but rupture does not establish a connected transport path. Develop contact/friction/aperture and rupture-opening laws before passing a shear-mode case to capillary flow. General mixed Mode III crack-front mechanics and crack evolution require3D structural benchmarks; a 2D antiplane mathematical benchmark alone cannot validate the complete capsule geometry.

## 8. Phase gate and implementation order

1. Preserve this source baseline, complete the common inventory and reconcile evidence IDs/material systems. Resolve report-versus-source contradictions before promising a patched release.
2. After approval, first repair normalization, reported flux units, exact Weibull geometry, probability semantics, gate completeness and UQ/material propagation. Verify each change independently; recompute dependent results rather than preserving defective regressions.
3. Establish load-consistent Mode I stress/displacement/COD and the exact Lamé benchmark. Retain current verified three-region limits as regression anchors for unchanged physics.
4. Derive signed Mode II/III fields, coordinate conventions and the rotational tensor extension; verify its basis before adding failure criteria. No new scalar multiplier can substitute for this tensor response.
5. Add contact/accessible aperture and actual rupture-neck/finite-time transport, then chemistry-specific ROMP and mode-dependent cohesive recovery, each with its own parameter/evidence gate.
6. Execute independent Mechanical/Fluent numerical benchmarks and convergence studies. Experimental validation remains a separate final level requiring measured shell failure, release, flow, cure and healed fracture data.

Phase1 provides the audit and derivation plan. Original quantitative downstream outputs remain conditional and must be recomputed after repairs; this phase does not authorize or claim the complete implementation or validation of those later stages.
