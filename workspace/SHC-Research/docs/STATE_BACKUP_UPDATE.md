# Database and validated-result backup

scripts/backup_state.py now snapshots the case registry and Prefect database using SQLite online backup, checks integrity, archives validated result attempts to the approved D:/SHC-Research-Backups destination, restores into a new isolated directory, verifies SHA-256 and repeats database integrity checks.

The first test passed for both databases and 41 archived files. Evidence: reports/state-backup-restore.json. Existing services and result files were not replaced. Separate database snapshots are not an atomic cross-database transaction. Unvalidated/in-progress attempts and credentials are excluded.

Scheduled task SHC-Research-StateBackup runs daily at 02:00 local time, with StartWhenAvailable and a limited interactive user token. This currently needs the account logged in. No retention deletion is configured. Full service restart using a restored database remains a separate acceptance test.

Runtime dependency installation remains live in execution session 95329; poll before attempting candidate validation. Hermes repair and scheduled monitoring already passed (HERMES_AND_MONITORING_UPDATE.md).
