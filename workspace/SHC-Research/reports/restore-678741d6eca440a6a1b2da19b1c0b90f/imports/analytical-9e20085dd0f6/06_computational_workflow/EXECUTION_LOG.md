# STAGE 6 EXECUTION LOG — Complete Computational Workflow

Every result below is from a real MATLAB execution performed this session (2026-09-23), evidenced by
console logs and result files, per the hard rule "never fabricate success." Nothing here is a design-time
claim or a re-statement of documentation.

## Environment

- MATLAB 25.1.0.2973910 (R2025a) Update 1, Windows 11 Home Single Language 10.0.26200.
- Toolboxes confirmed present via `detect_matlab_toolboxes` (real tool call, not assumed): Simulink,
  Global Optimization Toolbox, Optimization Toolbox, Parallel Computing Toolbox, Partial Differential
  Equation Toolbox, Simulink Test, Statistics and Machine Learning Toolbox, Symbolic Math Toolbox.
- Configuration: default `ProjectConfig()`, config hash `CFG-0E7AF770`, seed `20260918`, Monte Carlo
  N = 100000, full resolution false. This is the same configuration and seed as the project's own
  pre-existing 2026-09-19 execution baseline (see Reproducibility section below) — chosen deliberately
  so this session's run is a genuine like-for-like re-execution, not a new/incomparable configuration.

## Why a working copy was used instead of running in place

The original MATLAB project (`matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2`) is under the hard rule
"Do NOT modify original MATLAB or Antigravity source projects." Its own code (`savePhaseResults`,
`writeReport`, `writetable`, the Simulink build) writes its outputs (`results/`, `docs/`, `logs/`,
`figures/`, generated `.slx` copies) into the project root wherever `projectRoot()` resolves to — i.e.
into the source tree itself if run in place. Running the real Phase 0-10 workflow therefore required a
non-destructive **working copy**, not in-place execution, so the source project's git state would stay
exactly as verified at Stage 5 (commit `421862c`, clean).

The copy excluded `.git/`, `research_papers/` (192 MB of source PDFs, not needed to execute code),
`results/`, `animations/`, `figures/`, `logs/` (pre-existing outputs, not needed to regenerate code
behaviour) and `slprj/` (a Simulink build cache that regenerates itself). All `.m` source files,
`config/`, all `phase0`-`phase10` folders, `simulink/`, `validation/`, `tests/`, `ANSYS/`, `CFD/`,
`experimental/` and `setupProject.m`/`runAllPhases.m` were copied unmodified — the executed code is
byte-identical to the source project's code.

## Two execution attempts

### Attempt 1 (FAILED — environment artifact, not scientific): 00:56:06-00:56:58 UTC

Working copy location: a deeply nested scratchpad path under
`...\AppData\Local\Temp\claude\...\scratchpad\stage6_execution_copy\`.

28 of 29 tests passed. The one failure was `testSimulinkTwin`:
```
[2026-09-23 00:56:56] FAIL  testSimulinkTwin  ERROR: Build failed because the build file name(s)
exceed the Windows limit of 260 characters. Build from a working directory with a shorter path...
```
Because `runAllTests()` returned `passed=false` for one test, `runAllPhases()` correctly refused to run
any phase at all (`SHM:testsFailed`, "do not proceed to the phases") — this is the project's own
dependency guard working as designed, not a bug. Zero phases executed in this attempt. See
`FAILURE_AND_REMEDIATION_LOG.md` for the full diagnosis and fix.

### Attempt 2 (SUCCESS): 00:58:15-01:01:29 UTC, working copy at `C:\Users\vasan\shm_stage6`

All 29 of 29 tests passed, including a genuine Simulink build (75 blocks) and simulation
(RMSE 1.54e-08, max error 4.07e-08, gate GREEN — see `MATLAB_SIMULINK_COMPARISON.md`).
`runAllPhases()` then executed P0 through P10 in order with no phase blocked or skipped:

```
[2026-09-23 00:59:40] PHASE P0  evidence, configuration and reproducibility
[2026-09-23 00:59:41] PASS  P0 complete: GREEN
[2026-09-23 00:59:41] PHASE P1  materials
[2026-09-23 00:59:41] PASS  P1 complete: CONDITIONAL
[2026-09-23 00:59:42] PHASE P2  geometry
[2026-09-23 00:59:43] PASS  P2 complete: GREEN
[2026-09-23 00:59:43] PHASE P3  fracture and crack field
[2026-09-23 00:59:43] PASS  P3 complete: CONDITIONAL
[2026-09-23 00:59:43] PHASE P4  exact three-region elasticity
[2026-09-23 00:59:44] PASS  P4 complete: GREEN
[2026-09-23 00:59:44] PHASE P5  crack-capsule encounter and rupture
[2026-09-23 00:59:45] PASS  P5 complete: CONDITIONAL
[2026-09-23 00:59:45] PHASE P6  release and finite-reservoir transport
[2026-09-23 00:59:46] PASS  P6 complete: CONDITIONAL
[2026-09-23 00:59:46] PHASE P7  multicapsule population and robustness (N = 100000)
[2026-09-23 00:59:50] PASS  P7 complete: CONDITIONAL
[2026-09-23 00:59:50] PHASE P8  complete digital twin
[2026-09-23 00:59:51] PASS  P8 complete: CONDITIONAL
[2026-09-23 00:59:51] PHASE P9  verification, validation interfaces and GO gates
[2026-09-23 00:59:57] PASS  SIMULINK_STATUS = GREEN; digital twin verified against analytical solution
[2026-09-23 00:59:58] PASS  P9 complete: CONDITIONAL
[2026-09-23 00:59:58] PHASE P10  engineering design, uncertainty and optimisation
                       Starting parallel pool (parpool) using the 'Processes' profile ...
                       Connected to parallel pool with 4 workers.
