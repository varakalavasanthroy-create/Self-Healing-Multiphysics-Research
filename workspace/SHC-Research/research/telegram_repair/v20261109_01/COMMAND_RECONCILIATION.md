# Actual Telegram command reconciliation

Execution: telegram_repair_20261109_command_reconciliation; 9 November2026. OpenClaw2026.10.9; controlled Node tests in TEST_RESULTS_V3.txt. Status: EXECUTED backend verification; revised command-help live delivery requires a fresh phone message.

Actual owner messages were inspected in the restricted phone ledger and corresponding gateway metadata:

- Message63: /context. No scientific workflow; REQUIRES_APPROVAL in the historical receipt. Native context handling is now bypassed by both scientific hooks, like native status/system/job handling.
- Message65: /research health, with a space. Authorized receipt, confirmed Prefect run5fc62ee9-d1ad-49ee-8322-9d9cf9fe707e, and COMPLETED. Actual Prefect start/end timestamps are in LIVE_HEALTH_JOB_VERIFIED.json. This was a desktop health check, not an ANSYS simulation.
- Message67: /research_health, with an underscore. Not an approved workflow; no job ID. The revised handler returns exact supported syntax and explicitly says this misspelled command submitted no scientific job.

The generic cache-miss text did not distinguish native or unsupported commands. The revised code preserves native /context and provides typo-specific help. Existing strict sender/private-chat checks, fixed scientific allowlist, deduplication and backend-confirmed acknowledgements remain in place. Five controlled tests passed. No historical receipt was changed or replayed, and no second health job or solver run was submitted for this investigation.

The20/39notification refers to another existing job: the local paper-text draft review. Its progress notification is not a claim of MATLAB/ANSYS execution, accepted paper evidence or physical validation. That job continues independently of the OpenClaw gateway reload.

The previous source is preserved in index.before-command-help.mjs. The tested/deployed source is index.mjs. Gateway readiness must be verified after its graceful packaged reload before claiming the new bot behavior is live.
