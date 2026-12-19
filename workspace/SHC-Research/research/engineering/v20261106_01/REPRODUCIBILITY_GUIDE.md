# Reproduce this engineering package
Use the existing project .venv and MATLAB on this desktop. No new dependency installation is required. The preserved historical R2025a record is not the current R2026a runtime.

1. Inspect RUN_CONTEXT.json, BASELINE_MANIFEST.json and the existing backup/restore report. Run only within this reviewed package; do not execute the original formal checker in its historical directory because it writes outputs.
2. Run ansys/verify_generator.py and ansys/test_generator_versions.py. Generate/solve reviewed cases with ansys/run_benchmark.py, one at a time. Use --generator-version v3 for capsule fixed-inner-domain checks. Failed folders remain evidence; do not reuse a case folder.
3. Run ansys/prepare_comparison.py, then project script scripts/run_engineering_checks.py. The default performs preserved portable regression plus seven new tests and FE comparison. --comparison-only reruns the new tests/comparisons only. All executions use fresh IDs and logs.
4. Run analyze_structural.py and independent_checks.py. Run test_exchange_contract.py and the existing project pytest suite. Read counts and exclusions; never replace an excluded test with an unrelated pass.
5. Run build_engineering_reports.py. Run dashboard/verify_dashboard.cjs using the bundled Node/Playwright runtime. This copies the existing offline dashboard and keeps scenario controls; it does not recalculate archival scenario histories.
6. Finalize preservation/hash inventory only after tests and reports. The source backup includes this research package; credentials/live databases are excluded and remain separate recovery scopes. Do not edit historical files to make checksum tests pass.

There is no new unattended structural/CFD research schedule. Local Prefect resource control is required for reviewed solver runs. No laptop connection or new network access is needed for these checks. Missing laboratory evidence stays OPEN across repeated executions.

Execution: `engineering_05ae65d5-83d9-479b-ac56-a64f2f11a249`. Created UTC: 2026-11-06T14:45:54.400077+00:00. Software: Python 3.12; current MATLAB and solver versions recorded by actual runs. Inputs: Preserved analytical-v1 and formal connected_consistent; conditional SI verification fixtures. Actual run timestamps/versions are in the linked execution JSON.
