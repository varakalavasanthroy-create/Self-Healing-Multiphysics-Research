# MATLAB <-> SIMULINK CONSISTENCY — Stage 6

Per the hard rule ("never fabricate success"), everything below is from a real Simulink build and
simulation executed this session, not a design-time or documentation-only claim. Simulink and Simulink
Test were both confirmed present via `detect_matlab_toolboxes` before any run.

## What was built and run

`buildSelfHealingSimulinkModel` genuinely constructed the model twice this session (once inside the
`testSimulinkTwin` unit test, once inside `runPhase9`, since the two call it independently) — both
builds succeeded and produced the same 75-block model:
```
Simulink model built: 75 blocks -> ...\simulink\SelfHealingMicrocapsuleTwin.slx
```
`compareMatlabSimulink` then ran the Simulink simulation and compared its trajectory against the
existing MATLAB analytical/ODE reference (`matlabOdeReferenceModel.m`), point by point.

## Result (test 29 of 29, `testSimulinkTwin`)

```
Simulink twin   RMSE 1.54e-08, max error 4.07e-08, gate GREEN
```
Rupture was forced deterministic for this test (`shellSigma0Nominal = 10e6`) specifically so the
dynamic release/transport chain fires completely end-to-end inside the short simulated window — this is
the test's own documented design choice (`runAllTests.m`, `testSimulinkTwin`), not a change made this
session.

## Result inside Phase 9 (`runPhase9`, independent invocation)

```
SIMULINK_STATUS = GREEN; digital twin verified against analytical solution
MATLAB ODE REFERENCE agrees with the closed form to 8.03e-09 and with the marching scheme to 6.50e-09
P9 complete: CONDITIONAL
```
Phase 9's own report explicitly labels this a **computational verification**, never a validation:
"Computational verification is GREEN: the analytical-to-MATLAB gate, the frozen regression gate,
transport conservation, time convergence and grid convergence..." — physical validation still requires
experimental data, which this project has never claimed to possess (see `MASTER_LIMITATIONS_REPORT.md`
in the source project and every prior Stage checkpoint).

## First-attempt failure and why it is an environment artifact, not a modelling problem

In the first (failed) attempt, the Simulink C-code build failed with:
```
Build failed because the build file name(s) exceed the Windows limit of 260 characters.
```
This is a Windows filesystem limitation triggered purely by the working copy's own deeply nested
scratchpad path (`...\AppData\Local\Temp\claude\...\scratchpad\stage6_execution_copy\...`), not by
anything in the model, the MATLAB code, or the science. Re-running from a short path
(`C:\Users\vasan\shm_stage6`) eliminated the failure with no code change of any kind — same `.m` files,
same model-construction logic, same Simulink version. Full diagnosis in
`FAILURE_AND_REMEDIATION_LOG.md`.

## Reproducibility note

The pre-existing 2026-09-19 baseline's `docs/PHASE0_REPORT.md` records "Simulink present: true" for that
run as well, and `runAllPhases.m`'s own limitation-writer (`writeMasterReports`) selects its Simulink
limitation text based on `master.p9.simulinkStatus == "GREEN"`. This session's run reached that same
GREEN branch, consistent with (not necessarily proof of byte-identical values in) the original baseline.
Exact RMSE/max-error values were not preserved in the 2026-09-19 baseline's committed CSV summaries
(those record phase status and test pass/fail, not per-test numeric detail), so the RMSE/max-error
figures above are reported only for this session's run and should not be read as a claimed match to
undocumented historical figures.

## Scope explicitly not claimed

- No hardware-in-the-loop or real-time Simulink execution was attempted (out of scope for both this
  project and Stage 6).
- No ANSYS or CFD cross-check was run this session (Phase 7 stage; still marked NOT AVAILABLE in the
  source project, unchanged).
- This is a MATLAB-vs-Simulink *computational* consistency check only — it is not, and is never
  described as, an experimental validation.
