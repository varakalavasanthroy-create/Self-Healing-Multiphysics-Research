# Independent priority-1 mechanics audit

Prepared 2026-10-30; execution evidence reviewed 2026-10-31 local time. Scope: source inspection and an independently constructed MATLAB verification suite. **Final MATLAB result: 16/16 independent checks passed; full framework regression result: 53/53 passed. The pre-fix run with 14 passes and 2 failures is also retained.** MATLAB execution was performed by the parent coordinator. ANSYS validation is deferred by the user. No original or framework production file was edited by this audit agent; repairs were made by the coordinator.

Target formulation: **OPEN_TARGET_FORMULATION**. PMMA shell strength, Weibull reference-volume calibration, interface fracture, mode-dependent toughness, and experimentally established rupture remain open. Verification of the mathematical implementation is distinct from calibration and experimental validation.

## Initial findings and bounded interpretation

1. **API numeric robustness, not physical-model invalidity at ordinary PMMA parameters:** `framework/+shm/+damage/volumetricWeibull.m`, inspected lines 26–30, forms `m*log(stress/sigma0)` before log-sum-exp. Admissible finite `m=1e308` and `stress/sigma0=10` produce a positive infinite log term; subtracting its infinite maximum produces NaN. For stress/strength ratio 0.1, every term can be negative infinite and again subtracting the maximum produces NaN. Desired hazard/probability are respectively Inf/1 and 0/0. Handle positive-infinite log terms explicitly, discard negative-infinite terms for the remaining sum, and return zero when no finite terms remain. Regression: `testHazardInfiniteLogTermsSaturateWithoutNaN`.

2. **API numeric robustness:** `framework/+shm/+mechanics/mixedModeFractureCriterion.m`, inspected lines 16 and 25, squares K before dividing by modulus and multiplies modulus by G before taking the square root. With K of order 1e160 and E of order 1e200, G and energy-equivalent K are representable but intermediates overflow. Compute signed square-root energy components first, normalize them for fractions, and compute energy-equivalent K with scaled hypot/norm operations. This is outside ordinary material scales and is not evidence that the physical model is wrong at those scales. Regression: `testEnergyFiniteScaleAdversary`.

3. **Practical study observable limitation:** `framework/+shm/runConditionalSensitivity.m`, inspected lines 29–31 and 48, names an interior-quadrature maximum `peakTensile_Pa` and uses it for a Rankine ratio. That grid omits both surfaces. For tensile hydrostatic loading of the nominal capsule, an independently eliminated radial solution has its maximum hoop stress at the inner surface. A threshold between that surface value and the interior sampled maximum gives opposite Rankine decisions. Add separate boundary sampling to the deterministic observable, retain physical volume weights exclusively for Weibull integration, and identify the result as a sampled maximum with a declared refinement limit. `runStudy.m` inspected lines 14–16 and 28 already includes both surfaces. Regression/illustration: `testBoundaryExtremaMustBeSampledSeparately`.

No ordinary-parameter sign, constitutive, or interface-equation blocker was identified within the source-inspected and independently tested scope. That statement is bounded, not a blanket certification of mechanics, all inputs, the complete application, or experimental predictions.

## Retained execution evidence

The coordinator executed all 16 functions in MATLAB 25.1.0.2973910 (R2025a Update 1) at 2026-10-30T18:30:17Z. The retained result is **14 passed, 2 failed, 0 incomplete**, recorded in `../execution/independent_before_fixes_5c4d95c3-4241-47af-8fd9-4df9f66f8f79.json` and its matching CSV. Failures are exactly `testEnergyFiniteScaleAdversary` and `testHazardInfiniteLogTermsSaturateWithoutNaN`. The direct J integral, derivative constitutive recovery, eliminated hydrostatic solution, liquid surface-volume law, mixed MTS, inverse probability/strength, strain and boundary-extrema tests all passed in that run.

After preserving that pre-fix record, the covariance test was strengthened within the same function count to include the exact local z-axis poles under `diag([-1,-1,2])`, in addition to the prior oblique repeated-eigenvalue tensor. That strengthened case is included in the successful post-fix run. No tolerance was changed.

