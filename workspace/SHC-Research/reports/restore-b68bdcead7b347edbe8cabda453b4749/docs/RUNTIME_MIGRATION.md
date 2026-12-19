# Standalone runtime migration — in progress

The official installed Python manager verified its python.org release index signature and installed PythonCore 3.12.10 and 3.13.17 independently of Codex. Neither installation altered the running research services. Python 3.13.17 is the selected migration candidate; 3.12.10 is not selected.

Candidate interpreter: C:/Users/Admin/AppData/Local/Python/pythoncore-3.13-64/python.exe.
Candidate environment: .venv-runtime (excluded from Git and source backups).
Installation of requirements.lock.txt is running in execution session 95329. Poll that handle before changing or restarting installation.

Required gates before cutover: dependency check, unit/permission tests, Ansys imports and synthetic solver/DPF verification, MCP checks, Prefect compatibility, idle-state check, update executable paths, controlled restart and queued execution. Keep .venv untouched for rollback. Do not claim the runtime has migrated until these gates pass.

Hermes pm doctor completed with native Python, uv, Node, npm, Git and other tools available; application dependency environment still needs repair. The existing documented pm repair command dispatches to hermes_cli/_early_recovery.py. Review its recovery path and preserve existing configuration before invoking repair.
