# DEVELOPER GUIDE — Stage 10

For someone extending or modifying the MATLAB self-healing microcapsule digital twin, or this
`claude_code project` governance layer around it. Summarizes the source project's own `AGENTS.md` (the
canonical, nano-detailed reference — read that file first for anything not covered here) plus this
session's working patterns for anyone continuing this project's non-destructive-integration approach.

## Source project structure (from `AGENTS.md`, unchanged throughout this project)

`SelfHealingMicrocapsule_PHASE0_PHASE10_v2/` is a sequential phase-gated MATLAB pipeline: `config/` (the
single `ProjectConfig` classdef), `utils/` (22 guard/logging/evidence-tier utilities), `phase0/` through
`phase10/` (evidence → materials → geometry → fracture → elasticity → rupture → transport → population →
digital twin → verification/GO-gates → uncertainty/design), `tests/runAllTests.m` (29 tests, all must
pass after any change), `validation/` (frozen regression benchmarks, PDE cross-check, GO-gate logic),
`simulink/` (programmatic dynamic-twin builder), `ANSYS/`/`CFD/` (independent interface exporters, both
currently NOT_EXECUTED — no solver installed).

## The 10 non-negotiable rules for modifying the MATLAB source (verbatim from `AGENTS.md` §13, restated
## here because they were followed without exception across every stage of this project)

1. Never introduce `chi`, `G_eff`, `sigma_interp`, or any interpolation — use the exact 3-region field.
2. Never change the crack-plane deviator (`S_zz = (4nu-2)/3 * p = -0.200p` at nu=0.35).
3. Never use `w(L)^2` for transport resistance — use the distributed integral.
4. Never use von Mises as the rupture criterion — use maximum principal tensile stress.
5. Never assign a deterministic value to a tier-F parameter — they carry NaN.
6. Never call the transport regime "gelation-limited" — it is capillary-driven/viscous-resisted.
7. Never overwrite a frozen regression benchmark — investigate the change instead.
8. Never merge computational and experimental status.
9. Never import MATLAB stresses into ANSYS — ANSYS must solve independently.
10. Never fit a surrogate/ML model — no measured data exist to fit one to.

## This project's own working pattern (the `claude_code project` governance layer)

This governance layer never modifies either source project (MATLAB or Antigravity). Its own conventions,
established and held across 10 stages:

- **Non-destructive working copy**: real MATLAB execution happens in a tar-copied working copy outside
  the source tree (`C:\Users\vasan\shm_stage6` this session), excluding `.git`, `research_papers/`,
  `results/`, `animations/`, `figures/`, `logs/`, `slprj/` — so the source project's own code writing
  outputs never touches the frozen source. **Keep this working copy on a short path** — Windows'
  260-character limit broke Simulink codegen once when nested too deep.
- **Detached MATLAB batch execution**: `matlab.exe -sd <dir> -batch <script> > console.log 2>&1` run as a
  background OS process, polled via a marker-file until-loop — proved far more reliable across this
  session than the interactive MATLAB MCP channel for anything beyond a quick one-off evaluation (the MCP
  channel timed out on a long test-suite call and reset its working directory to an unrelated project).
- **Extraction over re-simulation**: once a phase has genuinely executed and saved its results
  (`STAGE6_master.mat`), later stages needing more detail from that same phase should extract from the
  saved struct (verifying real MATLAB field names from source first) rather than re-running unchanged
  computation. Stages 8, 9, and part of Stage 10 all followed this pattern.
- **Scoped git commits**: `git add <specific-folders>`, never `git add -A` — this repo shares its working
  tree with a concurrent, unrelated literature-extraction process
  (`research/PAPER_BY_PAPER_EXTRACTION/`) that grows independently of stage work.

## Extending this governance layer past Stage 10

There are no Stage 11/12 — Stage 10 is final per `planning.md` (§1, §8). Any further work is either (a)
closing one of the two remaining blockers (ANSYS/CFD solver installation, or executing
`experimentalValidationPlan.m`'s real experiments) or (b) a new project scoped separately, not a
continuation of this stage sequence.