[2026-09-23 01:01:09] INFO  Morris ranks shellSigma0 highest; Sobol first-order indices sum to 0.356
[2026-09-23 01:01:27] PASS  P10 complete: CONDITIONAL
[2026-09-23 01:01:29] PASS  ================ RUN COMPLETE in 126.5 s ================
```

Final line printed by `runAllPhases`:
```
COMPUTATIONAL STATUS: GREEN. INDEPENDENT NUMERICAL STATUS: NOT EXECUTED. EXPERIMENTAL STATUS: NOT
AVAILABLE. These are reported separately and are never merged; a simulation is not an experiment.
```
This sentence is the project's own code speaking, not a claim added by this session — it is exactly the
Verification/Calibration/Validation separation this project has held throughout Stages 1-5.

Figure and animation generation were deliberately turned off (`GenerateFigures=false`,
`GenerateAnimations=false`) to keep the run scoped to Stage 6's actual requirements (execution,
tests, regression, Simulink consistency) rather than visualization, which Stage 6 did not ask for.

## Total real elapsed MATLAB compute time this session

- Attempt 1: 52 s (test suite only; no phases ran).
- Attempt 2: 314 s total (00:58:15 to 01:03:29 wall clock including MATLAB startup), of which the
  `runAllPhases` call itself reported 126.5 s internally (`master.elapsedSeconds`).

## Reproducibility versus the pre-existing 2026-09-19 baseline

The MATLAB project already contained a real prior execution, committed at git commit `421862c`
(dated 2026-09-19, before this 10-stage effort began): `docs/PHASE0_REPORT.md`, `docs/MASTER_*`,
`logs/runAllPhases_20260919.txt`, `results/master_*.csv` and `results/*_results.mat`. This is
pre-existing project history, not something fabricated by this session. `docs/PHASE0_REPORT.md`
records: `MATLAB 2025a ... Seed 20260918 ... Configuration CFG-0E7AF770. Monte Carlo N = 100000.
Simulink present: true` — identical seed, identical config hash, identical N to this session's run.
See `REGRESSION_RESULTS.md` for the full head-to-head comparison of that baseline against this
session's independent re-execution.

## Source-project integrity (verified, not assumed)

`git status --short` in `matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2` immediately after this
session's execution shows **zero modified tracked files**. The only change is one new untracked file,
`.claude/scheduled_tasks.lock`, which was not created by any Stage 6 command (no Stage 6 tool call ever
wrote into that directory) and is consistent with the Claude Code harness itself touching its own
session-tracking file in what this environment reports as the session's "primary working directory."
No project source file, output file, or committed content changed. Commit remains `421862c`.

`git status --short` in the Antigravity project (`.gemini/antigravity-ide/scratch/self_healing_research`)
shows the same 21 modified/untracked paths seen at every prior stage checkpoint; every file's mtime
predates this entire 10-stage project (2026-09-15/16), confirming none of them changed this session.
