Execution v20261118_06C4; 2026-11-18T06:20:43.944124+00:00. Software/environment: ENVIRONMENT.json. Inputs/criteria: FROZEN_PLAN.json; source hashes: SOURCE_MANIFEST.json. All new native mesh/field records are scoped benchmarks. Experimental validation: NONE.

Eight native solves executed sequentially: four initial n4 formulation screens, two pure-LM refinements n8/n12, one n4 rotated patch, one original-cylinder pure-LM diagnostic. Two further native POST1 processes executed FSUM only (no SOLVE/SAVE of source DBs). No MATLAB, Fluent, G01 capsule, propagation, rupture, cure or recovery solve.

Commands from SHC-Research all prefixed `rtk proxy .venv\Scripts\python.exe -B multiphysics\v20261118_06C4\`:
1. prepare.py: historical verifier, four historical export/RST hash checks and criteria freeze before results.
2. model.py NAME --n N --k2 K2 --k4 K4 [--rotate], then native.py NAME [--followup]: exact per-attempt commands, input hashes, UTC, RAM, PID, exit code and duration in PRELAUNCH.json/execution.json. Four screens: AL_GAUSS(0,0), AL_PROJECTED(0,3), NORMAL_LM_DUAL(3,4), PURE_LM_NODAL(4,1). Followups: PURE_LM_N8,N12,ROTATED.
3. constraint_analysis.py: four independently reproduced historical projections, three independently assembled weak mixed matrices; operator-only folders have NO native execution.
4. probe_contact_force.py (A01), then --names PURE_LM_N8 PURE_LM_N12 PURE_LM_ROTATED --label Q01: guarded native read-only FSUM. Each source DB/RST remained unchanged.
5. evaluate.py / one(NAME): final-time native mesh/material/BC/field checks and immutable ANALYSIS_V2 outputs. Original Gauss/projected initial analysis and failed JSON fragment preserved separately. See extraction corrections below.
6. qualify.py and convergence.py: conditional three-mesh plan and full-supermesh pressure comparisons, no threshold relaxation.
7. original_diagnostic.py, then --analyze: one unchanged original physical BVP with contact KEYOPT2=4,4=1 and explicit sparse solver. 204 warnings, no native errors, final time1. Boundary pressures0; coarse nodal reference Linf100%. New original formulation NOT adopted.
8. infrastructure.py: sealed SQLite snapshot, source/configuration hashes, loopback check and two MCP actions. Initial MCP result attribute mismatch corrected in reviewed client only.
9. full_matrix_probe.py: isolated Python read-only FULL import exited3221225477 (0xC0000005 access violation); sources unchanged. Native conditioning remains BLOCKED. No solver was killed.
10. test_runner.py:34 methods passed, including3 independent spectral-norm checks. Initial test-only analytic integral incorrectly7.75, corrected to2+3/2+4/2+5/4=6.75; no native value or criterion changed.
11. prefect_evidence.py: one manual three-task evidence run 5213baf6-52da-4a60-9fb8-79c6e9006ec4, no solver callable, scheduling, automatic retry or global change.
12. fractional_stability.py adds an independently assembled H^-1/2 spectral norm; finite indicators1.420619/1.427111/1.429625. See STABILITY_NORM_ADDENDUM.md; a decreasing H1/L2 indicator alone is not instability evidence.
13. build_reports.py, plots.py, verify.py, seal.py: source-bound reports/figures and clean-package replay.

Read-only lmutil lmstat -a could not find a license file (-1,359:2). It did not establish capacity. Actual bounded native runs checked out Ansys Mechanical Enterprise Academic Research successfully; solver.out records license acquisition time. Every solve used2 SMP CPUs and1024MB requested database, shared byte lock, >=8GiB free precheck, 180s deadline. No active user solver was interrupted. Native solve wall time range 16.359â€“23.891s for patches; original18.281s. Actual process memory statistics are in each solver.out.

Initial `native_complete` launcher marker was false because it searched SOLUTION DONE rather than RUN COMPLETED. It was not a solver failure: independent evaluator checks final RST time, completed substeps, return/error codes and actual logs. Original execution records remain unaltered.

Software/extraction failures preserved: numpy boolean JSON serialization (partial fragment), one PowerShell variable-quoting error, refusal to overwrite the fragment, projected fixed-slot ENF extraction, generated-LM-node interpretation, MCP isError/is_error API mismatch, FULL-reader crash and initial analytic-test arithmetic. Failure register distinguishes these from native warnings or scientific failure. No hidden reruns or stiffness sweeps.
