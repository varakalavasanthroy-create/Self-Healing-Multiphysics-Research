Execution: `phase11_2fa4ec99-73e1-40cb-a4de-e9fc44bfa2e2`. Prepared: 2026-11-06T13:50:40.489328+00:00. MATLAB actual: 26.1.0.3346908 (R2026a) Update 5; historical baseline: 25.1.0.2973910 (R2025a) Update 1. Python: standard library. Input configuration: Frozen formal connected_consistent; OPEN PMMA/DCPD/epoxy target; synthetic inference/planning fixtures only.

# Statistical capsule-count planning without a universal N

The executable `phase11PlanningStudy.m` supplies an asymptotic diagnostic for an ideal independent, identical uniform-stress Weibull sample with every failure observed exactly. It is not the sample-size model for actual nonuniform capsule stress, mixed censoring, competing events or batches. m=4 and a two-group20% scale contrast are declared planning fixtures, not measured effects.

Let eta=log(sigma0/1Pa), kappa=log(m), z=(sigma/sigma0)^m. Under the ideal complete-data Weibull law, z~Exp(1). Scores are s_eta=m(z-1), s_kappa=1+(1-z)log(z). Taking expected score products gives per-observation information:

I = [[m², m*(gamma_E-1)], [m*(gamma_E-1), pi²/6+(1-gamma_E)²]],

where gamma_E is Euler's constant. Approximate covariance is I^-1/N. Thus Var(log(m_hat))≈6/(pi²N). Positive log-coordinate interval width is exp(z_0.975*SE)-1; it is not an exact small-sample confidence guarantee. Independent Python integrates score outer products against the transformed exponential density and checks all three information entries and all table rows.

For two independent groups of equal N, under the same ideal m and asymptotic variance v_eta, the declared log-scale contrast has delta=log(1.2)/sqrt(2*v_eta). The normal two-sided power illustration is 1-Phi(z_0.975-delta)+Phi(-z_0.975-delta). The output table spans20,40,80,160,320 complete failures per group. It selects no N. Censoring or batch losses must not be handled by casually dividing this N by an assumed event fraction.

For the actual experiment:

1. Run a qualified pilot across independent PMMA/DCPD batches and relevant diameter/thickness, thermal/rate/process conditions. Preserve all causes, survivors and imaging brackets.
2. Prespecify target quantiles/probability differences, precision/coverage, intended effect, failure/identifiability tolerance and eligible validity domain. These choices remain null in PILOT_DESIGN.template.json.
3. Simulate candidate numbers of batches and capsules using pilot-supported geometry/stress uncertainty, batch dependence, censoring, competing events and acquisition resolution. Refit the intended likelihood for every replicate and report failed fits.
4. Estimate bias, interval coverage/width and power with Monte Carlo uncertainty; use batch-aware resampling/hierarchical modelling as justified. A bootstrap of camera frames is invalid.
5. Select a feasible design only when preregistered criteria hold across plausible pilot scenarios. Confirm against independent batches before a target strength law is accepted.

No pilot was supplied, so target count, parameter confidence intervals and experimental power are OPEN. The generated table is an analysis of assumptions, not an instruction to test a universal number of capsules.
