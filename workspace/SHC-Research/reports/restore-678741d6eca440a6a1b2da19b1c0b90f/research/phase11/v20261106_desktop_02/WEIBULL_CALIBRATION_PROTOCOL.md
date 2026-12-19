Execution: `phase11_2fa4ec99-73e1-40cb-a4de-e9fc44bfa2e2`. Prepared: 2026-11-06T13:50:40.489328+00:00. MATLAB actual: 26.1.0.3346908 (R2026a) Update 5; historical baseline: 25.1.0.2973910 (R2025a) Update 1. Python: standard library. Input configuration: Frozen formal connected_consistent; OPEN PMMA/DCPD/epoxy target; synthetic inference/planning fixtures only.

# WP11.2 rupture likelihood, reference convention and inference

The estimator is a byte-identical copy of the already verified Phase11 function. Governing shell/hazard equations, ROMP fixtures and historical tests are not edited. Inputs have one row per independent capsule: identity, event class, exact/bracket/max-survival loads [N], reference load [N], reviewed pre-failure principal tensile stress samples [Pa] and physical quadrature weights [m³].

For a justified proportional elastic stress map, with fixed V0:

H_j(F)=sum_q (w_jq/V0) [s_jq F/(sigma0 F_ref,j)]^m,
S_j(F)=exp(-H_j(F)), H'_j(F)=m H_j(F)/F.

The log-likelihood contributions are:

- Exact rupture at F>0: log(m)+log(H_j(F))-log(F)-H_j(F).
- Survived to maximum force Fmax: -H_j(Fmax).
- Rupture bracket (Flo,Fhi]: log(exp(-H_j(Flo))-exp(-H_j(Fhi))).

The implemented interval branch uses stable expm1/log-domain evaluation, not subtraction of nearly equal probabilities. H is dimensionless because w/V0 and s/sigma0 are dimensionless. H' and the exact-event density have units N^-1; compare likelihoods using consistent force units. Right/interval probabilities are dimensionless.

Use interval observations when timing/imaging brackets failure. Do not convert a bracket to a spurious exact measurement. Surviving capsules require confirmed intact observation and a recorded maximum load; disappearance/undetected rupture/force-drop ambiguity cannot automatically become independent censoring. Debond, shell yield/contact collapse and crack deflection may be competing events. A reviewed observation/competing-risk model is required before pooling them into a shell likelihood.

## Fixed V0 and size dependence

The formal nominal reference is V0=1.0754141501457557e-14m³. It is a declared convention. Fit sigma0,m at that reference; do not fit V0 as a third strength parameter. If V0 changes to c*V0, the equivalent sigma0 becomes sigma0*c^(-1/m). A new MATLAB regression checks this invariance. Integrating physical shell volume already supplies the size effect: an additional size multiplier would double-count it.

Record each capsule's paired geometry/stress map. Test geometric similarity/load-path assumptions before treating stress as proportional to force. Contact, fluid confinement/cavitation, yield, rate effects and evolving damage can invalidate that mapping. A concentric capsule loaded by a uniform incident tensor is not the same boundary-value problem as a capsule compressed between plates. Qualify a suitable contact/stress reduction; no new FEA is run here.

## Fitting, uncertainty and alternatives

The existing estimator uses positive log parameters, nonuniform log-sum-exp hazard and deterministic multiple starts. Its m window[0.05,200] and scale guards are numerical boundaries, not measured PMMA ranges. Nonconvergence is an error. At least two observed failures permit a trial two-parameter fit, but do not establish statistical adequacy. All-censored input cannot identify a finite unrestricted scale/shape law; the new test rejects such fitting.

Before inference, review formulation/raw-file hashes, instrument reduction, stress mapping, cause classification, batch dependence and calibration versus held-out assignment. Inspect likelihood profiles/curvature and sensitivity, boundary fits and parameter correlation; do not infer confidence intervals solely from optimizer convergence. Use batch-aware bootstrap/profile procedures and geometry/stress measurement-error propagation justified by the pilot. Prespecify success/failure diagnostics.

Assess the two-parameter weakest-link hypothesis using censored likelihood, fracture locations, size/thickness/loading-rate dependence and independent-batch prediction. A uniform peak-stress whole-volume approximation differs from integrated nonuniform hazard; compare observables and actual stress maps. Consider lognormal or another failure distribution only when data and mechanisms justify it; use the same event/censor likelihood and held-out criteria. Extra parameters require identifiable information, not merely a lower training error. No alternative distribution is selected in this package.

The reported sigma0 is a characteristic distribution parameter at V0, not bulk yield stress or a deterministic strength. Separate processing survival and crack-activation tests remain necessary.

See CAPSULE_COUNT_PLANNING.md for the explicit idealized confidence/power illustration and the pilot-driven real design protocol. No target count or target fit is produced.
