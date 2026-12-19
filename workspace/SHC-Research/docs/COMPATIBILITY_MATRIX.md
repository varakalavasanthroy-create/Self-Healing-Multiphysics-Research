# Compatibility matrix

| Component | Detected / installed | Status and evidence |
|---|---|---|
| Windows | 11 Pro 10.0.26300 x64 | Inventory read outside sandbox |
| Python | system 3.15.2; project 3.12.14 | 3.15 not selected for Ansys; project pip check passes |
| Node | system 26.13.0; Codex-bundled 24.22.1 | Neither is a shared runtime for n8n and OmniRoute archive constraints |
| ANSYS | 2026 R1 v261 | MAPDL solve + DPF extraction verified; other installed modules do not prove licenses |
| MATLAB | R2025b folder; R2026a Update 5 tested | Batch test and MCP evidence in reports |
| Prefect | 3.9.1 | Persistent localhost server and completed numerical flow |
| Hermes | executable found | BLOCKED: missing committed dependency environment |
| OpenClaw | tray/session processes found | INSTALLED BUT UNTESTED: gateway protocol/version not qualified |
| Ollama | 0.40.15; gemma4:e4b (6.6 GB stored) | See local-services.json for bounded inference test; not agent qualification |
| Grafana | existing service and port 3000 | Health test only; no datasource changes |
| Zotero | registry 10.0.7 | INSTALLED BUT UNTESTED; library untouched |
| RustDesk | registry 1.5.1, running | INSTALLED BUT UNTESTED; security settings untouched |
| Git | 2.56.0 | Project initialized, no research results staged |
| Codex CLI | 0.167.0-alpha.3.2 | Development only |
| n8n / Docker / WSL | no n8n command or Docker CLI; WSL reports not installed | DEFERRED; no virtualization installed |

Hardware: about 31.7 GiB usable RAM, about 17.5 GiB available at initial audit; RTX A400 4094 MiB, 827 MiB used initially. C: had about 145 GiB free and D: about 794 GiB. These are point-in-time readings. Source and scratch are currently on C:. Backup destination D:/SHC-Research-Backups was explicitly approved. Physical disk mapping was not established; drive letters alone do not certify media separation.
