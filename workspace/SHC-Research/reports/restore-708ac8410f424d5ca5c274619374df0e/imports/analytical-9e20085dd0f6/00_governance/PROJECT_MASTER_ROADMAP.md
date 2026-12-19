# PROJECT MASTER ROADMAP

## Self-Healing Microcapsule Research + MATLAB Integration Project

Source of authority: `planning.md`. This file transcribes that roadmap into the integrated project itself so it does not depend on chat history. See `NUMBERING_AND_SCOPE_CONVENTIONS.md` for how "Stage" relates to "MATLAB Phase" and "Antigravity Phase" — read that first if anything below seems to number-collide.

There are **exactly 10 main development stages**. Pre-Stage 0 and Pre-Stage 0.5 (below) are completed preparatory checkpoints, not additional stages. Stage 10 is final — no Stage 11/12.

---

## PRE-STAGE 0 — Environment / Path / Tool / Repository Audit — COMPLETE

Baseline inventory of both source projects, the research PDF library, MATLAB environment, and the installed tool ecosystem. See `audit_stage0/STAGE_0_BASELINE_AUDIT.md` (outside this project folder, alongside the source folders).

## PRE-STAGE 0.5 — Git Preservation Checkpoint — COMPLETE

The MATLAB project (`matlab\SelfHealingMicrocapsule_PHASE0_PHASE10_v2`) had no version control. Initialized Git, single preservation commit `421862c` ("preservation checkpoint: pre-stage1 research integration"), branch `master`, working tree clean at time of commit. The Antigravity project already had its own Git history (branch `feature/phase4-implementation`) and was left untouched, including its uncommitted work.

---

## STAGE 1 — RESEARCH & SCIENTIFIC EVIDENCE

**Objective:** Build the authoritative literature evidence base.

**Activities:** Process the 39 research PDFs; extract metadata, equations, parameters, experimental data, material properties, assumptions, limitations, validation evidence; identify conflicting literature values; establish source-page provenance; build literature-to-equation and literature-to-parameter traceability.

**Core outputs:** `RESEARCH_PAPER_REGISTER`, `SCIENTIFIC_EVIDENCE_REGISTER`, `EQUATION_REGISTER`, `PARAMETER_DATABASE`, `LITERATURE_CONFLICT_REGISTER`, `PDF_EXTRACTION_QC`.

No major MATLAB scientific rewrite occurs before this evidence base is established.

**Status: IN PROGRESS.** See `PROJECT_POSITION_TRACKER.md` and `STAGE_1_CHECKPOINT.md` for exactly what has and hasn't happened yet.

## STAGE 2 — SCIENTIFIC MODEL AUDIT

**Objective:** Determine whether the existing scientific model (in the MATLAB project) is physically and mathematically defensible.

**Audit targets:** governing equations, constitutive models, fracture mechanics, capsule mechanics, matrix mechanics, capsule-matrix interaction, rupture criteria, release model, transport model, healing model, probability model, scaling relationships, assumptions, boundary/initial conditions, units, dimensional consistency.

**Per-equation questions:** literature supported? dimensionally valid? physically appropriate? numerically stable? applicable to this geometry/material? validated?

**Classification labels:** KEEP / CORRECT / REPLACE / REMOVE / NEEDS EXPERIMENT / NEEDS FEA / NEEDS CFD / UNSUPPORTED.

No MATLAB implementation is modified in this stage unless explicitly authorized by the stage gate.

**Status: NOT STARTED.**

## STAGE 3 — SCIENTIFIC SOFTWARE ARCHITECTURE

**Objective:** Design the final research-grade computational architecture before major implementation.

**Define:** modules, interfaces, data contracts, units, configuration system, parameter objects, material database, geometry database, literature-provenance linkage, validation/UQ/experiment/FEA/CFD/Simulink interfaces, logging, testing, reproducibility.

**Pipeline separation:** INPUTS → PHYSICS → NUMERICAL SOLVER → VALIDATION → UQ → OPTIMIZATION → REPORTING.

**Status: NOT STARTED.**

## STAGE 4 — RESEARCH-BACKED MATLAB CORE

**Objective:** Implement the scientifically audited equations and models in MATLAB.

