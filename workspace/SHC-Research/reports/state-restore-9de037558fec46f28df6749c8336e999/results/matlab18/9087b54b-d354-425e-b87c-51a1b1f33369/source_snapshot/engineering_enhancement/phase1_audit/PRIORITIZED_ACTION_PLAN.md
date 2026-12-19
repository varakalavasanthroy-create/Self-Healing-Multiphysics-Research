# Prioritized engineering action and approval plan

Prepared 30 October 2026 from the user's master prompt. Target: epoxy matrix, PMMA shell, DCPD core and a specified metathesis catalyst. Existing three-region elasticity is retained. This is a Phase-1 plan, not evidence that later phases have been executed.

## Gate policy

The uploaded prompt §18 requires approval before each next major phase. Phase 1 produces the audit and derivation plan and stops. No production edits, full-model reruns, new calibrated constants, ANSYS runs or physical validation are authorized by completion of this audit alone. Earlier verified examples remain separate from production. Scientific gates and explicit approval gates are different: a passed code test cannot supply missing human approval, and approval cannot replace missing physical evidence.

## Priority 0 — Make the baseline and evidence reproducible

**Dependency:** review and acceptance of this Phase-1 audit. **Proposed next major phase:** Phase 2 corrections.

1. Freeze exact source/configuration/input hashes, selected output definitions and seeded sample arrays. The initial snapshot is supplied here; preserve historical reports rather than overwriting them.
2. Reconcile scientific registers using filename/hash/DOI crosswalks, never numeric F/D suffixes alone. Correct six malformed CSVs semantically and document the original values. Reconcile shifted workbook fields in a separate corrected copy.
3. Establish one status vocabulary: analytical verification, numerical verification, experimental validation, not executed, failed, and conditional on calibration. Missing toolbox execution must be skipped/not executed, never counted as evidence that a physical benchmark passed.

**Exit evidence:** source manifest; schema-valid copied registers; parameter classifications; independent test expectations; explicit output units and scope. **Stop condition:** unreadable or ambiguous evidence on a required equation remains unresolved; do not silently repair numbers.

## Priority 1 — Correct the existing Mode-I pipeline before extending it

**Dependency:** Priority-0 baseline and explicit approval for Phase 2.

| Change | Smallest proposed implementation | Independent acceptance evidence |
|---|---|---|
| Population normalization | Replace the second encounter factor by `n*H*mean(Vreleased)` for the existing uniform-centre samples; retain zeros | Count/volume hand example; deterministic monodisperse integration; empirical all-sample versus correctly conditioned estimator agreement |
| Exact shell geometry | Use exact volume consistently for sample and reference; preserve calibrated V0 semantics | Direct integration; thickness-to-zero limit; stated 12.805% nominal approximation error |
| COD/loading | Add an explicit measured-or-derived aperture choice; use the same load and plane condition | Displacement-jump derivation; configured coefficient check; change-KI scaling |
| Weibull | Stress-volume quadrature with physical weights; separate deterministic threshold | Uniform V0 probability 1-exp(-1); compression; mesh/quadrature refinement; no duplicate size scaling |
| UQ parameter plumbing | Pass the sampled configuration to the solver; actually assign every declared active variable | Dependency perturbation tests for selected nondegenerate cases; inactive parameters explicitly excluded/labeled |
| Solver caching | Include numerical grid/verification settings or bypass cache in convergence | Fresh rebuild versus cached result under changed grid |
| Coupled release | Separate physical rupture-gated release from decoupled reference experiment | Intact shell gives zero release; causal onset; single reservoir ledger |
| Coverage | Fixed accessible target volume; preserve single/ensemble meaning | Tapered geometry integral; partial invasion gives a partial-domain filling metric; population response varies with n |
| Numerical validity | Unknown check status distinct from true; positive-finite geometry | Omitted/invalid/far-field cases; historical failures reproduced before correction |
| Conservation | Dimensionless residual with declared volume scale and separate integrated flux | Finite-reservoir balance, tightened quadrature/time tolerances, no arbitrary 1 m³ floor |

Use a controlled enhancement working copy or narrowly scoped patch adapter with explicit MATLAB path setup. Do not shadow identically named functions without logging the resolved file paths. Do not rewrite all 128 MATLAB files or move the original model.

Recompute affected nominal chain outputs, distributions, Monte Carlo confidence estimates, UQ and optimization only after local corrections pass. Use common random numbers for before/after comparisons. Recheck physical design constraints, including capsule volume fraction. Old Sobol, Pareto and filling values remain historical until regenerated; do not multiply them by a nominal correction factor.

