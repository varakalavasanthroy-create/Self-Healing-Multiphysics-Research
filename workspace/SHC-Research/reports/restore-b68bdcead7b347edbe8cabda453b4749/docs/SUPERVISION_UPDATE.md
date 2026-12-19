# Scheduled supervision update

The original Windows PowerShell scheduled action failed with result 1 because script execution was disabled in that host. No execution policy was changed.

The task now invokes scripts/watchdog.py through the project Python executable. Scheduled execution at 2026-11-06 16:45:32 Asia/Calcutta returned LastTaskResult 0. The report recorded a healthy API, existing server and worker, and no duplicate launches. A second manual invocation also completed successfully.

Task: SHC-Research-Watchdog. Triggers: user logon and every five minutes. Privilege: limited, interactive user token. It requires a logged-in account and a running, awake computer. No reboot/logout recovery claim is made. Missing-process restart paths still need controlled interruption tests. Live unhealthy processes are left intact for diagnosis.

Current action supersedes scripts/watchdog.ps1. Runtime still references the Codex-bundled Python base; standalone migration remains pending. Hermes doctor continues in execution session 30676 and must be polled rather than restarted.
