# Component status and evidence

| Component | Status | Verified scope | Config / startup / health | Limitations |
|---|---|---|---|---|
| Python core | WORKING | 16 tests, dependency check | .venv; pytest / pip check | Base interpreter belongs to Codex bundle |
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
| n8n | WORKING / SUPERVISED | n8n 2.46.6, localhost /healthz returned HTTP 200 | localhost:5678; scripts/start-n8n.ps1; task SHC-Research-n8n | Local-only HTTP; first-run owner setup still required; workstation must be powered on |
| NetBird | INSTALLED / AWAITING LOGIN | NetBird 0.82.0; Windows service running automatically; CLI status responds | `C:\Program Files\NetBird\netbird.exe`; service `NetBird` | Needs NetBird SSO login or a management setup key before overlay connectivity can be tested |
| Gmail | BLOCKED | no authenticated sending | no live config | OAuth or app password and recipient still required |
| A2A | DEFERRED | none | disabled candidates | Exact protocol and authentication unverified |
| Fracture / healing CFD | BLOCKED | none | disabled config | Missing source-backed parameters and calibration |
| MLflow / optiSLang / optimization | DEFERRED | no configured integration | ZIP audit | Not necessary for synthetic baseline |