**Exit evidence:** reviewed diffs, relevant regression tests, corrected scalar/ensemble outputs with hashes, scientific interpretation of changed results. **Stop condition:** a mathematical or implementation gate fails. Fix that gate before dependent UQ or optimization. No FEA/experimental validation claim follows from this phase.

## Priority 2 — Establish all fracture modes independently (prompt Phase 3)

**Dependency:** approved correction phase and signed coordinate/traction conventions.

1. Derive Mode I and II in-plane fields and Mode III anti-plane fields independently, for the selected plane condition. Adopt `x` ahead of the crack, `y` normal to the faces, `z` along the front, and the cut `theta=±pi`.
2. Verify displacement gradients against elastic constitutive stress, traction-free faces, inverse-square-root scaling, signed symmetry and crack-face jumps. Test each mode with the others exactly zero before mixed-mode superposition.
3. Derive energy release by crack closure. Distinguish local asymptotic K inputs from specimen-dependent K extraction. Preserve units Pa*sqrt(m), m and J/m².
4. Compare 2D MTS only where its hypotheses apply. For general three-mode loading, specify a 3D energy/cohesive model and a calibrated resistance surface; do not apply 2D MTS to KIII.

**Exit evidence:** checked derivations and independent pure/mixed limiting tests. **Stop condition:** sign or energy convention disagreement unresolved. See `MODE_EXTENSION_PLAN.md` for exact proposed fields and equations.

## Priority 3 — Extend local capsule mechanics without replacing the architecture (prompt Phase 4)

**Dependency:** verified external fields and explicit approval.

The intact isotropic concentric capsule problem under a spatially uniform symmetric remote tensor can be solved using the existing hydrostatic response and rotated traceless responses. Return the **full tensor and displacement fields**, not a scalar maximum coefficient. Superpose tensors at a common spatial point and then compute eigenvalues and tractions. A sum of per-mode maximum stresses is invalid.

Add enough 3D angular quadrature to integrate arbitrary deviatoric fields without double counting rotated volumes. Check hydrostatic loading, original axisymmetric Mode-I parity, pure shear, rotation covariance, linearity, both material interfaces and energy/work consistency. Keep tensile Weibull hazard separate from candidate shear/yield/flaw criteria. Actual PMMA failure selection requires corresponding measurements.

At finite b/d, a spatially varying crack field and capsule-induced feedback exceed the uniform-loading idealization. Establish distance/domain studies using numerical elasticity or 3D FEA. Real shell cracks, interface debonding, opening orientation and propagation require a fracture model, not only stress maxima.

**Exit evidence:** tensor-level numerical verification and limits of the remote-field approximation. **Stop condition:** an interface/rotation/limit check fails. Rupture is conditional on uncalibrated failure inputs until measurements exist.

## Priority 4 — Contact, crack paths and population damage (prompt Phase 5)

**Dependency:** verified local response and fracture-mode framework.

Treat Mode-II/III face contact and friction explicitly. Define roughness geometry and normal compliance before using a dilation relation. Capsule intersections, shell rupture and matrix-interface debonding compete and need distinct fracture properties. A random point process requires a declared sampling window, size distribution and spatial correlation; hard-core spacing is not a universal first-moment encounter multiplier.

Mori–Tanaka can estimate effective elastic moduli under its inclusion/distribution assumptions. It cannot replace local shell stress, crack-tip enrichment, crack branching or cohesive damage. Directional damage needs an objective tensor/internal-variable evolution law with dissipation constraints. Start with an undamaged homogenization benchmark; introduce damage only after a defensible law and independent benchmarks exist.

**Exit evidence:** checked contact/gap response, feasible population statistics and effective-property benchmarks. No homogenized-stress claim of local rupture validation.

## Priority 5 — Mode-dependent release and transport (prompt Phase 6)

**Dependency:** a mechanically determined fluid-accessible gap and opening/available-volume history.

Use lubrication for slender, connected, slowly varying wetted gaps at low inertia; use transient VOF for resolved gas–liquid interfaces and complex access. Under pure closed-face shear, the conductance is zero in the ideal gap model. Specify a measured residual gap, roughness dilation, local capsule opening or mixed KI if transport is to occur; do not assign the Mode-I opening formula to shear modes.

Progress from constant gap to tapered/variable gap, finite reservoir, rupture-neck resistance, gas venting/trapping and moving aperture. Verify front position, pressure, flux-integrated mass and reservoir depletion. Include mean-wall-velocity Couette flux when walls slide; normal aperture evolution alone is insufficient for general moving-wall lubrication. Assess entry pressure, wetting history, sidewall effects and capillary/inertial start-up separately.

