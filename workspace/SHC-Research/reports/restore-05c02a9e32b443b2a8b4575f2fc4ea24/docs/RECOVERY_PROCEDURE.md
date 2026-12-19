# Recovery procedure

Preserve .prefect, cases/registry.sqlite and all attempt directories. Prefect is authoritative for execution state. Never copy a live SQLite database casually; stop the owning process or use SQLite backup facilities first.

After interruption, inspect Prefect run state and existing solver processes. Do not launch another solver if the prior one is alive. Check its logs and result files. A registry entry is case identity, not proof a solver finished. Only a validated.json record plus the matching Prefect completed state establishes the successful workflow checks.

Rerunning an approved failed case creates a new UUID attempt and preserves the earlier attempt. Do not automatically infer a stale attempt is safe to retry. Solver work has no general resumable checkpoint implementation yet. Reboot/crash recovery remains an acceptance blocker.

Source restore: choose an approved D:/SHC-Research-Backups/source-*.zip, restore to a NEW isolated folder, verify every file against BACKUP_MANIFEST.json, recreate the compatible environment and run tests. scripts/backup.py exercises extraction and hash verification in a new reports/restore-* directory. This does not recover result datasets, credentials or Prefect state.
