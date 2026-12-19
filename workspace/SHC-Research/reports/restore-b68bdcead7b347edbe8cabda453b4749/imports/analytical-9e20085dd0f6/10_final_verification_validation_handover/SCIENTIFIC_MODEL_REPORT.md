# SCIENTIFIC MODEL REPORT — Stage 10

Closing synthesis of the physical model itself: what it represents, what evidence backs each part, and
where the evidence runs out. This document does not repeat the numerical results already reported in
Stages 6-9; it states what the *model* is and is not, per `planning.md`'s Stage 10 requirement to close
the project "scientifically."

## The physical problem

When a Mode-I crack propagates through an epoxy matrix containing DCPD-filled PMMA microcapsules, the
model answers five linked questions (unchanged since Stage 0/Phase 0, restated here as the final
scientific summary):

1. **What loading reaches the shell?** — Williams asymptotic crack field → exact 3-region elasticity
   (liquid core / PMMA shell / infinite epoxy matrix), solved directly with no interpolation.
2. **Does the shell rupture?** — Maximum principal tensile stress vs a two-parameter Weibull failure
   criterion (brittle-shell criterion; von Mises used only as a diagnostic, never the rupture decision).
3. **How much agent is released?** — Aperture-dependent release fraction at the local crack opening.
4. **How far does the agent travel?** — Capillary-driven lubrication flow along a tapered LEFM crack,
   with a distributed (not lumped) flow resistance and a hard finite-reservoir cutoff.
5. **What is the macroscopic healing coverage?** — Monte Carlo over a correlated capsule population,
   propagating encounter, rupture, release and transport jointly (not as independent marginals).

## Evidence tiers underlying the model (from Phase 0, restated as the Stage 10 close-out)

| Tier | Meaning | Status this project |
|---|---|---|
| A-C | Usable evidence (literature-backed or measured) | matrixE, matrixNu, matrixKIc, shellE, shellNu, capsuleDiameter — all traced to source literature (Stage 1 full-corpus traceability); shellE/shellNu/capsuleDiameter upgraded to VERIFIED_FROM_SOURCE at Stage 1.7 |
| D-F (data gaps) | Genuinely unmeasured; sensitivity-only by construction, carry NaN | shellSigma0 (DG-01), shellWeibullM (DG-02), fluidSurfaceTension (DG-12), fluidContactAngleDeg (DG-13), fluidViscosity (DG-14), shell-thickness population statistics (DG-15) |

Tier-F parameters never carry a deterministic value anywhere in the active codebase
(`validateEvidenceTable.m` enforces this structurally, confirmed still true by the fresh Stage 10 test
re-run — see `VERIFICATION_REPORT.md`).

## What is VERIFIED (internally self-consistent, reproduces its own equations and limits)

- The exact 3-region elasticity solution satisfies the Navier equations identically (symbolic residual
  0.0 to machine precision) and all 5 limiting cases (homogeneous, rigid core, cavity, thin shell, thick
  shell) converge as expected (Phase 4 / Stage 6).
- The corrected crack-plane deviator (`S_zz = (4nu-2)/3 * p = -0.200p` at nu=0.35) is enforced by a
  regression test that explicitly rejects the retired `-0.100p` value.
- The distributed transport-resistance integral, the finite-reservoir mass ledger (residual 0.0), and the
  non-wetting gate are all internally verified against closed-form references (Phase 6 / Stage 6).
- An independent MATLAB PDE Toolbox axisymmetric FEA cross-check of the shell-stress solution agrees to
  0.476% relative difference across 4 converged mesh levels (Stage 7) — explicitly **not** an ANSYS
  validation, but a genuine second numerical method against the same physics.
- A programmatically-built Simulink dynamic twin reproduces the MATLAB static/dynamic response to
  RMSE 1.54e-08 (Stage 6/7).

## What is NOT VALIDATED (no comparison against independent physical reality exists)

- **No ANSYS solution exists** (solver not installed in this environment) — an independent APDL deck with
  geometry/materials/loading and a mesh-convergence plan has been exported and is ready to run, but
  nothing has been solved against it.
- **No CFD solution exists** (solver not installed) — a solver-neutral transport case specification has
  been exported, nothing solved.
- **No experimental data exist** for any of the six tier-F parameters (DG-01, DG-02, DG-12, DG-13, DG-14,
  DG-15). Every rupture probability, transport time, and coverage number in this project is therefore a
  band or a working point under a verified model, never an experimentally demonstrated prediction.

## Literature grounding vs. the model's own claims

Stage 1's full-corpus traceability work (39 papers, tiered depth) independently corroborates 8 of the
codebase's own 10 literature citations in `literatureEvidenceDatabase.m`/`parameterEvidenceTable.m`
(Stage 2 finding). Stage 6's addendum literature-validation pass cross-checked model behavior
(brittle-shell rupture criterion, qualitative crack/healing-agent placement) against the corpus using
machine-extracted figure captions and axis labels (PDF page rendering was unavailable in this
environment; this limitation was disclosed rather than worked around). No crack-growth law was found in
the literature applicable to this material system at the reviewed depth — the project therefore treats
the crack as a fixed boundary condition (Assumption A-06), not as a modeled growth process, per the
user's own confirmed decision on this exact question.

## Assumptions carried into the final model (from `assumptionRegister.m`, still active)

The 12 declared modelling assumptions (A-01 through A-12) are unchanged since Phase 0 and remain in
force at Stage 10 close-out — none were altered, relaxed, or silently dropped during Stages 6-9. Notably:
A-02 (inviscid liquid core, G=0), A-06 (crack depth = capsule diameter), and the others documented in
`phase0/assumptionRegister.m` all still hold as stated.

## Final scientific-model status

**VERIFIED, NOT VALIDATED, NOT CALIBRATED** — consistent with the model's own source-code statement
(`designOptimization.m`'s validityNote, `finalGoGate.m`'s question-8 answer): the model is the optimum
*of itself*, useful for design exploration and relative ranking, not for an absolute physical prediction
until the six tier-F data gaps are closed experimentally (see `experimental/experimentalValidationPlan.m`,
already specified, never executed — no experimental capability exists in this project's environment).
