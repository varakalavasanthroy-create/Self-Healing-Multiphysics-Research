# Requested test coverage

| Test area | Evidence / status |
|---|---|
| 1 Dependency compatibility | WORKING: pip check |
| 2 MCP availability | WORKING: MATLAB, Mechanical and restricted initialize/discovery |
| 3 MATLAB execution | WORKING: batch and MCP arithmetic |
| 4 Mechanical connection | WORKING: fresh API session, arithmetic, cleanup |
| 5 Geometry validity | WORKING for analytical single-capsule partition only; CAD BLOCKED |
| 6 Mesh integrity | Synthetic bar connectivity and DPF node scope only; capsule mesh BLOCKED |
| 7 Solver execution | WORKING: synthetic MAPDL bar |
| 8 DPF extraction | WORKING: .rst displacement match |
| 9 Unit conversion | WORKING: N/mm/MPa analytical relation test; general units DEFERRED |
| 10 Case registration | WORKING: SQLite reopen/idempotence |
| 11 Prefect execution | WORKING: direct and queued deployment Completed |
| 12 Restart/recovery | Registry reopen and prior result preservation WORKING; mid-solve/reboot recovery BLOCKED |
| 13 Ollama inference | WORKING for tiny prompt, full workflow DEFERRED |
| 14 Hermes | BLOCKED: dependency environment |
| 15 OpenClaw | INSTALLED BUT UNTESTED |
| 16 A2A | DEFERRED, disabled |
| 17 n8n events | BLOCKED: no deployment |
| 18 Gmail | BLOCKED: no OAuth/recipient |
| 19 Grafana | WORKING: health only |
| 20 Backup/restore | WORKING: source/config archive hash restore |
| 21 Permissions | WORKING: negative boundary tests and MCP denial |
| 22 Invalid inputs | WORKING: schema tests plus Failed Prefect run preserving previous results |

The complete 24/7 platform acceptance criteria are NOT met. No physical self-healing predictions are validated. Component status details: COMPONENT_STATUS.md.
