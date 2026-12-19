# STAGE 8 CHECKPOINT — UNCERTAINTY, SENSITIVITY & RELIABILITY

Status: **REAL DATA EXTRACTED AND FORMALIZED, HONEST GAPS FLAGGED. Stage 8 approval NOT YET GRANTED —
awaiting your review. Stage 9 NOT started.**

## WHAT WAS REVIEWED FIRST
`planning.md`'s Stage 8 section (objective; the LHS/Monte Carlo/Sobol/Morris/propagation/distributions/
correlation/reliability/CI/ranking checklist; the four-way MODEL/PARAMETER/NUMERICAL/EXPERIMENTAL
uncertainty taxonomy requirement; the "never present a sensitivity result as experimental evidence"
rule). Stage 7's checkpoint and commit `c654546`. Current git state of all three repositories, verified
directly via `git status`/`git log`, not from environment metadata.

## WHAT THIS STAGE ACTUALLY DID
No new MATLAB simulation was run. Stage 6's Phase 7 and Phase 10 (`master.p7`, `master.p10` inside
`STAGE6_master.mat`) already genuinely executed Latin-hypercube-based uncertainty propagation, Sobol
first/total-order decomposition, Morris screening (on both the rupture and transport responses),
distribution-shape sensitivity, and correlation sensitivity — all of it real, from the batch run
reported in `06_computational_workflow/EXECUTION_LOG.md`. Stage 8's job was to **extract the full detail
underlying those already-real headline numbers** (which Stage 6's own docs only summarized), classify
every uncertainty source into the required four-way taxonomy, and report reliability/CI results
honestly scoped. This is reuse, not fabrication, and not a re-run of unchanged computation.

## REAL RESULTS (full detail, not previously reported at this depth)

- **Sobol** (rupture response): shellWeibullM dominant (total-order 0.862), shellSigma0 second (0.597),
  shellE exactly inert (0). First-order sum 0.356 (closure), total-order sum 1.651 (real interaction
  effect, not an error). See `SENSITIVITY_ANALYSIS.md`.
- **Morris** (rupture): shellSigma0 highest by muStar (0.0444); five parameters exactly inert.
- **Morris** (transport): capsuleDiameter highest by muStar (0.960), shellThickness second (0.557); all
  three fluid properties and both Weibull parameters exactly inert.
- **Correlation sensitivity**: the Gaussian-copula injection mechanism recovers requested correlations
  of 0/0.3/0.6/0.9 to within ~0.01 across the board — verifies the modeling code, not the true value.
- **Distribution-shape sensitivity**: normal/lognormal/gamma families agree on the mean but diverge
  ~18% at the 99.9th percentile of capsule diameter — a real, quantified model-form uncertainty.
- **Reliability**: the existing rupture-probability BAND (`ruptureProbability.m`, swept over the full
  admissible DG-01/DG-02 space) remains this project's honest reliability statement; the Monte Carlo
  chain's point values (encounter 0.102, rupture-given-encounter 0.0114, coverage 0.0002) are single
  points inside that band, not the band itself.
- **Confidence intervals**: real 95% CI half-width on the sampled mean diameter is 6.26e-8 m against a
  40.29 µm mean (~0.16%) — genuine numerical uncertainty, negligible next to parameter uncertainty.

## HONEST, UNRESOLVED OBSERVATION (not smoothed over)
The Morris transport screening reports **exactly zero** sensitivity for all three fluid properties
(viscosity, surface tension, contact angle), which is physically surprising given these enter the
transport mobility directly (`A = gamma*cos(theta)*k/(12*mu)`). This is reported as-is in
`SENSITIVITY_ANALYSIS.md` rather than explained away — a plausible cause (e.g. the Morris register or
trajectory design for this specific response index not perturbing those parameters) was not verified
this stage and is flagged as an open item for whoever next touches Phase 10's uncertainty register.

## VERIFICATION vs VALIDATION vs CALIBRATION
- **Verified**: the correlation-injection mechanism reproduces its target correlation; the Sobol/Morris
  computations are internally consistent (both independently rank shellSigma0 and shellWeibullM as the
  two dominant rupture-response parameters).
- **Validated**: nothing — no experimental data exist for any comparison.
- **Calibrated**: nothing — no parameter was adjusted based on any result in this document.

## FILES CREATED
`08_uncertainty_sensitivity_reliability/`: `UNCERTAINTY_TAXONOMY.md`, `SENSITIVITY_ANALYSIS.md`,
`RELIABILITY_AND_CONFIDENCE_INTERVALS.md`, `STAGE_8_CHECKPOINT.md` (this file), plus real extracted
evidence CSVs (`p7_*.csv`, `p10_*.csv`, `summary.txt`).

## FILES MODIFIED
`00_governance/PROJECT_POSITION_TRACKER.md` only.

## SOURCE-PROJECT INTEGRITY (verified via git, not assumed)
All extraction happened by reading the already-saved `STAGE6_master.mat` in the non-destructive working
copy `C:\Users\vasan\shm_stage6`; no new phase execution, no source-project access at all this stage.
MATLAB source project: zero modified tracked files, commit unchanged at `421862c`. Antigravity project:
same 21 pre-existing paths, mtimes unchanged since 2026-09-15/16.

## BLOCKERS
- No experimental data exist for any of the six data gaps — unchanged, not addressed by this stage.
- Sobol/Morris estimator noise (sampling error in the sensitivity indices themselves) was not separately
  quantified this stage — a further-work item, not a fabricated number.
- The fluid-property Morris anomaly noted above is unresolved.

## NEXT-STAGE REQUIREMENTS
Per the hard-gate rule, Stage 9 (Optimization & Engineering Design) does not begin until you review this
checkpoint and explicitly approve. Note: Phase 10's `designOptimization.m`/`designMaps.m` already exist
and were exercised in Stage 6 — Stage 9 would formalize/extend that under its own explicit scope, not
duplicate it silently, exactly as Stage 8 did for the existing Sobol/Morris work.

---

**Stage 8 is complete: real Stage 6 Phase 7/10 uncertainty and sensitivity data extracted in full
detail, classified into the required four-way taxonomy, reliability and confidence intervals reported
with their true scope stated, and one genuine anomaly flagged rather than hidden. Awaiting explicit
approval for Stage 9.**
