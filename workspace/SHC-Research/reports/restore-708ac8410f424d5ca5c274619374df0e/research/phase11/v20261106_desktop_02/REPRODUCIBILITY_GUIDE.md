Execution: `phase11_2fa4ec99-73e1-40cb-a4de-e9fc44bfa2e2`. Prepared: 2026-11-06T13:50:40.489328+00:00. MATLAB actual: 26.1.0.3346908 (R2026a) Update 5; historical baseline: 25.1.0.2973910 (R2025a) Update 1. Python: standard library. Input configuration: Frozen formal connected_consistent; OPEN PMMA/DCPD/epoxy target; synthetic inference/planning fixtures only.

# Reproduce Phase11 preparation checks

Use the existing SHC-Research Python environment and installed desktop MATLAB. No new runtime package is installed. PDF review used bundled Poppler; it is not a dependency of the mechanics/inference calculation. Source is compatible with the existing project conventions; actual new runtime is R2026a, not the historical R2025a installation.

From the SHC-Research root:

```powershell
.\.venv\Scripts\python.exe scripts\run_phase11_research.py
.\.venv\Scripts\python.exe research\phase11\v20261106_desktop_02\independent_phase11_checks.py
.\.venv\Scripts\python.exe research\phase11\v20261106_desktop_02\build_phase11_reports.py
.\.venv\Scripts\python.exe -m unittest discover -s research\phase11\v20261106_desktop_02 -p test_phase11_package.py -v
.\.venv\Scripts\python.exe research\phase11\v20261106_desktop_02\finalize_phase11.py
```

Each MATLAB attempt gets a new executions/exec_UUID folder, raw log and test records; failed newest attempts block report assembly. The latest accepted handover files must not be overwritten after delivery: create a new version for later scientific work. The preparation script refuses to overwrite an existing version.

The original formal independent checker writes on execution/import. It was run only in regression_snapshot, a separate complete copy. Never import/execute it directly against the immutable original formal directory. Fresh output is an independent recomputation of archived outputs, not experimental data or a new tensor solve.

The protected manifest is checked before/after new MATLAB execution and at finalization. The package source estimator hash must equal its archived source. Review actual TestResult JSON/CSV, likelihood oracle, synthetic fit, score quadrature and latest attempt status. A text status alone is not sufficient evidence.

No Phase12 calibration or later optimization is triggered. Template rows are empty and criteria null. Physical progression requires actual observations and acceptance against a documented plan. No private network, application startup or ANSYS configuration is changed.
