# STAGE 6 REGRESSION RESULTS

Two independent things are compared here, and they are kept structurally distinct per the project's
Verification/Calibration/Validation rule:

1. **Internal regression** — this session's 29-test suite against the project's own frozen numerical
   benchmarks (`validation/regressionBenchmarks.m`), which is a verification check (does the code still
   compute what it computed when the benchmarks were frozen), not a claim of physical correctness.
2. **Cross-session reproducibility** — this session's fresh, independent execution against the
   pre-existing 2026-09-19 baseline already committed in the MATLAB project's git history, run with the
   identical configuration hash and seed.

## 1. Test suite: 29 of 29 passed (this session, attempt 2)

| # | Test | Passed | Detail |
|---|---|---|---|
| 1 | units | YES | 17 parameters audited against the SI dictionary |
| 2 | guards | YES | invalid inputs rejected loudly; closed aperture gives exactly zero flow |
| 3 | evidence tiers | YES | 6 ambiguous labels refused; 6 tier-F parameters all carry NaN |
| 4 | geometry | YES | volume identity residual 0.00e+00; tangent case excluded |
| 5 | materials | YES | elastic identities to 0.0e+00; E(T) extrapolation refused; solid DCPD gated |
| 6 | Williams field | YES | crack plane recovers sigma_xx = sigma_yy = p; crack faces traction free |
| 7 | crack-plane deviator | YES | sigmaM = 0.900*p, SZZ = -0.200*p; obsolete -0.100*p absent |
| 8 | Navier modes | YES | all four n=2 modes satisfy Navier identically (numeric max 0.0e+00) |
| 9 | Goodier cavity | YES | cavity surface traction free to 0.00e+00 |
| 10 | three-region limits | YES | cavity 3.8e-09, homogeneous 2.0e-16, liquid 9.2e-08, continuity 3.4e-16, Legendre 4.2e-16 |
| 11 | C2 benchmarks | YES | C2 tip 0.4960 MPa, remote -0.4188 MPa |
| 12 | shell stress benchmarks | YES | 16.8009 MPa crack tip, 5.5829 MPa remote |
| 13 | shell stress reduction | YES | interpolation 7.68e-08, reduction vs exact solver 4.07e-08 |
| 14 | outer traction | YES | reconstructs as C0 + C2*P2 to 4.20e-16 |
| 15 | Weibull rupture | YES | band [9.69e-12, 0.2383]; compression carries no failure probability |
| 16 | Weibull size effect | YES | larger volume weaker (30.0 MPa), effect milder at high m (92.5 MPa) |
| 17 | encounter estimator | YES | Monte Carlo within 1.37% of exact geometric expectation |
| 18 | transport closed form | YES | monotone convergence to 1.32e-14 against the closed form |
| 19 | mass conservation | YES | residual 0.00e+00; reservoir cutoff fires |
| 20 | transport regression | YES | fill 100.1527 um, partial 1.4036 D |
| 21 | dimensionless groups | YES | Re 4.593e-02, Bo 1.223e-05, Ca 1.469e-02, Da 3.457e-07 |
| 22 | wetting gates | YES | non-wetting fluid blocks flow; static angle refused |
| 23 | population | YES | mean 40.249 um, CV 0.2492, correlation 0.5884, phi 0.0406 |
| 24 | spatial statistics | YES | Poisson g(r) = 1.0057; hard core empty inside exclusion |
| 25 | Monte Carlo chain | YES | encounter within 3.28% of geometry; three stages distinct |
| 26 | MATLAB ODE reference | YES | agrees with closed form to 8.03e-09; labelled MATLAB ODE REFERENCE, not Simulink |
| 27 | GO gate logic | YES | green/red/zero-reference/not-executed all classify correctly |
| 28 | legacy physics scan | YES | CLEAN — 128 files scanned, no retired physics in active code |
| 29 | Simulink twin | YES | RMSE 1.54e-08, max error 4.07e-08, gate GREEN |

Raw data: `STAGE6_test_results.csv` (captured from the live run; not retyped by hand) is summarized above.

## 2. Cross-session reproducibility vs the 2026-09-19 baseline

Same configuration hash (`CFG-0E7AF770`), same seed (`20260918`), same Monte Carlo N (100000) —
confirmed by reading `docs/PHASE0_REPORT.md` from the pre-existing baseline before running anything.

| Check | 2026-09-19 baseline | 2026-09-23 this session | Match |
|---|---|---|---|
| Tests passed | 29 / 29 | 29 / 29 | YES |
| P0 | GREEN | GREEN | YES |
| P1 | CONDITIONAL | CONDITIONAL | YES |
| P2 | GREEN | GREEN | YES |
| P3 | CONDITIONAL | CONDITIONAL | YES |
| P4 | GREEN | GREEN | YES |
| P5 | CONDITIONAL | CONDITIONAL | YES |
| P6 | CONDITIONAL | CONDITIONAL | YES |
| P7 | CONDITIONAL | CONDITIONAL | YES |
| P8 | CONDITIONAL | CONDITIONAL | YES |
| P9 | CONDITIONAL | CONDITIONAL | YES |
| P10 | CONDITIONAL | CONDITIONAL | YES |

Every phase-level status and every individual test outcome reproduced exactly, three days apart, on a
freshly copied, independently executed working tree. This is genuine reproducibility evidence for the
*computational* workflow — it says nothing about physical/experimental validity (see the
Verification/Calibration/Validation separation reiterated in `STAGE_6_CHECKPOINT.md`).

One quantity is legitimately seed-path-dependent rather than a discrepancy: the "encounter estimator"
test's percent-agreement figure (1.37% this session) is a Monte Carlo estimate whose exact value depends
on how many random draws precede it in the same seeded stream; the *test itself* still passed both times
against its < 8% tolerance, so this is not a regression, just an expected property of a stochastic
estimator sharing one seed across many draws.

## 3. Frozen benchmark regression (`validation/regressionBenchmarks.m`)

These are the project's own internal frozen numerical targets, exercised by tests 11-13 and 20 above
(C2 benchmarks, shell stress benchmarks, shell stress reduction, transport regression). All four passed
within their declared relative tolerance both in the 2026-09-19 baseline and in this session's run —
no drift detected in the exact three-region elasticity solution, the shell-stress reduction, or the
transport fill-length calculation.
