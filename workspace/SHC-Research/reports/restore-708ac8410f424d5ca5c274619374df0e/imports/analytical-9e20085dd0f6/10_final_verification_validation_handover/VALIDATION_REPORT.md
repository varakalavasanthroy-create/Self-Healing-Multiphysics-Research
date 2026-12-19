# VALIDATION REPORT — Stage 10

Per `planning.md`'s Stage 10 scope: validation "where data exists" against experimental, FEA, CFD,
literature, and Simulink comparisons. Validation is kept structurally and terminologically separate from
verification (see `VERIFICATION_REPORT.md`) throughout — a green verification gate never implies physical
validation.

## 1. Simulink comparison — VALIDATED (dynamic-twin internal consistency)

A programmatically-built Simulink model (75 blocks, `buildSelfHealingSimulinkModel.m`) was built and
simulated fresh both at Stage 6 and again this stage (Stage 10's own re-run). Result: **RMSE 1.54e-08,
max error 4.07e-08, gate GREEN**, identical both times. This validates that the dynamic Simulink
architecture reproduces the static/dynamic MATLAB response — a genuine second implementation of the same
model, not a repeat of the same code path. It does **not** validate the model against physical reality;
both MATLAB and Simulink encode the same equations.

## 2. FEA comparison — PARTIAL, explicitly not ANSYS (independent numerical cross-check only)

Stage 7 ran a genuine independent numerical method — MATLAB's own PDE Toolbox, axisymmetric FEA,
solving the same 3-region elasticity problem via a different discretization (deviatoric/hydrostatic
superposition to avoid volumetric locking). Result: **peak shell stress agrees to 0.476% relative
difference** across 4 converged mesh levels. Self-labeled in the source project's own documentation as
"NOT ANSYS validation" — it demonstrates numerical-method independence (finite element vs. exact
analytical/semi-analytical solution), not solver independence or experimental validation. **No ANSYS
solution has ever been run** — the solver is not installed in this environment. An independent APDL
input deck (geometry, materials, loading, mesh-convergence plan) has been exported and is ready to run if
ANSYS becomes available (`ANSYS_CFD_STATUS.md`, Stage 7).

## 3. CFD comparison — NOT EXECUTED

No CFD solver is installed in this environment. A solver-neutral transport case specification
(`transport_case.json`) has been exported and is ready to run if a CFD solver becomes available. **No CFD
solution has ever been computed** for this project — the transport model's only independent numerical
check is the MATLAB ODE-reference integration (agrees to 8.03e-09, Stage 6), which is an independent
*integration method* within MATLAB, not an independent *solver*.

## 4. Literature comparison — PARTIAL (qualitative, machine-extracted, honestly limited)

Stage 1's full-corpus literature work (39 papers, tiered depth) independently corroborates 8 of the
codebase's own 10 literature citations (`literatureEvidenceDatabase.m`/`parameterEvidenceTable.m`, Stage 2
finding) — this validates the model's *parameter provenance*, not its predictions. Stage 6's addendum
literature-validation pass additionally cross-checked qualitative model behavior (brittle-shell rupture
criterion consistency, crack/healing-agent placement schematics) against the corpus using
machine-extracted figure captions and axis labels, because PDF page rendering (`pdftoppm`/poppler-utils)
was unavailable in this environment — this limitation was disclosed explicitly rather than worked around
or silently skipped (`06_computational_workflow/LITERATURE_VALIDATION.md`). No quantitative
graph-digitization comparison against literature curves was possible for the same reason. No crack-growth
law applicable to this exact material system was found in the reviewed literature at the depth searched
— per the user's own confirmed decision, the crack is therefore modeled as a fixed boundary condition
(Assumption A-06), not as a fitted or invented growth law.

## 5. Experimental comparison — NOT AVAILABLE

**No experimental data exist** for any of the six tier-F data gaps that gate this project's absolute
predictions:

| Gap | What | Blocks |
|---|---|---|
| DG-01 | Shell tensile strength (sigma0) | Deterministic rupture prediction |
| DG-02 | Shell Weibull modulus (m) | THE decisive unknown — Sobol total-order ~0.86 |
| DG-12 | DCPD surface tension | Transport numbers remain working points |
| DG-13 | DCPD contact angle on cured epoxy | Transport numbers remain working points |
| DG-14 | Pure DCPD viscosity (binary-mixture data only) | Transport numbers remain working points |
| DG-15 | Shell thickness population statistics (N=1 SEM) | Thickness spread is a sensitivity input, not measured |

An experimental validation plan specifying the experiments that would close these gaps already exists in
the source project (`experimental/experimentalValidationPlan.m`) but has never been executed — there is
no experimental capability in this project's environment, and none was fabricated or simulated as a
substitute.

## Final GO-gate validation verdict (reassembled, authoritative — see `VERIFICATION_REPORT.md` for why
## this differs from Phase 9's own pre-Phase-10 snapshot)

| Gate | Status |
|---|---|
| D — ANSYS validation | **NOT EXECUTED** |
| E — CFD validation | **NOT EXECUTED** |
| F — Experimental validation | **NOT EXECUTED** |

**INDEPENDENT NUMERICAL STATUS: NOT EXECUTED. EXPERIMENTAL STATUS: NOT AVAILABLE.** (verbatim from
`master.final.overallNote`, `finalStatus.txt`, this stage's fresh extraction) — these are reported
separately from the GREEN computational status and never merged with it: a simulation is not an
experiment, and a second numerical method within the same simulation environment is not an independent
solver.

## Validation status (per-module, not a single blanket claim)

- **Simulink dynamic response**: VALIDATED (against MATLAB — an internal cross-implementation, not an
  external physical validation).
- **Elasticity/shell-stress solution**: PARTIALLY VALIDATED (independent FEA method agrees to 0.476%;
  no ANSYS, no experiment).
- **Transport/release**: NOT VALIDATED (no CFD, no experiment; only an internal ODE cross-check exists).
- **Rupture probability, healing coverage, and every Phase 10 design ranking**: NOT VALIDATED — every
  absolute number is a working point or a band under a verified-but-unvalidated model, per the source
  code's own repeated statement.
- **Literature-based parameter provenance**: PARTIALLY VALIDATED (8/10 citations independently
  corroborated; qualitative-only cross-check of model behavior against the corpus).
- **Project-wide status**: **CONDITIONAL** — validated only where an independent implementation exists
  (Simulink, PDE-Toolbox FEA), NOT VALIDATED everywhere an experiment or independent solver would be
  required and none exists.
