# Recovery and rollback

Execution: master14_20261109. UTC: 2026-11-09T02:31:05.710051+00:00. Software and input configuration: see MASTER14_ACCEPTANCE_REPORT.md.
Status: EXECUTED documentation; reboot/laptop fault tests UNVERIFIED.

1. Query actual Prefect run IDs before any replay: paper eba162cc-f6dd-4c63-a8af-8d573b19cf08; MATLAB ee1bda53-51cd-43b1-a650-c6191041dbf3; native capability 786ed95f-8f29-4b14-99cc-c93499f10a36. Completed is not running. An unknown outcome requires reconciliation with child process and artifacts; do not resubmit automatically.
2. Preserve 39 local draft directories, exact source hashes, original PDF versions, failed parser/solver records and historical verification baseline. Use scripts/query_literature.py for read-only retrieval, not direct remote WAL access.
3. The bounded local review job and fixed MATLAB batch ran outside Codex tool loops. After a Codex limit, already submitted numerical jobs can finish. New scientific decisions remain gated; no claim that a standalone Codex session transfers to Ollama.
4. Existing scripts/watchdog.py starts missing authorized services after login. It must not kill live numerical jobs. A UI reload may terminate only the identified project Streamlit process; do not restart Prefect, MATLAB or ANSYS to refresh a dashboard.
5. Dashboard source backup: architecture_dashboard.before-master14.py.txt. Restore it only if the read-only UI change is faulty; keep new reports/source data. The existing UI may be restarted under the existing watchdog. Never overwrite the evidence database with an old copy to roll back a UI.
6. Use SQLite backup API for a consistent database checkpoint. Verify backup ZIP entry CRC and SHA-256; preserve a manifest and restore only to a new empty folder for checking. Check all 355 frozen baseline files before acceptance.
7. Target measurements, formulation approval, laptop IT authorization and unattended Gmail OAuth remain separate requirements. Do not add keys to chat, disable Windows firewall or expose loopback APIs.
8. Latest test/artifact records are authoritative only within their scope. Successful code or mesh checks do not establish experimental validation or authorize a new physical law.

For the actual Telegram admission failure and verified recovery sequence, see research/telegram_repair/v20261109_01/NATIVE_RECOVERY_RUNBOOK.md. Use the packaged host CLI for session inspection; do not bypass Windows native-module protection.
