# Monitoring recovery and rollback

Execution ID: `phone_research_20261108_01`. Date: 2026-11-08.
Inputs: `config.json`; environment: `ENVIRONMENT_AND_REGRESSION.json`.

## First inspect, then recover

1. Inspect the snapshot time, `/system`, actual Prefect run/task states and
   `private/monitor-error.json`. Check `reports/watchdog.json` and recent owned logs.
   A stale cached RUNNING state is UNKNOWN, not a live execution assertion.
2. Run the existing `scripts/watchdog.py` once with the original science Python to
   start missing owned local services. Never terminate MATLAB/ANSYS or reset a
   solver slot solely because a port/process appears absent.
3. For OpenClaw, use supported `clawctl gateway-service status --json`. If an
   intentional restart is necessary after checking active native work, use its
   packaged supervisor. Do not kill all Node processes or reinstall the application.
   The tested native restart took several minutes; a client timeout is ambiguous.
4. Verify native gateway health and Telegram channel lifecycle after recovery.
   The unprivileged Windows live plugin reload currently fails with EPERM while
   creating an SDK symlink. No developer mode or privilege change was made.
   A packaged supervisor restart loaded the staged source without changing security.

## Durable-state reconciliation

`SUBMITTING` is committed before the Prefect call. A lost response becomes
`SUBMISSION_UNKNOWN`; never submit a fresh request blindly. Query actual Prefect
runs using the receipt tag and deployment, inspect their parameters and UUID,
and record an operator reconciliation before updating the ledger. Prefect's
idempotency key is derived from the native account/sender/chat/message identity.
Duplicate channel messages do not create another local receipt or scientific job.

Notifications commit `SENDING_UNCONFIRMED` before native delivery. Only an actual
native Telegram message ID yields `SENT_VERIFIED`. Unknown sends are not replayed
automatically, avoiding repeated notifications. Confirm delivery before manually
retrying a notification. This is an at-most-once automatic delivery policy, not a
guarantee of exactly-once external delivery.

Reference originals and parsed pages survive bridge/worker restarts. Pages are
immutable and hash checked; proposal updates are journalled. A process death in
PARSING/RUNNING is not automatically replayed. Inspect the owned parser/Prefect
state, source checksum and saved analysis before reconciliation. Initial OpenClaw
staged-media queue entries are in memory: if the gateway restarts before verified
storage, unconfirmed files may require resending. No file-received claim is sent
until backend storage and validation succeed.

The one demonstrated pre-inference excerpt-size failure was preserved, reviewed
and reconciled using `scripts/reconcile_reference_contract_failure.py`. That
script accepts only the exact known validation error and an actually FAILED
Prefect job; it does not offer generic partial-inference or solver replay. Failed
job982552a6-899e-48b4-b7cd-2361251f1285 and successful reconciled
job20c03f4d-2464-49ee-ba79-e9bf46f53358 remain separate records.

## Reversible rollback

Wait for active scientific jobs and any file transfer to settle first. Set
`telegram_delivery_enabled=false` to stop the bridge outbox without altering the
native channel or scientific jobs. Disable only the `shc-phone-research` plugin
through the supported OpenClaw plugin CLI; retain authorization and configuration
backups. Do not uninstall the native Telegram channel or delete its secret store.

After reviewing differences, restore `watchdog.before.py` and `serve.before.py`
to their corresponding scripts. The latter preserves the earlier two reviewed
science deployments; it is not the original single-deployment installation.
Stop only verified idle owned bridge/dashboard/serve processes, then run the
existing watchdog. Do not roll back an active Prefect runner. Newly created
manual-only deployments can remain paused; do not delete run history.

Keep `private/phone.sqlite`, its consistent backups, references, test reports,
reconciliation journal and failed attempts. Never replace a live SQLite database
from a ZIP; restore to a new restricted staging directory, verify integrity and
hashes, then plan an explicit maintenance recovery. AI DPAPI secrets are covered
by the existing AI-Routing backup helper. See the newest backup receipts for
paths, manifests and restore tests. No unattended cold-reboot success is claimed.
