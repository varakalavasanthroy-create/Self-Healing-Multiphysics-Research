Execution: `evidence_workflow_20261108_01`. Date: 2026-11-08 (Asia/Calcutta). Runtime: Python3.12; MATLAB/ANSYS exact versions in actual run records. Input configuration: source-verified papers, conditional intact-capsule working points, private existing Prefect/n8n/Ollama.

# Recovery and rollback

## Preserve and inspect

Baseline backup and per-entrySHA256/CRC proof: BACKUP_RECEIPT.json, at the approved D:/SHC-Research-Backups/Evidence-Workflow destination. BASELINE_SNAPSHOT.json covers355 original source/scientific-document files. The original formal records and all old solver directories remain untouched. Accepted executed new-layer source is retained in ACCEPTED_EXECUTED_SOURCE.zip. Final package/backups have separate manifests.

Existing long-running services remain independent of AI. The original watchdog restarts the same scripts/serve.py under the existing logged-in recovery mechanism. The serve script now registers two manual-only fixed deployments with total runner concurrency1. No new Windows startup task, firewall exception, public MCP endpoint or remote laptop link was installed. This run tested restarting the idle existing Prefect serving process, not unattended cold reboot, logout operation or every-service failover.

## Interrupted scientific job

Inspect research.sqlite jobs/events, Prefect run/task states, case input manifest, execution.json, launcher PID/start time, solver.out/.rst and checksums before action. RUNNING, FAILED or OUTCOME_UNKNOWN cases are never auto-replayed. Reconcile a crashed live process using its actual PID/start time and owned artifacts; never kill all MATLAB/ANSYS processes. Keep failed evidence and record the disposition. A changed model/source/input requires a new case UUID. Completed cached results are returned only if all registered artifacts still match.

Stale Prefect concurrency is not automatically reset. During acceptance, an occupied slot last changed2026-11-06 was reconciled only after confirming exactly one waiting current flow, no other running/pending/cancelling flow, no engineering process and both OS locks free. The capacity remained1. Proof is PREFECT_STALE_SLOT_RECOVERY.json. Repeat that audit before any future reset; never clear a potentially owned slot just to proceed. New acquisition waits are bounded120s.

## Evidence/reviews

After source tamper, do not repair a checksum to hide it. Restore a verified original from backup or append a corrected version/new factID with its provenance. Papers/facts/evaluations are append-only. Retrieval exposes a false integrity flag for a changed original or PDF derivative. Restore SQLite using a consistent SQLite backup and PRAGMA integrity_check while respecting current readers; do not copy a live WAL database as if transactionally complete.

Scientific review deliveries commit DELIVERING before HTTP. Unknown/crashed outcomes require reconciliation, not another send. A receipt is never approval. Any recorded human decision must match the current artifact hash; changed artifacts require a new review. Windows-profile decisions rely on local OS access control, not remote identity attestation.

## Reversible integration rollback

Pause only the new evidence-first-elastic-baseline deployment through Prefect; leave original synthetic-verification intact. While no work is active, restore scripts/serve.py from integrations/serve.before.py, restart only the owned idle serving process through the existing watchdog, and verify original deployment polling. Do not restore old research data over new results. The new deployment can remain paused as a historical record.

To disable the new n8n receiver, run the isolated configure_n8n_review.py --deactivate-review helper. It verifies the stored workflow namespace and deactivates only that workflow. Do not delete shared n8n credentials or modify Gmail. Dedicated review secrets remain protected in the existing DPAPI store. The established AI-routing backup helper snapshots n8n and its encryption/config secret material without exposing values.

For project MCP rollback, remove only [mcp_servers.shc_scientific_database] from .codex/config.toml, using integrations/project_codex_config.before.toml for comparison. Preserve all other servers. No global Codex/Hermes profile or full-code-execution MCP permissions were changed.

To return to pre-layer availability, retain this versioned folder, DB, original papers and solver evidence as an archive; disable integrations rather than deleting evidence. DPAPI recovery needs the original Windows profile. Cross-database backups are individually consistent snapshots, not an atomic transaction across all applications.
