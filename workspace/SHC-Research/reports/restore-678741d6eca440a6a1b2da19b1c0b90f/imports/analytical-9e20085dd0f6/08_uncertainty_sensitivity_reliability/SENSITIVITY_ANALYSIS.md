# SENSITIVITY ANALYSIS — Stage 8

All numbers below are **model-derived, not experimental evidence** (`planning.md`'s explicit Stage 8
warning). They quantify how the model's own outputs respond to inputs whose *values* are uncertain —
they say nothing about whether the model matches physical reality.

Source: real Phase 10 execution already performed in Stage 6 (`master.p10`, from the genuine MATLAB
batch run reported in `06_computational_workflow/EXECUTION_LOG.md`), extracted in full detail this
stage (not re-run — the underlying computation is unchanged; only the reporting is new). Raw data:
`p10_sobol.csv`, `p10_morris.csv`, `p10_morrisTransport.csv`, `p7_correlationSensitivity.csv`,
`p7_distributionShapeSensitivity.csv`.

## Sobol sensitivity (rupture-probability response)

| Parameter | First-order | Total-order |
|---|---|---|
| **shellWeibullM** | 0.2829 | **0.8620** |
| shellSigma0 | 0.0588 | 0.5974 |
| capsuleDiameter | 0.0023 | 0.1013 |
| shellThickness | 0.0119 | 0.0898 |
| shellE | 0 | 0 |

- First-order sum: **0.356** (this is the project's own reported "Sobol closure").
- Total-order sum: 1.651 (>1 is expected and normal — it reflects real interaction/higher-order effects
  among parameters, not an error).
- **Interpretation**: shellWeibullM (the unmeasured Weibull modulus, DG-02) is the single most
  influential parameter on rupture probability by a wide margin, exactly as documented at every prior
  stage — **this is the decisive missing experiment**, not a new finding, but now with the full
  quantitative table rather than only the headline number.
- shellE (matrix elastic modulus) shows **exactly zero** sensitivity for this response — consistent
  with the analytical model's own structure (elastic modulus sets deformation, not the scale-invariant
  stress-concentration coefficient that drives rupture in this formulation).

## Morris screening — rupture-probability response

| Parameter | mu | muStar | sigma |
|---|---|---|---|
| shellSigma0 | -0.0444 | **0.0444** | 0.1181 |
| shellWeibullM | -0.0331 | 0.0331 | 0.0593 |
| shellThickness | 0.0181 | 0.0181 | 0.0525 |
| capsuleDiameter | 0.0122 | 0.0126 | 0.0396 |
| shellE, crackApertureScale, fluid properties (3) | 0 | 0 | 0 |

Morris ranks shellSigma0 highest here (by muStar, the correct ranking statistic, since mu alone can
cancel effects of opposite sign) — a mild reordering relative to Sobol's shellWeibullM-first ranking,
which is expected: Morris screens local elementary effects across a coarser trajectory design, while
Sobol integrates the full variance decomposition. Both agree on the same two dominant parameters
(shellSigma0, shellWeibullM) and the same five inert ones.

## Morris screening — transport response

| Parameter | mu | muStar | sigma |
|---|---|---|---|
| **capsuleDiameter** | 0.9598 | **0.9598** | 0.3324 |
| shellThickness | -0.5571 | 0.5571 | 0.1139 |
| crackApertureScale | -0.1828 | 0.1828 | 0.0475 |
| shellSigma0, shellWeibullM, shellE, fluidViscosity, fluidSurfaceTension, fluidContactAngleDeg | 0 | 0 | 0 |

**Honest observation, not smoothed over**: the fluid properties (viscosity, surface tension, contact
angle) show *exactly zero* Morris sensitivity for the transport response in this run, which is
physically surprising for a capillary-lubrication transport model where these properties enter the
governing mobility `A = gamma*cos(theta)*k/(12*mu)` directly. This is flagged as a genuine, unresolved
observation in `STAGE_8_CHECKPOINT.md`'s limitations — not explained away, since doing so without
re-deriving the actual Morris trajectory/register construction would itself be an unverified claim.

## Correlation sensitivity (diameter-thickness copula)

| Requested correlation | Recovered (sampled) correlation |
|---|---|
| 0.0 | -0.0013 |
| 0.3 | 0.2902 |
| 0.6 | 0.5889 |
| 0.9 | 0.8954 |

The Gaussian-copula correlation injection mechanism recovers its requested value closely across the
full range tested — this **verifies the correlation-modeling code**, not the correlation's true physical
value (`correlationDt = 0.6` remains an unmeasured, user-supplied sensitivity input, per
`UNCERTAINTY_TAXONOMY.md`).

## Distribution-shape sensitivity (capsule diameter, p99.9)

| Family | Mean (m) | p95 (m) | p99 (m) | p99.9 (m) |
|---|---|---|---|---|
| Normal | 4.0280e-5 | 5.6813e-5 | 6.3592e-5 | 7.1287e-5 |
| Lognormal | 4.0278e-5 | 5.8590e-5 | 6.9299e-5 | 8.3967e-5 |
| Gamma | 4.0280e-5 | 5.8151e-5 | 6.7331e-5 | 7.8233e-5 |

Means agree to within 0.01% across families (as expected, since all three are fit to the same target
mean), but the **99.9th-percentile tail spans 7.13-8.40 µm, an 18% spread** depending purely on the
assumed distribution *family* — a genuine model-form uncertainty (not a parameter value), consistent
with `UNCERTAINTY_TAXONOMY.md`'s classification of distribution shape as MODEL uncertainty.

## Sensitivity ranking (combined, informal)
1. **shellWeibullM** (DG-02) — dominant for rupture, by Sobol total-order.
2. **shellSigma0** (DG-01) — dominant for rupture, by Morris muStar; second by Sobol.
3. **capsuleDiameter** — dominant for transport (Morris muStar 0.96).
4. **shellThickness** — second for transport.
5. **crackApertureScale** — third for transport.
6. shellE and all three fluid properties — inert for the responses actually screened.

This ranking is unchanged from Stage 6/7's own reporting; Stage 8's contribution is the full underlying
table, the explicit Sobol/Morris cross-check, and the honest flag on the fluid-property anomaly above.
