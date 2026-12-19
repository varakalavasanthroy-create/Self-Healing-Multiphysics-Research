# Reproduction, operation and rollback

Package: advanced_multiphysics/v20261109_01. Date: 2026-11-10. Tested software: ANSYS 2026 R1, MATLAB R2026a Update 5, Python 3.12.14. Inputs: existing conditional verification fixtures, not calibrated target properties. Read `FINAL_AUDIT.md` before interpreting results.

## Inspect without launching numerical work

In PowerShell, from `C:\Users\Admin\Desktop\vasanth_25mem4r27\SHC-Research`:

```powershell
.venv\Scripts\python.exe research\advanced_multiphysics\v20261109_01\final_checks.py
.venv\Scripts\python.exe -m unittest discover -s research\advanced_multiphysics\v20261109_01 -p test_guards.py -v
.venv\Scripts\python.exe -m unittest discover -s research\advanced_multiphysics\v20261109_01 -p test_grid_mapping.py -v
.venv\Scripts\python.exe -m pytest tests\test_healing_benchmark.py tests\test_healing_gates.py tests\test_finite_capsule_mesh.py -q
```

The first command rechecks artifact hashes and existing Prefect states; it does not launch solvers. It refreshes the final integrity timestamp, so a previously archived report hash may differ afterward. Raw numerical inputs and outputs remain untouched. Do not run broad unittest discovery in the solver environment: `test_dashboard.py` requires the separate existing Streamlit environment.

Open `RESULTS_GALLERY.html` locally or the existing authenticated dashboard. Figures are `figures_v2/`, not the rejected earlier `figures/` directory. The MP4/GIF are under `simulation_capsule_healing/v20261109_01/animations/common_middle_03_v2/`. The mobile route and network security settings were not changed.

## Rerun the same structural benchmarks in a fresh version

Do not rerun `run_structural.py` in this completed directory: exclusive reservation/output checks intentionally refuse duplicate execution. Choose an unused version ID. For example:

```powershell
.venv\Scripts\python.exe research\advanced_multiphysics\v20261109_01\prepare_reproduction.py --version v20261110_02 --check
.venv\Scripts\python.exe research\advanced_multiphysics\v20261109_01\prepare_reproduction.py --version v20261110_02
.venv\Scripts\python.exe research\advanced_multiphysics\v20261110_02\run_structural.py
.venv\Scripts\python.exe research\advanced_multiphysics\v20261110_02\make_figures.py
.venv\Scripts\python.exe research\advanced_multiphysics\v20261110_02\mesh_bc_figures.py
```

Preparation copies reviewed source, updates the MATLAB execution label only and records a new source snapshot. It does not solve. The numerical driver submits a new Prefect flow, uses no automatic retries, obtains the existing strict resource slot, checks the frozen baseline and resource preflight, then executes MATLAB → 13 crack cases → three intact shell meshes → MATLAB comparison. Existing generator/adapters in the research workspace are reused. Keep the whole workspace and its validated environments; this package is not a standalone installer. Required licenses are checked by actual native checkout, not presumed from installation folders.

Pure-mode cases use three meshes; mixed-mode cases only one. New runs are still conditional fixed-crack and intact-shell models. Copying a package does not approve new material laws. Figure reproduction deliberately uses the existing archived coarse/middle Fluent records until a new verified capillary campaign is explicitly selected in the plotting source. Do not describe them as a newly repeated fluid solve.

## Bounded Fluent diagnostics

The actual successful diagnostic commands were the versioned `run_fluid_probe.py` through Prefect, and:

```powershell
.venv\Scripts\python.exe scripts\run_healing_flow.py guard_smoke_04 --steps 20 --dt 1e-8 --frames 5
```

That ID is now reserved. For a fresh smoke test use a new safe case ID, for example `guard_smoke_05`; it tests adapter operation only. The versioned checkpoint probe can run from a fresh prepared package using its `run_fluid_probe.py`. It restarts the preserved fine checkpoint at 100 microseconds for only 64 steps, redirects its report outputs into the new folder, and verifies original checkpoint checksums. It does not resume or relabel the failed 32,000-step refinement campaign.

