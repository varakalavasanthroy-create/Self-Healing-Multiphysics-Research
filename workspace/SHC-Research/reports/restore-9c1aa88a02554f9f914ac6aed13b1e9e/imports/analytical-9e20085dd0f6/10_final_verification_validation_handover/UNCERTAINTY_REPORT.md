# UNCERTAINTY REPORT — Stage 10

Per `planning.md`'s Stage 10 scope: uncertainty closure, sensitivity audit, reliability analysis. This
document is a closing synthesis of Stage 8's already-real work (`08_uncertainty_sensitivity_reliability/`)
plus the fresh Stage 10 GO-gate confirmation that uncertainty quantification closes GREEN. No new
uncertainty analysis was run this stage — Stage 8 already extracted the full detail from Stage 6's real
Phase 7/10 execution, and re-running it would duplicate already-real work.

## Uncertainty closure — GATE G, GREEN (reassembled, authoritative)

`goGate("GO_GATE_UNCERTAINTY", ...)` checks two closure conditions against Stage 6's real Phase 10
results:
- Sobol first-order closure (reference 1, tolerance 1)
- Sobol total-order closure (reference 1, tolerance 1.5)

Both conditions are satisfied — Gate G is **GREEN** in the reassembled final verdict (`finalGate_table.csv`,
this stage). This is a *closure check* (do the Sobol indices sum sensibly), not a claim that the input
uncertainty ranges themselves are experimentally justified — those ranges remain the DG-01/02/12/13/14/15
admissible intervals from `uncertaintyRegister.m`, unmeasured.

## Sensitivity audit (Stage 8's real Morris/Sobol results)

- **Rupture response**: `shellSigma0` dominant by Morris muStar; `shellWeibullM` dominant by Sobol
  total-order (**0.862**) — this is the single most decisive unmeasured parameter in the entire model.
- **Transport response**: `capsuleDiameter` dominant by Morris muStar (**0.960**).
- **Unresolved anomaly, still open, not smoothed over**: all three fluid properties (viscosity, surface
  tension, contact angle) show **exactly zero** Morris sensitivity on the transport response, despite
  entering the transport mobility equation directly. No unverified explanation is offered for this;
  it remains flagged as open in `08_uncertainty_sensitivity_reliability/SENSITIVITY_ANALYSIS.md` and is
  restated here as an unresolved item at project close-out, not resolved retroactively by this stage.

## Reliability analysis (Stage 8's real reliability framing)

Reliability is represented as the existing DG-01/DG-02 rupture-probability **band** (from
`ruptureProbability.m`), not as a calibrated reliability index — there is no measured failure data to
calibrate against. Stage 9's design maps (`map_loadRupture.csv`) show this band spanning **8.17e-11 to
0.334** at full configured load — nearly 10 orders of magnitude — which is the honest width of "reliable"
under this project's current evidence state, not a precision limitation of the numerical method.

A real 95% confidence interval was computed on the sampled mean capsule diameter: **6.26e-8 m**
(numerical/sampling uncertainty from N=100,000 Monte Carlo draws) — negligible compared to the
DG-01/DG-02 parameter-uncertainty band above. This illustrates the standing four-way distinction applied
throughout the project:

| Uncertainty type | Represented by | Magnitude here |
|---|---|---|
| MODEL | Equations themselves (verified, not validated) | Not separately quantified — see `VALIDATION_REPORT.md` |
| PARAMETER | DG-01/DG-02/DG-12/13/14/15 admissible intervals | Dominates — spans ~10 orders of magnitude on rupture probability |
| NUMERICAL | Monte Carlo sampling error (N=100,000) | Negligible — 95% CI on mean diameter = 6.26e-8 m |
| EXPERIMENTAL | Measurement uncertainty | Not applicable — no experimental data exist |

## Uncertainty status (per-module, not a single blanket claim)

- **Uncertainty-propagation machinery (LHS, Morris, Sobol)**: VERIFIED — closure gate GREEN, real Phase 7/10 execution.
- **Parameter uncertainty (the dominant contributor)**: CONDITIONAL — correctly propagated as bands, but
  the bands themselves are unmeasured (DG-01/02/12/13/14/15), not experimentally bounded.
- **Numerical/sampling uncertainty**: VERIFIED — negligible relative to parameter uncertainty, confirmed
  by a real computed 95% CI.
- **The fluid-property Morris-sensitivity anomaly**: OPEN — genuinely unresolved, explicitly not claimed
  as understood.
- **Reliability numbers used in Phase 10 design ranking**: NOT VALIDATED — every reliability figure
  quoted anywhere in this project traces back to this same unmeasured DG-01/DG-02 band.