The coordinator then minimally repaired the two arithmetic failures and the sensitivity peak sampling. An independent read-only review found the revised compliance factors correct for both plane choices, normalized mode-energy fractions and signed mixities consistent with the stated convention, and normalized MTS coefficients consistent with the original stationary equation. The new positive/negative infinite log-term branches have the correct saturation limits. The sensitivity code now samples both surfaces on a 73-by-72 angular grid plus the original interior nodes for deterministic peak responses, while hazard uses only the original volume nodes/weights and the fixed baseline V0. Observable names and metadata explicitly say the extrema are sampled. No new blocker was found within this bounded repair review.

Retained final runtime records, independently read by this audit agent:

| Record under `priority_validation/execution` | MATLAB UTC timestamp | Result |
|---|---|---|
| `independent_after_fixes_69bfc8b6-9f52-4a44-a83b-64e0f4e5b466.json` and matching CSV | 2026-10-30T18:34:14Z | 16 passed, 0 failed, 0 incomplete |
| `framework_after_independent_audit_a41a58bc-05d8-4519-9863-4e5fbda2fac1.json` and matching CSV | 2026-10-30T18:34:33Z | 53 passed, 0 failed, 0 incomplete |

Both records identify MATLAB 25.1.0.2973910 (R2025a Update 1). The 16-test record is the independently authored suite; the 53-test record is the full production framework regression suite, including the coordinator's two permanent regression tests. These are separately reported evidence, not 69 independent physical validation experiments.

The corrected conditional sensitivity study was rerun into `../execution/sensitivity_revision_d640732d-88fd-4e25-8e1b-504a4b2c3313/`, retaining `conditional_sensitivity_elasticities.csv`, `sensitivity_assumptions.json`, and `sensitivity_state.mat`. The assumptions JSON confirms the revised sampled-peak response names, 73-by-72 surface grid, retained conditional/synthetic scope, and explicit absence of a proven global extremum. The audit independently inspected that JSON; it did not execute or independently reproduce the entire coupled sensitivity study.

## Actual source inspected

- All seven files in `framework/+shm/+mechanics`: `mixedModeField`, `faceJumps`, `mixedModeFractureCriterion`, `tensorMeasures`, `threeRegionCapsule`, `shellQuadrature`, `thickSpherePressure`.
- All four files in `framework/+shm/+damage`: `volumetricWeibull`, `capsuleRupture`, `moriTanaka`, `anisotropicDamage`. New tests concentrate on capsule failure and Weibull; Mori–Tanaka and anisotropic evolution are not independently certified by this suite.
- Actual author suite `framework/tests/testMechanics.m`, used to identify gaps, not used as an oracle or called by the new suite.
- `phase1_audit/MODE_EXTENSION_PLAN.md` and corrected dependencies `corrected_model/config/ProjectConfig.m`, `phase4/solveThreeRegionHydrostatic.m`, `phase4/solveThreeRegionDeviatoric.m`, and `phase4/threeRegionModeKernels.m`.
- Study consumption of mechanics in `framework/+shm/runStudy.m` and `runConditionalSensitivity.m`.

## Independent mathematical checks

### Displacement, signs, strain, stress and energy

The signed normalization is positive sigma_xy and sigma_yz immediately ahead of the crack for positive KII and KIII. The implemented negative sign of Mode-II uy is consistent with that normalization. Mode-III uz = (2 KIII/mu) sqrt(r/(2 pi)) sin(theta/2) differentiates to sigma_xz = -KIII sin(theta/2)/sqrt(2 pi r) and sigma_yz = KIII cos(theta/2)/sqrt(2 pi r).

The new suite reconstructs the displacement gradient with a fourth-order, five-point Cartesian stencil at points in all quadrants, for individual signed modes and a mixed case, with both positive and negative Poisson ratios. It applies the three-dimensional Lamé law. For the plane-stress auxiliary solution it independently supplies epsilon_zz = -nu(epsilon_xx+epsilon_yy)/(1-nu), while plane strain has epsilon_zz=0. This prevents a mistaken three-dimensional constitutive comparison caused by differentiating only the two represented spatial coordinates.

The independent energy-density invariant is

W = ((1+nu) sigma:sigma - nu (tr sigma)^2)/(2E).

