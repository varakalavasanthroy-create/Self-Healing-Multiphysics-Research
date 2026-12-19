# Security review

All local ZIPs were inspected without execution. Five archives contain symlink entries, enumerated in archive-audit.json; no traversal entry was found. Symlinks are an extraction-review signal, not proof of maliciousness. Declared upstream URLs do not authenticate ZIP origin.

The downloaded Workbench ACT bridge is not installed: it has raw execution and application-config modifications. General remote filesystem shell servers are not enabled. Project evidence MCP rejects paths outside its allowlist and resolves symlinks before checking scope. File path policy is not an OS isolation boundary.

No existing app configuration was overwritten, no credentials collected, no email sent, no public server started and no firewall or RustDesk settings changed. Existing Grafana was found listening on :: port 3000; no remote-access test was performed and no binding was changed. New Prefect server binds 127.0.0.1. Its local API has no authentication configured, so only trusted local processes should access it. Ansys session transport retains application defaults.

Material inputs are missing, fracture and CFD are disabled. Solver failures get separate attempt logs with no silent retry. Source backup excludes .env, live databases, result binaries and credentials. Git ignore excludes local state; do not add unpublished materials or real credentials.