Do not launch a capsule-release calculation on the strength of the smoke test. First complete a controlled capillary numerical study. Preserve the current physical inputs and prespecified measures of advance, mass balance and common end time; isolate numerical controls when investigating stability. A successful short run does not establish a stable long-time discretization.

## Failure handling

1. Inspect actual Prefect state, owned solver PID and the case's `execution.json`/native log. Process existence alone is not proof of progress.
2. On timeout, lost host or solver failure, mark the attempt failed or outcome unknown. Do not repeat a partially executed operation with the same case ID. Preserve native logs, lock ownership information and raw results.
3. A restart must select a saved, consistent native case/data pair and verify hashes, recorded physical time and a new output destination. `INVALID_FINE_SNAPSHOTS.json` excludes the two stopped-time snapshots. Do not initialize from their fields.
4. The new guard detects fatal transcript text, time mismatch, nonfinite values and alpha bounds. It cannot prove convergence, physical validity or catch every possible solver failure. Independent comparison gates remain required.
5. Restore service connectivity without changing an already-running solver's numerical inputs. Prefect and the deterministic adapters execute independently of model-provider responses. Codex-to-local-LLM handoff, desktop reboot recovery and laptop failover were not tested in this increment; this package does not certify them.

## Reversible changes and rollback

Two existing source files changed. Their original hash-verified copies are in `backups/phone_dashboard.before.py` and `backups/run_healing_native.before.py`. Added helpers are `scripts/advanced_multiphysics_dashboard.py` and `shc/native_step_guard.py`.

For rollback, first ensure no adapter is running and use the existing service controller to stop only the affected dashboard/worker process when necessary. Preserve a copy/hash of the current source, then restore each original to its exact original path. Restore the dashboard entry point first if removing its new module. Restore the native adapter before removing its imported guard module. Re-run the original applicable tests and read the service state; do not delete research outputs or clear job records. The previous adapter can miss a stopped native time, so reverting it also reintroduces that known failure-detection limitation.

The research SQLite backup in `backups/provenance_before.sqlite` is a consistent pre-append snapshot. Do not overwrite a live WAL database or replace later evidence with this old snapshot. The added evidence and numerical records are additive and immutable; preserve or supersede them rather than erasing historical findings. Any full database restoration requires the owning services stopped and all later valid additions accounted for.

No credentials, OpenClaw/Hermes routing, firewall, public endpoint, Windows startup entry or production Prefect deployment was changed. Existing services and authorized network arrangements remain the operating prerequisites.

## Execution IDs and logs

| Operation | Prefect flow ID | Local record |
|---|---|---|
| Structural + MATLAB | d27ca6f3-a9eb-4de7-83c3-5874f71a8a39 | STRUCTURAL_PREFECT.log; STRUCTURAL_EXECUTION.json; mechanical/* |
| Checkpoint diagnostic | 6a94d97b-8e93-454b-af1a-3b7305cc654f | FLUID_PREFECT.log; FLUID_NATIVE.log; fluent/restart_guard_01 |
| Production guard smoke | 7fbf47ca-5354-4d23-a1e3-9e5d1e2dd2ce | PRODUCTION_GUARD_SMOKE.log; shared simulation folder/fluent/guard_smoke_04 |
| MP4 encoder | 67234762-2cb2-4302-958b-f96162d3d063 | VIDEO_ENCODING.log; mp4_verification.json |
| Preserved failed refinement | e57b011e-6e18-4ae5-8401-6a25a6a5bcbb | shared simulation folder/fluent/common_fine_03 |

The structural process exited successfully; a Windows asyncio connection-reset cleanup warning after Prefect completion remains in its log. This warning is not silently removed and is distinct from native solver errors. All native structural executions had zero error markers; mesh warnings remain relevant limitations.
