# Private phone research and verified desktop monitoring

Execution ID: `phone_research_20261108_01`. Date: 2026-11-08.
Configuration: `config.json`. Software: `ENVIRONMENT_AND_REGRESSION.json` and `MONITOR_REQUIREMENTS.lock.txt`.

## Scope and authorization

Only Telegram user/private chat **1438344444** is authorized, through the existing
`@Selfhealingmicro_bot` OpenClaw channel. Native pairing and a private-chat check
were completed after explicit owner approval. Groups are disabled. The bot token
is in the supported OpenClaw secret store and the existing local DPAPI secret
store; it is absent from this configuration and plugin source.

OpenClaw owns Telegram ingress and outbound delivery. There is no second
`getUpdates` consumer. The `shc-phone-research` plugin uses installed typed message
hooks, authenticated commands and staged media. This is an extension, not a bot
replacement or a second scientific scheduler.

## Commands and lifecycle

| Command or action | Permitted behavior |
|---|---|
| `/status` | Existing supported OpenClaw status; no replacement handler |
| `/system` | Actual service responses, fresh Prefect deployment polls, owned runner observation, RAM and disk |
| `/job <UUID>` | Actual Prefect flow/task state, restricted to jobs recorded for this sender/private chat |
| `/research health` | Fixed, approved Prefect metadata-only health flow |
| `/research baseline` | Fixed, previously accepted conditional intact-capsule elastic benchmark; existing solver/resource/license locks apply |
| Other research text | Receipt and scientific approval requirement; no arbitrary command, model change or simulation |
| PDF/PNG/JPEG reference | Secure storage followed by an approved, bounded reference-review flow; no solver or material-law adoption |

An instruction receipt confirms storage of an authorized instruction, not a job.
The handler sends the receipt through OpenClaw before an AI turn is allowed.
The background bridge commits submission intent, then requests the fixed Prefect
deployment. Only a confirmed Prefect UUID produces a queued acknowledgement.
Actual Prefect start times, task start/end times, terminal states and pauses
produce distinct deduplicated notifications. Quick jobs may be observed after
completion; their actual start timestamp is still reported as historical evidence.

The live owner-phone `/research health` path is **VERIFIED**: native message23
created job `b98b8859-3580-44c9-826f-bf2af7709460`, which completed. Start, stage
and completion notifications have confirmed native IDs26–28. The queued notice
client was ambiguous; the owner reported receiving its job ID. It was not resent.
Live phone attachments and `/job` output remain separate acceptance checks.
Native `/status` is preserved; its response content is not inferred from this job.

## Local dashboard and interfaces

Open `http://127.0.0.1:8501/` on this desktop. Use **Refresh verified observations**
for an immediate refresh; the status panel also refreshes every15seconds. Check its
timestamp. The background monitor
continues independently. Current snapshots are generated about every 3 seconds,
subject to service timeouts. Notification delivery runs in a separate thread and
does not block status snapshots; stale snapshots are explicitly labelled.

The new loopback bridge is `127.0.0.1:20131`. Its instruction, reference, status
and job endpoints require separate bridge/upload bearer secrets. Secrets are read
on the server, never sent to the dashboard browser. `/health` checks only the HTTP
handler; it is not a whole-system health assertion. `/metrics` exports metadata
for an existing, approved local Prometheus/Grafana scrape. No Grafana data source
or external scrape was silently provisioned.

`shc/desktop_health.py` distinguishes API responses, deployment polling, process
observations and actual Prefect stages. A MATLAB or ANSYS process is never proof
that a simulation is running. Solver numerical progress requires case output.
Prefect is the sole scientific-job scheduler; the health bridge observes and
submits fixed approved deployments without substituting a second queue engine.

## Reference handling

Storage is under `private/references/<UUID>/`; this folder and the ledger are
restricted to Admin and SYSTEM. Originals receive SHA256 checksums before storage
acknowledgement. Generated UUID paths prevent user filenames from selecting a
destination. Traversal, unsupported types, mismatched magic, active/encrypted PDFs,
oversized pages/images/files and malformed content are rejected or quarantined.

| Capability | Current limit and evidence |
|---|---|
| Telegram bridge download | At most20 MiB; Telegram cloud Bot API's own20 MB limit can be lower; native staging must succeed first |
| Local dashboard upload |100 MiB, loopback desktop access only |
| PDF |300 pages; text/layout extraction through pypdf; bounded parser child60 s / 2 GiB |
| Image | PNG/JPEG;25 million pixels, maximum10000 pixels per dimension; Pillow content verification |
| PDF equations/tables | Text/layout candidates only; semantic equation and table extraction require verification |
| Scanned PDF/OCR | Not qualified; no inferred missing text |
| Local vision | Installed `shc-gemma4:16k` passed one controlled color/letter image; engineering interpretation and graph digitization remain unvalidated |

For engineering drawings/graphs, send images as Telegram documents to preserve
resolution; Telegram photo messages may be resized/compressed. SHA256 describes
the bytes actually received, not a phone camera original.

Original references remain untrusted data. Hermes receives at most the first6pages,1200characters per page, with
page/source hashes (not a claim of complete semantic analysis of a long paper), has no tools or approval authority, and uses the reviewed
local-only route. DOI candidates are checked against Crossref and the document
title; a resolved reference-list citation is not automatically the document DOI.
No PDF or image is sent to an external AI service by this adapter.

The research STDIO MCP now offers `retrieve_reference_pages`; it returns the page,
source SHA256, text SHA256, excerpt and explicit unreviewed classification.
Retrieval and analysis proposals never promote values to approved target inputs.

## Startup and independence

The existing least-privilege login/minute watchdog now starts missing owned phone
monitor and Streamlit processes. It preserves the existing Prefect server/runner
supervision. Streamlit file watching is disabled because this project's
`scripts/watchdog.py` shadows Streamlit's optional watcher dependency; source
updates require an intentional dashboard restart. No working application was
reinstalled and no new Windows startup task/firewall/public listener was created.

Ollama, OmniRoute and AI monitoring remain under their existing separate
supervisor. OpenClaw remains owned by its packaged isolated-session supervisor.
Use `clawctl gateway-service status --json`, not a port-only readiness check.
Its normal CLI `openclaw gateway restart` refuses the external-supervisor mode.
The supported packaged supervisor restart recovered, although its CLI exceeded
the60 second client wait and native startup took several minutes. Confirm actual
health after a timeout before issuing another restart.

These mechanisms require the authorized Windows user to log in. Startup after a
logged-out unattended reboot, power loss, sleep or network outage has not been
demonstrated by these tests. No autologin, power policy or elevated service was added.

## Unfinished external dependencies

The independent external heartbeat client is prepared but disabled. College IT
approval, the approved provider/destination, its independent Gmail alert policy
and a live missed-heartbeat/recovery test are still required. A powered-off desktop
cannot send its own alert. Local n8n's unattended Gmail OAuth is also unverified;
no successful unattended Gmail notification is claimed.

See `MONITORING_ACCEPTANCE_REPORT.md`, `SECURITY_AND_IT_APPROVAL.md` and
`RECOVERY_AND_ROLLBACK.md` for actual tests, controls and reconciliation procedures.
