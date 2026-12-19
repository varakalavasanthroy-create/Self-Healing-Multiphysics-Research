# Recovery and reproduction

Execution capsule_healing_20261109_01; date 2026-11-09. Installed versions are recorded in software_resource_audit.json, native execution.json and MATLAB tests.json. Fixture inputs and prospective thresholds are in ../input_manifest.json. No existing deployment, credential, license setting or network policy is changed by these scripts.

Run from `C:\Users\Admin\Desktop\vasanth_25mem4r27\SHC-Research` with the existing loopback Prefect server healthy. Do not invoke the child native adapter directly: the parent supplies Prefect state, resource checks, strict global `shc-heavy-solver` occupancy, the local solver lock, no automatic retries, deadline handling and existing-job checks.

Python analytical/geometry checks:
`.venv\Scripts\python.exe -m pytest tests/test_rve_geometry.py tests/test_capillary_screen.py tests/test_healing_benchmark.py -q`

Native synthetic coarse benchmark (choose a **new** safe name to preserve existing outputs):
`.venv\Scripts\python.exe scripts/run_healing_flow.py coarse_rerun_01 --nx 200 --ny 4 --dt 1e-7 --steps 5000 --frames 50`

The reviewed mesh family is 200x4,400x8,800x16 on the fixed 400x10 micrometre domain. The native script rejects other sizes and caps time-step/step/frame requests. Further refinement runs must use a common final physical time and pre-recorded settings. `scripts/compare_healing_run.py <name>` checks the complete phase-flux history and exported fields; a returned comparison file is not an automatic full validation pass. `scripts/render_healing_fields.py <name>` produces a new versioned PNG/GIF directory, preserving raw data hashes. It does not invent intermediate fields.

MATLAB source and tests are under ../matlab_analytical. `scripts/run_healing_matlab.py` is the fixed Prefect dispatch used for executed_02; its existing output refusal is intentional. For another run, create a versioned dispatcher/output name after reviewing the fixed expression. Do not overwrite executed_01 (failed test discovery) or executed_02 (five passed tests). `encodeActualFrames.m(folder)` uses the installed Windows MATLAB MPEG-4 encoder and decodes the result to verify every frame; execute only on an existing native-field PNG sequence.

If Codex, an LLM or the router becomes unavailable, a live Prefect/native process does not depend on another LLM response. Preserve it. This is not automatic migration of a standalone Codex conversation. Saved native fields, initialized/final case-data pairs, script snapshots and Prefect run IDs are continuation evidence. No new login/reboot startup task has been created for this experimental adapter.

After a lost process, solver crash, reboot or deadline, inspect actual Prefect state, native transcript, latest immutable field/time and native case/data. A partial loop is not COMPLETED. Mark outcome unknown if files disagree. Do not automatically replay a partially executed engineering operation or reuse its run directory. A deliberate restart/reproduction uses a fresh case ID and records the predecessor, reason and input hashes. Postprocessing can be repeated from saved fields without re-solving, using a new render directory/version.

Dashboard rollback: restore the two-line integration in scripts/phone_dashboard.py from phone_dashboard_before.py, or remove only `from healing_dashboard import render as render_healing` and `render_healing()`. Keep all result files. The new read-only panel adds no public listener. Reload only the owned Streamlit process when no upload is active; the existing watchdog restarts it. Do not restart Prefect, MATLAB or ANSYS for a UI change.

No capsule-fracture, catalyst, curing or healed-interface parameters may be invented to bypass an open evidence gate. No laptop connection, firewall change, public file hosting or external heartbeat is enabled.
