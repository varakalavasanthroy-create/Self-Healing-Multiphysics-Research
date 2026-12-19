# SHC Research Controller — Windows local-first starter v0.1

**Status: starter package tested in an isolated Python environment. NOT installed on your Windows desktop. NOT a verified 24/7 ANSYS research deployment.**

Built for your existing Windows research project: microcapsule-based self-healing polymer composites, ANSYS Fluent/Mechanical, MATLAB, OpenClaw/Hermes, and optional Prefect. It provides a safe execution/control scaffold without needing Codex, paid cloud tokens, or new agent frameworks.

## What runs now vs. what must be connected

**Functional immediately after setup:** local-only controller, token-protected job intake, SQLite WAL state, restart detection, single sequential worker, approval gates, read-only file inventory, conservative audit report, basic status page, optional local Ollama draft, and Windows logon-task script.

**Disabled until you connect audited existing scripts:** research-paper extraction, real MATLAB execution, PyMechanical/PyFluent solver stages, numerical validation, and final scientific report generation. Default research jobs stop at the first unavailable stage. No model outputs are synthesized to conceal missing evidence. MCP/skills directories are integration templates, not claims that MCP servers have been installed.

**Not included:** a new Telegram poller, public phone portal, direct GUI automation, a Prefect installation, autonomous installation of all plugins, or automatic experimentally validated healing claims.

## Quick setup (Windows PowerShell)

1. Extract this ZIP into a **new separate directory**, for example `C:\SHC-Agent-Control`. Do not extract it on top of your research results.
2. Open PowerShell in that folder. Use Python 3.12 shown in your prior screenshot.
3. Copy the example configuration, then edit the `project_root` if needed:

```powershell
Copy-Item .\config.example.json .\config.json
notepad .\config.json
py -3.12 .\shc_controller.py check
```

4. Generate an evidence-limited report of files already on disk:

```powershell
py -3.12 .\shc_controller.py test-audit
```

Report files are placed under `data\reports`. `AUDIT_FINISHED_UNVERIFIED` means file inventory, **not** physical validation.

5. Start the local controller in a PowerShell terminal:

```powershell
.\scripts\start.ps1
```

The first start creates `data\local_token.txt` in the separate controller folder. Treat it as a password. The controller listens **only** at `127.0.0.1:8765`.

6. In another terminal submit an audit job:

```powershell
.\scripts\submit-audit.ps1
```

7. View the local status dashboard: `http://127.0.0.1:8765/` (HTTP Basic user `shc`, password = the content of `data\local_token.txt`). All API endpoints except `/health` require authorization.

8. When approved by university IT, optionally register automatic startup **after Windows user logon**:

```powershell
.\scripts\register-logon-task.ps1
```

This does not run before user logon, prevent sleep, launch ANSYS solvers, configure networking, or prove 24/7 uptime. Ensure authorized power settings, operator accounts, licensing and watchdog policies before relying on unattended operation.

## Submitting a research job

```powershell
.\scripts\submit-research.ps1 -Instruction 'Analyze the saved Fluent capsule-release evidence, then cross-check with MATLAB'
```

The job first inventories the workspace, then stops with `BLOCKED_UNCONFIGURED` at literature until you attach an existing audited script. See `docs\SCIENCE_GATES.md`. Do not add new solver commands as a reaction to a single chatbot prompt. Edit local config only after reviewing the script, its licenses, output location and resources.

## Local AI advisory (Ollama)

Ollama must be running. Your screenshot indicated `qwen3:4b` was installed. The `/draft` endpoint accepts one role and prompt and returns **DRAFT_NOT_VALIDATED**; it never executes MATLAB or ANSYS:

```powershell
$token = (Get-Content .\data\local_token.txt -Raw).Trim()
$payload = @{role='physics';instruction='Identify missing calibration evidence needed for shell rupture'} | ConvertTo-Json
Invoke-RestMethod 'http://127.0.0.1:8765/draft' -Method Post -ContentType 'application/json' -Headers @{Authorization="Bearer $token"} -Body $payload
```

The configured `evidence_summary_file` is read as untrusted context only (max 9,000 characters); the model cannot claim to have read all 39 full texts. Drafts are saved under `data\drafts` and are never trusted simulation inputs.

## How this fits your **existing** stack

```
Phone / Telegram -> existing OpenClaw gateway -> approved local HTTP bridge
                               |
                     SHC controller / state registry
                       |            |
                     Ollama       staged approval
                  (advice only)       |
                 existing paper/MATLAB/PyAnsys scripts -> native solver artifacts
                               |
                   independent numerical verification -> report
```

- **OpenClaw/Hermes:** existing message intake. Do not create a second bot listener. For OpenClaw `EPERM`, inspect the service execution identity, agent workspace/sandbox and tool allowances before bridging. Windows PowerShell reading the directory does not prove a sandboxed agent can.
- **Prefect:** when you recover your original Prefect environment, keep it as the authoritative numerical execution scheduler. Do not simultaneously launch identical solver jobs from this controller and Prefect. A trusted stage adapter can submit to the EXISTING Prefect deployment, subject to idempotency and approvals. This starter has no built-in Prefect client, and its local fallback queue is not a production replacement for Prefect.
- **MCP:** configure actual servers within the existing Hermes/OpenClaw client, using `integrations/mcp_servers.example.json` only as an inventory. Optional `integrations/mcp_probe.py` uses the official Python MCP SDK to list tools of a reviewed server, without calling any tool.
- **Skills:** copy/merge the sample skills after audit into your approved agent skill directory. These are instructions, not additional computation processes.
- **Plugins:** ChatGPT app plugins, MCP clients, local skills and n8n integrations are different connection models. Nothing in this ZIP installs an app or connects a third-party account. Add GitHub, Zotero or Gmail only after explicit authorization.
- **n8n/Grafana/Streamlit/Pixel Office:** keep your installed services. Use `GET /jobs` JSON as an authenticated status feed; use an approved private access layer for any phone dashboard. Do not expose the controller's plain HTTP port to the internet.

## Scientific non-negotiables

Your previous Fluent screenshot proved saved `.cas.h5`, `.dat.h5`, `.trn` and native sequence files at 1,200 steps and 9 microseconds; those are **not enough to claim liquid moved or healing occurred**. Check interface fields at multiple physical times, conservation, boundary backflow and mesh/time-step errors. Uncalibrated mechanical shell rupture, curing and recovery remain BLOCKED.

## Recovery / safety

- On a controller restart, previously `RUNNING` work is marked `RECOVERY_REVIEW`. **Never blindly rerun a partly completed Fluent job.** Inspect existing native solver logs and artifacts before any manual retry.
- Research job instructions are fingerprinted to avoid resubmitting identical text as another job.
- Only trusted, manually configured absolute executable paths may run; execution uses argv with `shell=False`, a dedicated per-job directory, and a timeout. Heavy jobs always need explicit approval; scientific validation is separate.
- Token is local and not printed to logs; protect the controller directory and Windows login. Do not place secrets in Git.
- No remote networking or automatic firewall exceptions are created.

## Verification

```powershell
py -3.12 -m unittest discover -s tests -v
```

Only these isolated tests were run when packaging; **no ANSYS or MATLAB jobs were executed by this package creator.**
