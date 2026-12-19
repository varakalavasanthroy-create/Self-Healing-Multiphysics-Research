Execution: `phase11_2fa4ec99-73e1-40cb-a4de-e9fc44bfa2e2`. Prepared: 2026-11-06T13:50:40.489328+00:00. MATLAB actual: 26.1.0.3346908 (R2026a) Update 5; historical baseline: 25.1.0.2973910 (R2025a) Update 1. Python: standard library. Input configuration: Frozen formal connected_consistent; OPEN PMMA/DCPD/epoxy target; synthetic inference/planning fixtures only.

# Actual Phase11 inference verification

Target fit: NOT PERFORMED. No target rupture observations, competing-risk review or qualified stress maps were supplied. No target confidence intervals or independent validation results are generated.

Actual synthetic fixture fit:240 deterministic complete failures generated for software verification, not240 experiments. MATLAB fitted sigma0=119995502.405Pa and m=4.01232383403 at V0=1e-15m³. Independent Python used the monotone complete-data shape-score equation and analytical profile scale, rather than the MATLAB optimizer. It also directly recomputed exact/right/interval nonuniform likelihoods and independently integrated planning scores.

Fresh Phase11 inference tests: 6/6 passed. New planning/reference-convention/censoring tests: 3/3 passed. Independent Python checks: 23 passed. The copied formal checker also passed1,350 scalar/history/dimension/design checks against archived MATLAB outputs; it did not rerun a new R2025a tensor solve.

The fresh desktop regression has51 framework,16 mechanics,6 previous inference,11 existing phase-tool and2 portable-kernel checks, all passed. Two original optimization-toolbox checks are explicitly excluded; no complete new53/53 R2025a claim is made. Earlier R2025a53/53 and16/16 records stay frozen.

No capsule count is selected. The ideal planning table varies complete-failure counts and a hypothetical20% scale contrast; it omits real batch/censor/measurement effects. Raw results: `executions/exec_919140a3-af6f-4fc9-8652-389a288e7ad7`. Target evidence gate: OPEN; Phase12 entry: NOT MET.