**Activities may include:** rewriting unsupported equations, correcting unit inconsistencies and numerical algorithms, implementing research-backed constitutive models, improving solver stability, implementing fracture mechanics / shell mechanics / release / transport / healing / probability chains / parameter provenance.

Every scientific function must trace back to a Research source, Equation ID, Parameter ID, and Assumption ID. No equation is implemented without documented scientific provenance.

**Status: NOT STARTED.**

## STAGE 5 — CODEBASE INTEGRATION

**Objective:** Create one controlled integrated project from the Antigravity multi-agent project + the Claude MATLAB project + the research evidence system + the tool ecosystem, at `claude_code project` (this folder). Integration is non-destructive — both original source projects remain preserved and unmodified.

**Integrate:** multi-agent orchestration, research evidence, MATLAB code, tests, reports, configuration, prompts, agent definitions, scientific databases, reproducibility infrastructure.

**Required artifact:** an integration matrix (SOURCE / DESTINATION / PURPOSE / DUPLICATE? / AUTHORITATIVE VERSION / ACTION) — no blind copying of duplicate files.

**Status: NOT STARTED.** (Note: this governance folder and `01_literature/` are early scaffolding toward this destination, not Stage 5 itself.)

## STAGE 6 — COMPLETE COMPUTATIONAL WORKFLOW

**Objective:** Implement and connect the complete computational workflow, incorporating the existing MATLAB computational phases (MATLAB Phase 0 → Phase 10). The exact phase mapping must be derived from the actual existing project, not assumed — see the confirmed MATLAB phase-by-phase file listing in `STAGE_1_CHECKPOINT.md`'s appendix / the Pre-Stage 0 baseline audit.

**Integrate:** preprocessing, geometry, material properties, mechanics, crack interaction, rupture, release, transport, healing, scaling, system-level calculations, reporting. Controlled regression tests run only after implementation changes are complete.

**Status: NOT STARTED.**

## STAGE 7 — MULTIPHYSICS & INDEPENDENT VALIDATION

**Objective:** Connect the analytical/MATLAB framework to independent physics tools — Simulink (dynamic system model, solver comparison, independent implementation), FEA (single-capsule mechanics, shell stress, matrix interaction, stress concentration, rupture location, deformation), CFD (release transport, crack filling, fluid movement, pressure, viscosity, capillary effects).

**Important distinctions to maintain:** Verification ≠ Validation. Validation ≠ Calibration. A simulation running is not a validation claim. Every external method needs an explicit objective, setup, assumptions, boundary conditions, mesh/convergence info, comparison metric, and acceptance criterion.

**Status: NOT STARTED.**

## STAGE 8 — UNCERTAINTY, SENSITIVITY & RELIABILITY

**Objective:** Quantify the effect of uncertain inputs and model assumptions.

**Methods where justified:** Latin Hypercube Sampling, Monte Carlo, Sobol sensitivity, Morris screening, uncertainty propagation, parameter distributions, correlation analysis, reliability analysis, confidence intervals, sensitivity ranking.

**Must separate:** MODEL UNCERTAINTY / PARAMETER UNCERTAINTY / NUMERICAL UNCERTAINTY / EXPERIMENTAL UNCERTAINTY. A sensitivity result is never presented as experimental evidence.

**Status: NOT STARTED.**

## STAGE 9 — OPTIMIZATION & ENGINEERING DESIGN

**Objective:** Use the validated computational framework for engineering design exploration.

**Potential methods:** DOE, LHS design space, grid search, Bayesian optimization, Gaussian process regression, NSGA-II, `gamultiobj`, Pareto-front analysis, constrained optimization (`fmincon`), surrogate modeling.

**Potential design variables:** capsule diameter, shell thickness, capsule concentration/spacing, material properties, healing conditions, crack parameters, geometry.

**Potential objectives:** healing efficiency, rupture probability, material integrity, mass fraction, healing time, mechanical recovery, cost, reliability.

An unvalidated model's optimization result is never presented as experimentally demonstrated.

**Status: NOT STARTED.**

## STAGE 10 — FINAL VERIFICATION, VALIDATION & HANDOVER

**Objective:** Close the entire project scientifically and computationally.

