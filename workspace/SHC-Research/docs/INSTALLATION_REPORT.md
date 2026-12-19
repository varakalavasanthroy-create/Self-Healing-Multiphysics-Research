# Installation report

Workspace: C:\Users\Admin\Desktop\vasanth_25mem4r27\SHC-Research

D:/SHC-Research did not exist; workspace was created in the approved current folder. The Python 3.12.14 base runtime is bundled with Codex; the project has an isolated .venv. Runtime independence from Codex inference is achieved; uninstalling Codex may remove this base interpreter, so install a standalone Python 3.12/3.13 before long-term service deployment.

Installed core packages (official package indexes, not ZIP setup scripts):

- prefect 3.9.1
- ansys-mapdl-core 0.74.1
- ansys-dpf-core 0.16.3
- ansys-mechanical-core 0.13.5
- ansys-mechanical-mcp 0.3.1
- ansys-fluent-mcp 0.8.0
- mcp 2.3.0
- fastmcp 4.1.6
- psutil 7.2.2
- pytest 9.2.0
- pyvista 0.49.2

MATLAB MCP v0.16.0 was downloaded from the MathWorks GitHub release and Authenticode returned Valid / The MathWorks, Inc. Its local hash is recorded in matlab-mcp-download.json. requirements.lock.txt captures the resolved environment; no container engine was installed. Existing app configurations, remote access and network security were not changed.

Startup and health: see OPERATIONS_RUNBOOK.md. Downloads required sandbox escalation. A transient package-install race and MCP SDK field/update-setting incompatibilities were corrected before retesting. n8n, Hermes repair, bulk skills, MLflow and extra optimization packages were deferred. Installing Python package docker as a Prefect dependency does not install Docker Engine.
