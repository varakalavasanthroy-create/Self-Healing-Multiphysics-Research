Execution: architecture_f_20261108_01. Generated: 2026-11-08T16:11:46.118241+00:00.

Software: MATLAB R2026a Update5; ANSYS2026R1; Python3.12.14 science /3.12.10 isolated coordinator. Exact versions, source hashes and input configurations are in LOCAL_COMPATIBILITY.json, COORDINATOR_REQUIREMENTS.lock.txt and each raw execution record. No experimental target calibration is claimed.

# Actual compatibility

| Science environment component | Observed version |
|---|---|
| prefect | 3.9.1 |
| ansys-mapdl-core | 0.74.1 |
| ansys-mechanical-core | 0.13.5 |
| ansys-fluent-core | 0.43.0 |
| ansys-dpf-core | 0.16.3 |
| ansys-mechanical-mcp | 0.3.1 |
| ansys-fluent-mcp | 0.8.0 |
| mcp | 2.3.0 |
| numpy | 2.5.4 |
| scipy | 1.18.1 |
| pyvista | 0.49.2 |
| docling | NOT_INSTALLED_IN_SCIENCE_ENV |
| zotero-mcp | NOT_INSTALLED_IN_SCIENCE_ENV |
| langgraph | NOT_INSTALLED_IN_SCIENCE_ENV |


Actual MATLAB batch:26.1.0.3346908 R2026a Update5, not the historical R2025a baseline. Native solver: ANSYS2026R1, SOLID285 pure-displacement tetrahedron KEYOPT(1)=1,2CPU cores/1024MiB initial allocation. Actual jobs demonstrate only the checkout used in those runs. Workbench GUI nonlinear fracture, Fluent transient/VOF, remote and parallel license entitlements are not inferred.

Ollama0.40.15; RTX A4004094MiB;32GB-class physical RAM. The existing6.58GB Gemma aliases, OmniRoute3.6.1, Hermes local profile, OpenClaw2026.10.9 and existing n8n/Grafana integrations were preserved. The live OpenClaw packaged gateway uses its supported `clawctl` supervisor and a dynamic loopback port; report default ports are not authoritative.

The installed OmniRoute package points to diegosouzapw/OmniRoute, whose canonical repository redirects to cheaper-inference/OmniRoute. ChrisCompton/omniroute is a separately existing repository. The report's version/origin must not be substituted for the installed software. No router upgrade or subscription-token transfer occurred.

The isolated coordinator requires typed persistence absent from the science environment. Its47 exact wheel versions and SHA256 hashes were resolved from official PyPI, installed with hashes/no-deps, and frozen in COORDINATOR_REQUIREMENTS.lock.txt. No existing science dependency was upgraded. Full restore also needs the snapshotted private SQLite loader/runtime, not pip wheels alone.

Actual MCP initialize/list-tools discovery (no solver launch or arbitrary run_code call):

| MCP server | Protocol | Count | Advertised tools |
|---|---|---|---|
| MATLAB | 2025-11-25 | 5 | check_matlab_code, detect_matlab_toolboxes, evaluate_matlab_code, run_matlab_file, run_matlab_test_file |
| MECHANICAL | 2025-11-25 | 6 | get_guidelines_for, check_mechanical_status, check_mechanical_installed, launch_mechanical, connect_to_mechanical, list_mechanical_instances |
| FLUENT | 2025-11-25 | 24 | session_status, connect, disconnect, list_named_objects, find_named_object, select_named_objects, find_api, get_state, get_targeted_context, get_help, solver_status, run_code, validate_code, screenshot, summarize_setup, simulation_report, mesh_quality, list_fields, compare_files, probe_path, get_active_status, get_allowed_values, describe_named_object_template, describe_path |


Installed official packages: ansys-mechanical-mcp0.3.1 → https://github.com/ansys/pymechanical-mcp ; ansys-fluent-mcp0.8.0 → https://github.com/ansys/pyfluent-mcp. Their generic code/launch capabilities are not granted to the local research roles. The current chat's advertised tools differ from standalone discovered MCP tools. Discovery is not a successful end-to-end solver integration test.

Docling, Zotero-MCP and MAPDL-MCP are not installed in the inspected science environment. Existing restricted pypdf ingestion, source metadata/database and prior Zotero RIS import are retained. No install was justified merely to match the report's list. PaperQA2, Paper2Agent, general coding skill bundles, AutoGen and external state-hook agents were inspected as upstream proposals, not installed or granted execution rights.

qwen3:4b was added separately; exact digest359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7,2,497,293,931weight bytes,Q4_K_M. Three bounded tool-test attempts failed before qualification; a diagnostic tool call succeeded but did not establish reliable tool use. Native JSON proposal tests passed. It is eligible ONLY for bounded no-tools roles.4096context was configured; actual prompt/token metrics are recorded, not a full-window capability claim. Observed peak totalGPU use3268MiB, minimum availableRAM~11.35GiB during the V3 test; keep_alive0 unloads after each request. Per-request admission requires8GiB freeRAM, no other loaded model, and no active heavy numerical task. No vision claim or modification to the existing12GiB Gemma guard.

Standalone Codex `--oss` is explicit local-provider selection, not automatic resumption after subscription exhaustion. Existing OpenClaw provider logic remains owner of supported fallback transitions. [Official Codex configuration](https://learn.chatgpt.com/docs/config-file/config-reference). No account-specific reset time or unlimited API entitlement was assumed.

Actual supported OpenClaw models-status inspection for shc-research returned default/resolved model `shc-omniroute/shc-local`, fallback list[] and no image model. Therefore a Codex-preferred automatic provider failover/recovery chain is not configured for that agent by this work and was not demonstrated. The new no-tools local analysis deployment remains usable independently of Codex. Do not describe this as tested Codex quota recovery; general tool-agent fallback is ineligible after its failed qualification.
