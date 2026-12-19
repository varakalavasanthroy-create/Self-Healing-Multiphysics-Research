# FAILURE AND REMEDIATION LOG — Stage 6

Per Stage 6's explicit protocol: **if a phase fails: STOP THAT DEPENDENCY CHAIN -> diagnose -> document
-> fix only if the fix is already authorized by Stage 4 -> rerun. Never fabricate success.**
This log documents the one real failure encountered this session and why the fix applied did not
require, and was not, a Stage-4-style scientific correction.

## Failure 1: MCP transport timeouts before any execution copy existed

Before any MATLAB code ran, three consecutive `evaluate_matlab_code` MCP calls (a full test-suite
invocation, then two trivial `exist()`/`1+1` checks) returned `Request timed out`. After the third
timeout, the MATLAB session's working directory had silently reset to an unrelated project
(`C:\Users\vasan\OneDrive\Desktop\varroc\aiml 2`) and all workspace variables were gone, with no
recorded error (`lasterr` empty). This indicated the interactive MATLAB session behind the MCP
connection is shared/reset-prone and not reliable for a multi-minute batch job.

**Diagnosis:** the MCP's interactive-evaluation channel is not suited to a long-running, multi-phase
batch job; a dropped connection silently discards the in-progress computation.

**Fix (infrastructure, not scientific):** switched to launching MATLAB as a fully detached OS-level
batch process (`matlab.exe -batch stage6_driver`) via the Bash tool, decoupled from the MCP connection.
The driver script (`stage6_driver.m`) writes its own log, CSVs, `.mat` result files, and a completion
marker (`STAGE6_DONE.txt`) to disk, polled independently via Bash. This is an execution-tooling change
only; it does not touch any `.m` file's science and needed no Stage 4 authorization.

**Outcome:** every subsequent execution in this log ran to completion and produced real, file-verified
evidence.

## Failure 2: Simulink codegen build failure — Windows 260-character path limit (Attempt 1)

**Symptom** (real console output, 2026-09-23 00:56:56):
```
FAIL  testSimulinkTwin  ERROR: Build failed because the build file name(s) exceed the Windows limit of
260 characters. Build from a working directory with a shorter path, to allow build files to be created
with shorter filenames.
"...\AppData\Local\Temp\claude\C--Users-vasan-OneDrive-Desktop-self-healinh-matlab-SelfHealing
Microcapsule-PHASE0-PHASE10-v2\cd2ee383-9947-4a8b-8a50-2cedd9c40ad4\scratchpad\stage6_execution_copy\
slprj\_sfprj\SelfHealingMicrocapsuleTwin\_self\sfun\src\c1_SelfHealingMicrocapsuleTwin.c"
```

**Downstream effect (dependency chain correctly stopped itself):** because `testSimulinkTwin` failed,
`runAllTests()` returned 28/29 passed. `runAllPhases()`'s own guard,
```matlab
if ~all(master.tests.passed)
    ...
    error("SHM:testsFailed", "%s", master.failure);
end
```
correctly refused to execute any of Phase 0 through Phase 10. **Zero phases ran in Attempt 1.** This is
the project's own designed behaviour working exactly as intended — a failed verification suite must not
be allowed to silently promote a phase run — and Stage 6 respected it rather than bypassing it.

**Diagnosis:** this is an artifact of *this session's own working-copy path choice* — the session
scratchpad directory is nested roughly 8 levels deep with long, hyphenated segment names, pushing
generated Simulink C build filenames past the Windows `MAX_PATH` (260-character) limit. It is not a
defect in `buildSelfHealingSimulinkModel.m`, `compareMatlabSimulink.m`, or any physical model —
identical code, identical model, identical MATLAB/Simulink version.

**Authorization check:** this is an execution-environment problem (a chosen filesystem path), not a
scientific correction to any equation, parameter, or model file. It therefore does not require Stage 4
authorization (which governs scientific/model changes) — no `.m` file was edited to produce the fix.

**Fix applied:** relocated the entire working copy to a short path,
`C:\Users\vasan\shm_stage6` (root-level under the user's own profile, 18 characters), built fresh from
the original MATLAB project again (not from the failed copy's build cache, to avoid inheriting any
partial/corrupt `slprj` state).

**Rerun result (Attempt 2, 2026-09-23 00:58:15-01:01:29):** Simulink model built successfully (75
blocks), simulated successfully, `testSimulinkTwin` passed (RMSE 1.54e-08, max error 4.07e-08, gate
GREEN), all 29/29 tests passed, and `runAllPhases()` proceeded to execute all of P0 through P10 with
none blocked. Full detail in `EXECUTION_LOG.md` and `MATLAB_SIMULINK_COMPARISON.md`.

## No scientific failures occurred

Across both attempts, every scientific/model computation that actually ran (all non-Simulink tests in
Attempt 1; all 29 tests plus all 11 phases in Attempt 2) passed on its first execution with no code
changes. There is no finding here to route to Stage 4, Stage 7, or any later stage — the only failure
this session was infrastructural (MCP session reliability, then a filesystem path-length limit), and
both were resolved without touching any scientific file.

## Standing items NOT addressed here (explicitly out of scope for Stage 6)

- The `SelfHealingMicrocapsuleTwin` MATLAB "shadowing another name" warning printed on every model build
  is a pre-existing project naming choice (the model name matches a script/variable name elsewhere on
  path); it is a warning, not an error, did not affect any result, and is not a Stage 6 finding to fix.
- No attempt was made to address the D18 delivery-scaling discrepancy (slope 0.32 vs ~1.0, flagged at
  Stage 4) or any other open scientific item from Stages 1-5 — those remain correctly routed to their
  own stages, per the "do not silently repair scientific issues" rule.
