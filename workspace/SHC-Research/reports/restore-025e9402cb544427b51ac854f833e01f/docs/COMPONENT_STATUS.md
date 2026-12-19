# Component status and evidence

| Component | Status | Verified scope | Config / startup / health | Limitations |
|---|---|---|---|---|
| Python core | WORKING | 16 tests, dependency check | .venv; pytest / pip check | Base interpreter belongs to Codex bundle |
| Imported analytical model | WORKING / CONDITIONAL | 86 required MATLAB checks; seven-mode study through local Prefect; duplicate request replay; preserved source hashes | models/analytical-v1; scripts/run_analytical_import.py; workflows/analytical.py; docs/ANALYTICAL_ZIP_DETAILED_AUDIT.md | 2 optimizer tests excluded; no target calibration or Mechanical/Fluent validation; no unattended analytical schedule |
| MATLAB phases 1–18 | SOFTWARE EXECUTED / CONDITIONAL | All 18 numbered software stages executed in isolated snapshot; 92 MATLAB checks and 23 desktop Python tests passed; 488 artifacts checksummed | scripts/run_matlab_18_phases.py; docs/MATLAB_18_PHASES.md; reports/matlab18/latest.json | Late stages use explicit synthetic/conditional demonstrations; physical calibration/held-out data absent; 2 original optimizer tests excluded |
| MATLAB | WORKING | batch arithmetic, inventory, MCP arithmetic | shc/adapters.py; mcp/matlab-operation.json | Only MATLAB reported by ver; no toolbox entitlement assumed |
| MAPDL | WORKING | synthetic elastic bar solve | shc/adapters.py; scripts/smoke.py | Two cores; synthetic model only |
| DPF | WORKING | displacement extraction and analytical match | shc/adapters.py; solver-smoke.json | Structural .rst only tested |
| Mechanical API | WORKING | launch and arithmetic | scripts/mechanical_probe.py | No capsule geometry or Mechanical structural solve tested |
| Mechanical MCP | WORKING | protocol and initial tool discovery | mcp/mechanical-probe.json | Connected solve tool surface not qualified |
| Fluent MCP | INSTALLED BUT UNTESTED | package installed | disabled candidate | Solver license/physics unverified |
| Prefect | WORKING / SUPERVISED | direct and queued baseline, invalid-case failure, watchdog and logon recovery; desktop-ansys and laptop-matlab process pools created with limit 1 | localhost:4200; scripts/start-prefect.ps1; scripts/serve.py; task SHC-Research-Watchdog | API authentication and remote laptop access await approved gateway/credentials |
| SQLite registry | WORKING | stable identity over reopen | cases/registry.sqlite; register() | Not an authoritative job-state queue |
| Restricted MCP | WORKING | initialize, discovery, denied out-of-scope call | mcp/restricted_files.py; .codex/config.toml | Local files only, no writes/shell |
| Ollama | WORKING | endpoint and tiny prompt | existing server :11434; local_services_probe.py | Full Hermes context/resources unqualified |
| Grafana | WORKING | database/API health, version 13.3.0 | existing :3000/api/health | No new dashboards or sources |
| Backup | WORKING | approved HDD source backup and restored hash check | scripts/backup.py | No automatic schedule, result/live DB backup or offsite copy |
| Hermes | BLOCKED | launcher detected | existing installation unchanged | Missing dependency environment |
| OpenClaw | INSTALLED BUT UNTESTED | tray/process presence | existing installation unchanged | Protocol/auth/version qualification pending |
| Zotero / RustDesk | INSTALLED BUT UNTESTED | registry/process inventory | existing installation unchanged | No library/access configuration changed |
| n8n | WORKING / SUPERVISED | n8n 2.46.6; verified listener 127.0.0.1:5678 and HTTP 200 /healthz | scripts/start-n8n.ps1; task SHC-Research-n8n; n8n/desktop-data/.n8n | New isolated empty instance after old signing-key mismatch; old n8n/data preserved. Owner setup and notification credentials still required |
| NetBird | INSTALLED / AWAITING LOGIN | NetBird 0.82.0; Windows service running automatically; CLI status responds | `C:\Program Files\NetBird\netbird.exe`; service `NetBird` | Needs NetBird SSO login or a management setup key before overlay connectivity can be tested |
| Gmail | INTERACTIVE SEND VERIFIED | One requested status email accepted, message 1a1b0f674a43aaff | Connected Gmail app | Unattended desktop/n8n OAuth or app-password integration remains unset |
| A2A | DEFERRED | none | disabled candidates | Exact protocol and authentication unverified |
| Fracture / healing CFD | BLOCKED | none | disabled config | Missing source-backed parameters and calibration |
| MLflow / optiSLang / optimization | DEFERRED | no configured integration | ZIP audit | Not necessary for synthetic baseline |