**Exit evidence:** analytical limits, independent flux balance, mesh/time-step study for CFD when run. **Stop condition:** no mechanically supported accessible gap or failed nonreacting flow verification. Reaction must not mask a flow error.

## Priority 6 — DCPD-specific chemistry and thermal effects (prompt Phase 7)

**Dependency:** explicit DCPD grade/isomer/inhibitor, catalyst identity/loading/location and temperature history; verified nonreacting transport.

Select a ROMP mechanism appropriate to the catalyst: dissolution/activation, induction, active-site concentration, conversion, deactivation and diffusion limitation where evidence supports them. Keep symbolic unknown rate functions explicit until calibrated. Generic Kamal or epoxy/amine constants cannot supply missing DCPD information. Determine viscosity, gel point, heat release and thermal parameters for the same formulation.

Required experiments: DSC over multiple temperatures/rates with withheld isothermal validation; rheometry through gel with a declared gel criterion; catalyst-loading series, induction/activation measurements, viscosity versus conversion/temperature and phase-state checks. Micro-scale catalyst access/mixing may need resolved species transport. Post-gel cure continues after liquid transport stops.

**Exit evidence:** identified kinetic/rheological model with uncertainty, withheld-curve comparison and stable coupled integration. **Stop condition:** missing formulation or unidentifiable coefficients. Symbolic/sensitivity studies may proceed only with that limitation stated.

## Priority 7 — Mode-dependent mechanical recovery (prompt Phase 8)

**Dependency:** bonded/wetted area and cure history; actual healed-interface measurements.

Use distinct opening, sliding and tearing strengths, stiffnesses and fracture energies. Define the stress-free separation/reference state when bonds form. Test a mode-dependent cohesive law for nonnegative dissipation and irreversible damage. BK is an empirically calibrated interaction option for appropriate interfaces; it does not establish equality of GIIc and GIIIc or a universal bulk-PMMA fracture rule.

Required measurements: matched virgin/damaged/healed Mode-I fracture tests; suitable Mode-II shear/interface tests with contact/friction controlled; a justified 3D Mode-III/tearing configuration; mixed-mode tests along independent loading paths. Specimen and crack-plane definitions must match the model. Healing efficiency must name its quantity and denominator.

**Exit evidence:** independently measured mode-specific cohesive/recovery data and predictions on withheld cases. Without these, recovery laws remain hypotheses, even if code tests pass.

## External numerical verification and experimental validation (prompt Phases 10–12)

Mechanical sequence: capsule-free pure modes → mixed modes → intact capsule under known uniform traction → crack–capsule interaction → competing fracture → healed reopening. Mode III and general crack-front variation require 3D solid models. Compare component stresses/displacements, J/K, interface tractions and shell fields on multiple meshes/domains, not contour appearance. Choose pressure-only cavity/fluid methods based on actual solver capabilities and loading; ordinary nearly incompressible solid DCPD introduces unwanted shear support unless demonstrably controlled.

Fluent sequence: constant-aperture nonreacting benchmark → variable aperture → finite supply → neck → vented/trapped gas → measured viscosity → species/reaction/heat. Transfer verified mechanical aperture/opening histories first; introduce two-way coupling only when its necessity is demonstrated. No existing tutorial or deck is evidence of an executed simulation.

Level A is mathematical/implementation verification; Level B is numerical solver/mesh/time/domain verification; Level C is comparison with independent physical observations. Publish separate matrices. Sensitivity must be response-specific and repeated over seeds/sample sizes where stochastic. Candidate dominant inputs include calibrated strength/hazard, standoff, aperture, neck radius (fourth-power resistance), catalyst availability, wetting and bonding; do not assert a universal ranking before correcting inactive-input plumbing and rerunning UQ.

## Publication work after the required gates (prompt Phase 13)

Established parts: LEFM fields, concentric elasticity, Weibull hazard, lubrication and cohesive interaction model families. Potential contribution: their causal coupling to finite capsule supply, mode-dependent contact-accessible transport and independently measured DCPD/healed-interface response. Testable research questions include whether shear-induced local rupture supplies an accessible connected gap, how mode mixity changes rupture location, and whether filling or adhesion/chemistry limits recovered resistance.

Proposed paper: scope/novelty table; theory and assumptions; preserved architecture; pure-mode benchmarks; tensor capsule verification; contact/access study; nonreacting flow verification; formulation-specific cure; calibrated recovery; uncertainty and limitations. Planned figures: coordinate convention, tensor stress maps, rupture hazard density, contact-gap maps, front/volume histories, DSC/rheology fits, mode-dependent cohesive curves, validation and response-specific uncertainty plots. Novelty remains provisional until a focused primary-literature comparison and physical demonstration are complete.
