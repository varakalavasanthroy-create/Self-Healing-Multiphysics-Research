# Weibull calibration protocol — fixed V0, nonuniform shell field

Identifier v20261106_01; date 6 November 2026; software MATLAB R2025a; configuration frozen baseline with OPEN formulation. This is a statistical observation/inference layer; the fracture and hazard governing equations remain frozen.

## Observation model and dimensions

For independent capsule j, use its own pre-failure principal tensile stress map sjq [Pa], quadrature weights wjq [m3] and reference load Fj,ref [N]. Under an independently justified proportional elastic load path:

\[
H_j(F)=\sum_q\frac{w_{jq}}{V_0}
\left[\frac{s_{jq}F}{\sigma_0 F_{j,ref}}\right]^m,
\quad S_j(F)=e^{-H_j(F)},\quad
H_j'(F)=\frac{mH_j(F)}F.
\]

All factors in H are dimensionless; Hj' has unit 1/N. An exact failure density thus has unit 1/N. Use a common declared force unit when comparing likelihoods. Independent capsule log likelihood is the sum of:

\[
\ell_j=\begin{cases}
\ln m+\ln H_j(F_j)-\ln F_j-H_j(F_j),&\text{exact rupture},\\
-H_j(F_{max}),&\text{survived/right censor},\\
\ln[S_j(F_{lo})-S_j(F_{hi})],&\text{interval rupture}.
\end{cases}
\]

If the camera only brackets rupture, use an interval, not an artificial exact event. All-censored input cannot identify a finite two-parameter rupture law. This software requires at least two observed failures to attempt fitting; that is a computational admission rule, **not statistical sample-size adequacy**. Identifiability and sampling precision still require review. A single loading trace can contain many frames but is one capsule.

The estimator uses log-sum-exp for nonuniform hazard, stable expm1 differences for interval events, log-parameter positivity and deterministic multiple starting points. A numerical m search window of [0.05,200] and broad relative scale guard are numerical contracts, not physical literature bounds. Nonconvergence is an error. Confidence intervals are not automatically fabricated from optimizer convergence.

V0 is the frozen reference convention, not a separately fitted strength parameter. Simultaneously fitting V0 and sigma0 produces scale confounding. Changing the reference convention requires transforming the scale with a documented mathematical equivalence. Do not apply size correction twice after integrating physical shell volume.

## Input contract

`data.observations` is a MATLAB table with one row per independent capsule: capsule_id, event, loadLower_N, loadUpper_N, referenceLoad_N, referenceStress_Pa (cell vector), volumeWeights_m3 (cell vector). Stress inputs are nonnegative principal tensile values from the reviewed mapping. Exact events use equal positive bounds; right censor uses a finite lower bound and upper=Inf; interval events use 0<=lower<upper finite.

`data.role` must be calibration. Held-out rows are rejected. `data.provenance` is SYNTHETIC_TEST_ONLY or IMPORTED_REAL. Real reductions require formulation ID/FINALIZED status, raw-manifest SHA256, import-report reference, stress-mapping review and competing-risk review. These references do not themselves certify evidence. Instrument data remain in the existing acquisition contracts; do not replace them with this numerical reduction table.

Call with explicit `ReferenceVolume_m3`, `InitialScalePa`, `InitialShape`; no target strength default is supplied. `Fit=false` evaluates the declared likelihood for verification. Real fitted output is conditional pending uncertainty/identifiability review and never automatically marked scientifically validated.

## Suitability, competing risks and alternatives

Compare observed probability/quantile behavior, load dependence, fracture locations and batch residuals against the two-parameter volume-flaw hypothesis. Shell yielding, contact rearrangement, rate effects, residual stress and debond may invalidate the assumed proportional tensile mapping. A debond event is a competing mechanism; it is not automatically independent right censoring for shell failure. Preserve competing labels and obtain a reviewed cause-specific/joint strategy before constructing the fitted shell dataset.

Use appropriate censored likelihood and predictive checks to compare a justified alternative distribution. Do not compare least-squares fits of ranked uncensored data with censored Weibull likelihood as if their objectives were equivalent. Extra parameters require identifiable data and improved withheld prediction; do not replace the frozen law merely because training fit improves. No alternative is selected without observations.

## Determining capsule counts

1. Run a pilot across independently produced batches and the intended D/t, temperature and rate envelope. Preserve processing losses and censor/competing fractions.
2. Predeclare the target quantile(s), desired interval width or prediction precision, coverage definition, plausible batch/measurement uncertainty and intended comparison effect. All numerical targets remain UNSET pending laboratory decisions.
3. Simulate the complete proposed experiment at candidate numbers of batches/capsules, including paired-geometry measurement error, right/interval censoring and competing outcomes. Refit the same likelihood in each simulation.
4. Estimate interval coverage/width, bias, convergence/identifiability failure rate and power for the stated comparison. Use batch resampling or a justified hierarchical model; do not resample video frames as specimens.
5. Choose the smallest feasible design meeting the preregistered criteria over the plausible pilot-supported range. Document the simulation seed, assumptions and Monte Carlo uncertainty. An unmeasured pilot distribution cannot justify a universal capsule count.

## Independent validation

Freeze preprocessing, model/source hashes, fitted parameters/uncertainty and exclusions before unlocking held-out batches. Evaluate probability scores, failure quantiles, interval coverage and failure mode/location. Report disagreement and applicability limits. Numerical verification is separate from this evidence gate.