**Software verification:** unit/integration/regression tests, numerical convergence, reproducibility checks.
**Scientific verification:** dimensional analysis, limiting cases, analytical benchmarks, independent implementations.
**Validation (where data exists):** experimental, FEA, CFD, literature, Simulink comparisons.
**Uncertainty:** closure, sensitivity audit, reliability analysis.
**Reproducibility:** environment record, versions, Git commit, source hashes, data provenance, execution logs.

**Documentation to produce:** `FINAL_PROJECT_REPORT`, `SCIENTIFIC_MODEL_REPORT`, `VALIDATION_REPORT`, `VERIFICATION_REPORT`, `UNCERTAINTY_REPORT`, `USER_GUIDE`, `DEVELOPER_GUIDE`, `REPRODUCIBILITY_GUIDE`.

**Final project status must be one of:** VERIFIED / PARTIALLY VERIFIED / VALIDATED / NOT VALIDATED / CONDITIONAL / BLOCKED — per module, not as a single blanket claim if modules differ in evidence state.

**Status: NOT STARTED.**

---

## Stage-Gate System (mandatory)

Every stage ends with a `STAGE_X_CHECKPOINT.md` in this folder, containing: OBJECTIVE, WORK COMPLETED, FILES CREATED, FILES MODIFIED, TOOLS USED, TOOLS NOT USED, EQUATIONS ADDED, PARAMETERS ADDED, TESTS PERFORMED, RESULTS, LIMITATIONS, OPEN ISSUES, RISKS, EVIDENCE STATUS, NEXT-STAGE REQUIREMENTS. Then STOP — do not auto-advance.

## Tool Ecosystem Governance

The project has a large ecosystem of cloned/installed tools (~30 items: Claude Code-native plugins/skills, global CLIs, locally cloned repos, and a PDF/scientific-document toolchain). None is assumed operational merely because it is installed or cloned — see `PLUGIN_CAPABILITY_AUDIT.md` for the full verified-status table (using the PRESENT/INSTALLED/OPERATIONAL/PARTIALLY FUNCTIONAL/BLOCKED/NOT VERIFIED/REFERENCE ONLY vocabulary and L0-L5 verification levels), `TOOL_USAGE_LOG.md` for exactly what was run and when, `AGENT_ROLE_MATRIX.md` for the agency-agents (279 personas) selection policy, and `TOOL_TOKEN_STRATEGY.md` for the context/token-optimization tool policy. A rough per-stage tool priority map (capability map, not a mandate to use everything):

| Stage | Likely-relevant tools |
|---|---|
| 1 | PyMuPDF4LLM (verified primary), anydoc (verified operational, not yet used on a project PDF), PDF-Extract-Kit/MinerU (blocked), pdffigures2 (blocked) |
| 2 | MATLAB MCP (verified), Symbolic Math Toolbox (confirmed installed), Code Reviewer persona |
| 3 | `claude-context` (candidate, not yet smoke-tested), Git tooling |
| 4 | MATLAB MCP, testing/code-review personas, `rtk` (verified operational) for output reduction |
| 5 | Git, `agency-agents`, `claude-task-master` (installed, not smoke-tested) |
| 6 | MATLAB MCP, Simulink, PDE Toolbox, Parallel Computing Toolbox (all confirmed installed) |
| 7 | FEA/CFD interfaces (not yet connected to anything), Simulink |
| 8 | Statistics and Machine Learning Toolbox (confirmed installed), UQ-focused persona |
| 9 | Optimization Toolbox, Global Optimization Toolbox (both confirmed installed) |
| 10 | Testing, Git, Technical Writer persona, reproducibility tooling |

## Hard Gate Rule

Stage 1 → approval → Stage 2 → approval → ... → Stage 10. Never skip a stage silently. Never perform Stage N+1 work while Stage N awaits approval.

## Final Rule

> There are exactly 10 main project development stages: Stage 1 through Stage 10.
> Pre-Stage 0 and Pre-Stage 0.5 are completed preparatory checkpoints, not additional development stages.
> MATLAB Phase 0–10 and Antigravity Phase 0–4c are separate computational numbering systems and must never be confused with the master Stage 1–10 workflow, nor with each other.