The new energy test directly integrates J = integral[W n_x - (sigma n) dot u_,x] ds on two actual circular contours. Its displacement derivative comes from the five-point stencil; stress comes from actual sampled tensor output. This differs from substituting the already-known crack-closure coefficient into a scalar integral. The reference is G = (KI^2+KII^2)/Eprime + KIII^2/(2mu). The test is a mathematical homogeneous auxiliary-field check. Plane-stress I/II plus anti-plane III remains an auxiliary superposition, not a validated three-dimensional thin-plate solution.

Closed-form jumps are checked component by component: sliding = 8KII/Eprime sqrt(ell/(2pi)), opening = 8KI/Eprime sqrt(ell/(2pi)), and tearing = 4KIII/mu sqrt(ell/(2pi)). Pure shear gives zero smooth-LEFM aperture; negative KI flags contact rather than claiming flow access.

### Tensor covariance, polar basis and phi dependence

For traceless remote S with eigenpairs (s_i,n_i),

sum_i (2s_i/3)[(3/2)n_i n_i' - (1/2)I] = S.

Thus the production spectral superposition has the correct normalization. Each rotated solution must include sigma_phi_phi and be evaluated at the same physical point before tensor summation and eigenanalysis. The inspected `axisField` retains sigma_phi_phi; its polar basis converts the whole tensor before rotation. The original symbolic kernel eliminates the polar cotangent singularity with the exact Legendre identity.

New tests use a repeated-eigenvalue remote tensor, exact poles and a point near a pole, cyclically permute all axes, and compare the full tensor and displacement. A ring at a fixed polar angle under xy shear checks that a single axisymmetric polar-only reduction cannot replace the phi-dependent mixed response. Exact zero loading and pure-shear inner-surface null points exercise cancellation without introducing an arbitrary stress floor.

### Liquid pressure and an independently eliminated hydrostatic solution

Let alpha=a/b, eta=3(Ks-Kc)/(4Gs+3Kc). Eliminating the four hydrostatic interface unknowns yields

As = q[1+4Gm/(3Km)] / [3Ks+4Gm+4(Gm-Gs) eta alpha^3],

Bs = eta As a^3, and pc = -3Kc As(1+eta).

At radius r, the shell stress is

sigma = (3Ks As+2Gs Bs/r^3) I - (6Gs Bs/r^3) n n',

and u = (As r+Bs/r^2)n.

This scalar closed form does not reuse the production four-by-four linear solve. It is tested for tensile/compressive hydrostatic loading, three core bulk moduli, three radii including both interfaces, and four spatial orientations. Its pressure sign is compression positive: pc is negative under tensile remote q, with cavitation explicitly outside the model.

The new liquid-volume test numerically integrates a^2 integral(u dot n)dOmega over the actual inner-surface displacement and divides by 4pi a^3/3. It compares against -pc/Kc. A traceless load must give zero incremental liquid pressure and zero integrated volume change, while adding it to a hydrostatic load must preserve that hydrostatic pressure. Inner traction is -pc n and outer traction is continuous using the same outward radial normal on both sides. These are independent of the solver's summarized residual fields.

### Weighting, strength, volume and failure hypotheses

With v=r^3 and mu=cos(theta), dV=dv dmu dphi/3. Constant integration gives 4pi(b^3-a^3)/3. Exact angular moments additionally check integral n_z^2 dV=V/3, integral n_x^4 dV=V/5, and integral n_x^2 n_y^2 dV=V/15. A geometric similarity test scales every radius by L: elastic stress is unchanged, displacement scales by L, and hazard at fixed strength and fixed V0 scales by L^3.

Weibull H=(1/V0)sum w_i [max(sigma1_i,0)/sigma0]^m is checked with unequal physical weights, repeated subvolumes, zero-weight high stress, load scaling, and a small probability that would be lost by computing 1-exp(-H). Changing the reference volume to cV0 preserves the same law only if sigma0 changes to sigma0*c^(-1/m). No second size correction is admissible.

A separate uniform-material limit has known principal stresses [q,0,-0.4q], maximum shear 0.7q and maximum principal strain q(1+0.4nu)/E. Thresholds just above and below those values must independently switch the three candidate criteria. Inverting the weakest-link law for a predeclared Pf=0.73 and V0=2.3V verifies strength-volume normalization through `capsuleRupture`. These are synthetic mathematical inputs, not fitted PMMA properties.

For positive nu, uniaxial compression [-s,0,0] has positive lateral principal strain nu*s/E even while maximum tensile stress is zero. The strain and stress candidates must remain separate hypotheses. The inspected `peakPrincipalStrain` correctly diagonalizes strain; it is not sigma1/E.

### MTS versus three-dimensional fracture

The new test computes tangential stress by directly projecting the actual tensor with e_theta=[-sin(theta),cos(theta),0]. It first brackets its maximum on an angular grid and then refines the projected-tensor maximum with fminbnd. This checks the selected mixed-mode stationary root without using the production roots formula or copying its Ktheta expression.

The source correctly marks planar MTS inapplicable when KIII is nonzero and prevents a compressive-KI contact case from becoming an open-face propagation decision. Original-plane G with user-supplied Gc does not select a three-dimensional kink/twist path. Missing Gc or strength does not establish fracture, and a user citation string does not establish calibration.

## Reproducible execution and predeclared targets

Actual suite: `engineering_enhancement/priority_validation/audit/testIndependentMechanics.m`, **16 independent test functions**. Run in MATLAB R2025a:

```matlab
results = runtests(fullfile(projectRoot,'engineering_enhancement', ...
    'priority_validation','audit','testIndependentMechanics.m'));
```

The suite derives paths from its own file location, adds the framework and corrected_model folders, asserts that ProjectConfig resolves from corrected_model, and registers teardown to restore the complete original MATLAB path. It does not edit a configuration file, original source, framework source, or stored result. The corrected n=2 kernels require Symbolic Math Toolbox on the first uncached call. The parent coordinator should retain the pre-fix failed run before any production repair and then retain the post-fix run separately.

Targets declared in `setupOnce` before any calculations:

| Observable | Target |
|---|---:|
| Algebraic/scalar-closure/rotation/strength identities | 3e-11 relative |
| Cartesian five-point stress/strain recovery | 3e-7 relative |
| Circular J contour, two radii | 3e-7 relative |
| Volume/angular moments | 3e-11 relative |
| Projected-tensor MTS angle | 2e-6 rad absolute |
| Projected-tensor MTS peak amplitude | 3e-10 relative |
| Integrated liquid volume law | 1e-12 absolute strain |
| Null-point stress divided by remote stress | less than 1e-10 |

These are verification acceptance targets, not measured uncertainty or physical-model error bounds. No target was tuned to a MATLAB result in this audit.

## Final bounded conclusion

The two independently reproduced API numeric robustness defects are repaired and their regressions pass. The practical omission of shell surfaces from deterministic sensitivity peak sampling is repaired, with volume hazard integration kept separate. All 16 independently authored mathematical/implementation checks pass at their original declared targets, and the full 53-test framework regression suite passes. There is no unresolved blocker within these reviewed, tested checks. This establishes bounded mathematical and software verification; target formulation remains OPEN, physical failure calibration and experimental validation remain unestablished, and ANSYS validation remains deferred by the user.

## Remaining scope limits

- Surface extrema are sampled candidates unless a separate optimization/refinement study establishes their error. Interior-volume quadrature convergence is insufficient for deterministic surface failure.
- The local uniform remote approximation does not resolve crack–capsule interaction, stress gradients, cavitation, contact, rupture geometry, debonding, or finite deformation.
- A signed leading asymptotic stress field is not a demonstration of K dominance in a finite specimen. Liquid tension requires a separate cavitation law if physical predictions are attempted.
- Extreme-value API regressions do not test every floating-point limit in tensor invariants or the preserved solvers. Complete numerical-domain certification is not claimed.
- No new external material constants, calibration evidence, ANSYS result, fracture experiment, or hydraulic connectivity claim is supplied here.

Primary mathematical provenance remains the inspected phase-1 derivation plan: [Williams' original eigenfield paper](https://authors.library.caltech.edu/records/ty906-me279), [Rice's original path-independent integral report](https://esag.harvard.edu/rice/015B_Rice_PathIndepInt_BrownUnivRept67.pdf), and [Erdogan–Sih's original planar mixed-mode fracture criterion](https://doi.org/10.1115/1.3656897). The added elimination, tensor projection, invariant and scaling checks above follow directly from the specified elastic equations and do not introduce a new phenomenological law.
