# RELIABILITY AND CONFIDENCE INTERVALS — Stage 8

## Scope, stated up front
"Reliability" here means a **model-computed probability band over an admissible parameter space**, not
a calibrated reliability index validated against field/experimental failure data — no such data exist
(see `UNCERTAINTY_TAXONOMY.md`, EXPERIMENTAL UNCERTAINTY). This distinction is the single most important
sentence in this document and is restated at every subsection.

## Real Monte Carlo chain result (N=100000, reused from Stage 6, `p7_chain_summary.csv`)

| Stage | Quantity | Value |
|---|---|---|
| 1. Encounter | encounterProbability | 0.1021 |
| 2. Rupture | coreBreachProbability | 0.0900 |
| 2. Rupture | ruptureProbabilityGivenEncounter | 0.01135 (~1.1%) |
| 3. Release | meanReleaseFraction | 0.5400 |
| 4. Transport | meanFillOverD | 2.945 |
| 5. Coverage | coverageFraction | **0.000206** |

Each stage is conditionally dependent on the previous one (not a bare product of independent
marginals), per `monteCarloHealingChain.m`'s own design, verified as distinct-not-degenerate in Stage 6's
test suite (`testMonteCarloChain`, PASS).

**Reliability reading**: this is *a* rupture-and-release-and-fill chain evaluated at a fixed sensitivity
centre for shellSigma0 (120 MPa nominal) and shellWeibullM (4.0 nominal) — a single point inside the
admissible DG-01/DG-02 bands, not a reliability bound over the whole band. The coverage fraction
(0.0002) is a **volume-filling upper bound**, explicitly not a healing-efficiency claim
(`healingCoverage.m`, reaffirmed at Stage 6/7).

## Rupture probability BAND over the admissible Weibull space (project's own existing uncertainty representation)

`ruptureProbability.m` (Phase 5, exercised every stage since Stage 4) reports a probability **band**,
not a point estimate, by sweeping shellSigma0 across [40, 400] MPa and shellWeibullM across [1.5, 8.0] —
the admissible intervals for DG-01/DG-02 — rather than fixing them at a nominal value. This band *is*
this project's honest reliability statement: every individual rupture-probability number quoted anywhere
in this project (including the 1.1% chain value above) is one point inside that band, never presented as
the band itself.

## Real 95% confidence intervals (Monte Carlo sampling, N=100000, `p7_population_ci.csv`)

| Quantity | Value | 95% CI half-width |
|---|---|---|
| Sampled mean capsule diameter | 40.288 µm | **6.26e-8 m (63 nm)** |
| Sampled diameter CV | 0.2508 (target 0.25) | not separately reported this stage |
| Sampled D-t correlation | 0.594 (target 0.6) | not separately reported this stage |

The CI half-width on the mean (63 nm against a 40.3 µm mean, i.e. ~0.16%) is **numerical uncertainty**
from finite sampling, not parameter uncertainty — it would shrink further with more samples and is
already negligible next to the DG-01/DG-02 parameter bands above. This is a concrete, real illustration
of `UNCERTAINTY_TAXONOMY.md`'s claim that numerical uncertainty is subordinate to parameter uncertainty
in every quantity checked so far.

## Sobol closure as a reliability-of-the-analysis statement

First-order Sobol indices sum to **0.356** (`summary.txt`, Stage 6/10 real result). This means roughly
36% of the rupture-probability response variance is explained by additive single-parameter effects; the
remaining ~64% comes from interactions and higher-order terms (consistent with a total-order sum of
1.65, which is >1 precisely because of double-counted interaction terms). Practically: **no single
future measurement (not even DG-02 alone) would fully close the uncertainty** — the parameters interact,
and the model's own honest self-report is that additive intuition under-describes it by a wide margin.

## What Stage 8 does NOT claim
- No reliability index (e.g. a target probability-of-failure with a safety margin) is computed against
  any acceptance threshold — none was specified in `planning.md`, and inventing one would be exactly the
  kind of unjustified acceptance criterion this project's discipline forbids.
- No calibration was performed. No parameter was adjusted to bring any of the above into agreement with
  anything, because there is nothing (no experimental data) to calibrate against.
- The 95% CI reported is a Monte Carlo sampling interval on a population *statistic*, not a confidence
  interval on the physical parameters themselves (those remain admissible-interval bands, not confidence
  intervals, since they are not measured quantities with a sampling distribution).
