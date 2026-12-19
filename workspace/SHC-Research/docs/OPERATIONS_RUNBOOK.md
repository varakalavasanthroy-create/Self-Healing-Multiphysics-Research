# Operations runbook

Use PowerShell in the SHC-Research root.

1. Prefect and n8n are configured for logon startup. Verify Prefect at `http://127.0.0.1:4200/api/health` and n8n at `http://127.0.0.1:5678/healthz`. The scheduled tasks are `SHC-Research-Watchdog` and `SHC-Research-n8n`; do not start duplicate instances if the health endpoints respond.
2. Set `$env:PREFECT_API_URL='http://127.0.0.1:4200/api'` and `$env:PREFECT_HOME=Join-Path $PWD '.prefect'`.
3. Check limit: `.venv\Scripts\prefect.exe gcl inspect shc-heavy-solver`. Create it with `gcl create shc-heavy-solver --limit 1` only if absent.
4. Execute only the approved synthetic verification case: `scripts\run-elastic.ps1`.
5. Read the run in http://127.0.0.1:4200 and its unique results directory. A successful result has validated.json with units and DPF extraction. failure.json signals review; it is not an instruction to retry.
6. Tests: `.venv\Scripts\python.exe -m pytest -q --basetemp=reports\pytest-temp` and `.venv\Scripts\python.exe -m pip check`.
7. Local health/model test: `.venv\Scripts\python.exe scripts\local_services_probe.py` (tiny inference and unload only; do not run alongside a solver).
8. Source backup: `.venv\Scripts\python.exe scripts\backup.py`; approved destination D:/SHC-Research-Backups. No retention deletion is performed. Results and databases are excluded.

Configuration: config/research.json documents defaults; actual adapter limits live in code and must be reviewed together when changed. MCP candidates live in mcp/, not installed global configs. Model services and incoming notifications are not required for a running solve. The local automation services recover at user logon; the workstation must remain powered on and logged in for continuous operation.

Upgrade strategy: preserve requirements.lock.txt and audit checksums; build a new sibling environment with the same Python family, install the lock, run schema/unit/permission tests, MCP operations and synthetic solver verification, then switch only after review. Never update active solver workers in place. Some distribution metadata may reference machine-specific paths: inspect the lock before transfer.


## Queued deployment

After the server is healthy, start `.venv\Scripts\python.exe scripts\serve.py`. This worker serves only shc-elastic-verification/synthetic-verification with limit 1. Submit the fixed case with `.venv\Scripts\python.exe scripts\submit_test.py`. The worker was started during this session (PID 26808 at launch); server launcher PID was 37328. Verify process identity before any stop operation. No logon/reboot task is installed. Paused/pending runs require explicit inspection; do not blindly resubmit. A prior test became pending during the initial worker bug and should be reconciled in Prefect before production.
