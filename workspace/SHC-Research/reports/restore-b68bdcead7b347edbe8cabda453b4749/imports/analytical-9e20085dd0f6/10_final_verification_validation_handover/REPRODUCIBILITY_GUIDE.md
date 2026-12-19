# REPRODUCIBILITY GUIDE — Stage 10

Per `planning.md`'s Stage 10 scope: environment record, versions, Git commit, source hashes, data
provenance, execution logs. Everything below is either directly re-verified this stage or cites the exact
prior-stage evidence it depends on.

## Environment record (fresh, this stage)

| Field | Value |
|---|---|
| Timestamp | 2026-09-23T08:02:37Z |
| MATLAB version | 25.1.0.2973910 (R2025a) Update 1 |
| Computer / architecture | PCWIN64 / win64 |
| Operating system | Microsoft Windows 11 Home Single Language |
| Simulink | AVAILABLE (installed and licensed) |

Toolboxes confirmed installed and usable this stage (`environmentAudit_products.csv`): MATLAB, Simulink,
Simulink Test, Symbolic Math Toolbox, Statistics and Machine Learning Toolbox, Optimization Toolbox,
Global Optimization Toolbox, Parallel Computing Toolbox, Partial Differential Equation Toolbox — matching
`AGENTS.md`'s §11 toolbox-dependency table exactly, with the PDE Toolbox (used for Stage 7's FEA
cross-check) additionally confirmed. ANSYS and any CFD solver: **not installed**, unchanged from every
prior stage.

## Configuration provenance

Every stage in this project (6 through 10) used the identical `ProjectConfig` default: config hash
**CFG-0E7AF770**, seed **20260918**, Monte Carlo N=**100000**. This is the same configuration the MATLAB
source project's own pre-existing 2026-09-19 baseline used — Stage 6's execution reproduced that baseline
exactly (same phase-status board, same test results), and this stage's fresh re-run reproduces Stage 6's
own results exactly (see `VERIFICATION_REPORT.md`'s reproducibility comparison).

## Git commit provenance (all three repositories, verified via direct `git log`/`git status`, not assumed)

| Repository | State |
|---|---|
| `claude_code project` (this repo) | HEAD before this stage: `52111d0` (Stage 9). This stage's work will be committed as a new commit — see the Stage 10 checkpoint for the exact hash once committed. |
| MATLAB source (`matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2`) | Single commit `421862c` ("preservation checkpoint: pre-stage1 research integration"), **zero modified tracked files**, confirmed via `git status --short` immediately before and after this stage's execution. |
| Antigravity (`.gemini/antigravity-ide/scratch/self_healing_research`) | HEAD `176d395`; the same 21 pre-existing modified/untracked paths present since 2026-09-15/16, unchanged this stage. |

Both source projects (MATLAB and Antigravity) remain **untouched** by every stage of this project,
including this one — verified by direct git inspection at the start and end of this stage, never assumed
from prior-session claims.

## Data provenance chain

All numeric results reported in Stages 6-10 trace back to a single genuine execution: the detached MATLAB
batch run of `runAllPhases()` performed at Stage 6 (`06_computational_workflow/EXECUTION_LOG.md`),
against a non-destructive working copy of the MATLAB source at `C:\Users\vasan\shm_stage6`, saved as
`STAGE6_master.mat` (18 MB). Stages 8 and 9 extracted uncertainty/sensitivity and optimization detail from
this same saved struct without re-simulating. Stage 10 additionally performed a **genuine fresh
re-execution** (not an extraction) of the 29-test verification suite, an environment audit, and a
frozen-benchmark numeric cross-check, independently confirming the Stage 6 baseline reproduces (see
`VERIFICATION_REPORT.md`).

## Source hashes

The 39-paper literature corpus underlying this project's parameter provenance carries SHA-256 hashes for
every source PDF, frozen at Stage 1.3 (`01_literature/full_corpus/MASTER_PDF_INVENTORY.csv`). The MATLAB
and Antigravity source projects are tracked by Git commit hash (above), which is the equivalent
content-addressed provenance record for code.

## Execution logs (all real, all cited by stage)

| Stage | Log |
|---|---|
| 6 | `06_computational_workflow/EXECUTION_LOG.md`, console log of the detached batch run |
| 7 | `07_multiphysics_validation/` PDE convergence/comparison CSVs |
| 8 | `08_uncertainty_sensitivity_reliability/summary.txt` |
| 9 | `09_optimization_engineering_design/summary.txt` |
| 10 | `summary.txt`, `stage10_fresh_test_results.csv`, `reproducibility_comparison.csv` (this stage, real console output in `stage10_console.log` in the working copy) |

## How to reproduce this project's results from scratch

1. Clone/copy the MATLAB source project at commit `421862c` into a **short path** (Windows'
   260-character path limit broke Simulink codegen once at Stage 6 in a deeply-nested scratch path — this
   is a real, documented infrastructure failure, not a hypothetical caution;
   `06_computational_workflow/FAILURE_AND_REMEDIATION_LOG.md`).
2. `setupProject`, `runAllTests` (expect 29/29 PASS), `master = runAllPhases` with the default
   `ProjectConfig()` (config hash CFG-0E7AF770 will confirm you have the right defaults).
3. Compare your `master.gates`/`master.final` against `finalGate_table.csv` and your regression-benchmark
   values against `frozen_benchmark_crosscheck.csv`'s `frozenBenchmark_MPa` column.
4. If anything differs beyond the project's own frozen tolerance (`relativeTolerance = 5e-4`), **stop and
   investigate** — this is a hard project rule (`AGENTS.md` §10).

## Reproducibility status

**VERIFIED** — this project's own results have now been independently reproduced twice (Stage 6's
original execution, and this stage's fresh re-run), 28 of 29 test detail strings byte-identical and the
1 divergence fully explained by this session's own additive driver files (never the frozen source),
across an unbroken, git-verified chain of custody on both source projects.
