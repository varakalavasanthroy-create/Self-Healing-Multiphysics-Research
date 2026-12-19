# Actual monitoring and reference acceptance

Execution ID: `phone_research_20261108_01`. Date: 2026-11-08.
Configuration: `config.json`; exact versions and tested source hashes:
`ENVIRONMENT_AND_REGRESSION.json`, `MONITOR_REQUIREMENTS.lock.txt`.

## Outcome

The authorized private Telegram channel, local monitoring/ledger, fixed Prefect
deployments, restricted reference storage, source retrieval and Streamlit desktop
upload are implemented. The owner-phone health command/job and start/stage/completion notifications
are verified. Live phone attachments, `/job` output and external Gmail heartbeat
acceptance remain open. This is not an assertion of unattended 24/7
availability, remote-network approval, engineering image-reading accuracy or
physical validation of the composite model.

| Check | Actual result/evidence |
|---|---|
| Existing scientific baseline preservation |355/355 frozen source/document hashes unchanged |
| Python regression |95 passed,0 failed; final duration10.73s |
| Native plugin unit tests |3 passed; authorization, staged-path containment and safe registrations |
| Live bridge access-control tests |5/5 rejected as expected:401 missing/wrong key,400 malformed upload,403 wrong sender/unowned job |
| Real successful Prefect job |327e1021-473c-4053-bb3f-0d3b9002f12f, COMPLETED with actual start/end |
| Real controlled Prefect failure |55a119fa-74f9-46b3-a44c-d4b32bf0b5a4, FAILED |
| Actual stopped serving runner |STOPPED_VERIFIED_LOCAL; queued job1562ea67-cf2d-4158-85d2-86f130eb3591 had no start time |
| Existing watchdog worker recovery |The same queued job completed after recovery; no duplicate job |
| Client network disconnection |Clearly labelled injected TimeoutError; SUBMISSION_UNKNOWN and exactly one attempt; institutional network unchanged |
| Missed heartbeat |Clearly labelled simulated241 s gap; external transmission/alert blocked by approval gate |
| Native Telegram owner approval |Pairing verified and private chat confirmed; only1438344444, groups disabled |
| Native outbound Telegram |Actual confirmed message15 before restart; message16 after restart reconciled in native logs without resend |
| OpenClaw plugin |Loaded/enabled with2hooks,2commands and staged-media service; diagnostics empty in runtime inspection |
| Packaged OpenClaw restart |Recovered through `clawctl`; client wait timed out, subsequent native status/health/channel readiness and startup logs confirmed success |
| Prefect independent of AI restart |4e380ad2-4f5f-4b64-a375-44c94db679a8 completed during the recovery check; metadata-only, no solver claim |
| Attachment controls |Actual11page PDF, native ANSYS stress screenshot and convergence graph stored/decoded; disguised invalid executable rejected |
| Dashboard upload |Actual7.7MiB PDF selected, uploaded, parsed and acknowledged through the browser; screenshot retained |
| Reference review |DOI10.3390/coatings15060727 verified against Crossref/title; bounded local Hermes proposal schema verified; no parameters adopted |
| Scientific approval |REQUIRES_REVIEW, not approval; fibre formulation differs from spherical target system |
| Read-only research MCP |Actual initialization and `retrieve_reference_pages` returned2 supporting page blocks without error |
| Local vision |Color/letter smoke passed; actual contour inference contained numerical/mesh-reading errors; engineering extraction NOT QUALIFIED |
| Graph semantics |Initial request blocked by12 GiB RAM guard; one explicit bounded retry has a separate record; neither is validated digitization |
| Live phone health command |VERIFIED: message23, receipt1465414b-3be8-4544-89ca-885684d3d17e, actual completed jobb98b8859-3580-44c9-826f-bf2af7709460; start/stage/completion notices26–28 verified |
| Queued notice client |DELIVERY_UNKNOWN; owner reported a receipt and job ID; no blind replay |
| Notification/status independence |Actual snapshots advanced while native delivery was in flight; `NOTIFICATION_MONITOR_INDEPENDENCE.json` |
| Live phone attachments and `/job` |Awaiting native test; backend controls tested separately |
| Independent external monitor/Gmail |DISABLED/UNVERIFIED pending IT/provider/Gmail authorization and live missed/recovery delivery |
| Unattended reboot/power loss |NOT TESTED; existing supervision requires user login |

## Preserved negative results and corrections

Streamlit initially served an empty shell because its watcher imported the local
`scripts/watchdog.py`. Dashboard-only file watching was disabled, and the actual
browser then rendered services and accepted the PDF. The original scientific
environment was not reinstalled; optional monitoring dependencies use a separate
locked `.venv-monitor` environment.

The initial PDF review failed before inference because1800 character excerpts
exceeded Hermes' existing1500 character per-field contract. Excerpts were reduced
to1200 characters. The failed result and Prefect run were preserved and the exact
pre-inference failure reconciled once using an owner-only guard. Successful
reconciled job20c03f4d-2464-49ee-ba79-e9bf46f53358 produced a valid proposal for
reference35ad0803-e029-40e3-932e-6a9322a1748c. It identified missing quantitative
structure/performance and healing time/environment evidence, not a new approved law.

Live plugin reload failed with a native Windows EPERM SDK-symlink error. No
security setting was weakened. The existing packaged supervisor restarted the
gateway and native logs named `shc-phone-research` among loaded plugins, followed
by Telegram polling readiness. A native warning that its plugin source receipt
could not be recorded by the isolated shared-state broker remains an upstream
diagnostic; local reviewed/staged source SHA256 is retained separately.

The recovery message's client returned CLIENT_OUTCOME_UNKNOWN, but native logs
confirmed `outbound send ok ... messageId=16`. The original ambiguous response and
later reconciliation are separate files. Unknown operations are not blindly retried.

## Test artifacts

- `ENVIRONMENT_AND_REGRESSION.json`, `PLUGIN_FINAL_RUNTIME.json`.
- `HTTP_ACCESS_CONTROL_TEST.json`, `LIFECYCLE_ACCEPTANCE.json`.
- `ATTACHMENT_ACCEPTANCE.json`, `VISION_QUALIFICATION.json`.
- `ENGINEERING_IMAGE_OBSERVATIONS.json`, `IMAGE_INTERPRETATION_AUDIT.md`.
- `TELEGRAM_OUTBOUND_TEST.json`, `RECOVERY_NOTIFICATION_TEST.json`,
  `RECOVERY_NOTIFICATION_RECONCILIATION.json`.
- `AI_RESTART_PREFECT_INDEPENDENCE.json`, `REFERENCE_MCP_TEST.json`.
- `REFERENCE_RECONCILIATION_35ad0803-e029-40e3-932e-6a9322a1748c.json`.
- `dashboard-upload-verified.jpg`, restricted original/parsed/analysis records.

## Remaining acceptance steps

The owner-phone health job and start/stage/completion notices passed. Finish the
native `/job b98b8859-3580-44c9-826f-bf2af7709460` and reference-upload checks.
For one supported PDF/image, verify the file ID, storage checksum and review
completion notice. Local parser tests do not substitute for native channel uploads.

Obtain IT approval and configure the independent heartbeat provider/Gmail recipient
before testing a real missed heartbeat/recovery. Complete local n8n Gmail OAuth
separately. Review startup-after-login versus an approved unattended-reboot design.
Do not disable college networking or create public tunnels for these tests.

Scientific fracture/rupture, finite-volume Fluent transport, approved ROMP kinetics
and experimental fracture recovery remain governed by the existing evidence gates.
No new coupled simulation or physical validation was claimed by this extension.

Later live evidence: `LIVE_PHONE_JOB_TEST.json`, `NOTIFICATION_MONITOR_INDEPENDENCE.json`,
`SOFTWARE_REGRESSION_FINAL.json`. No synthetic Telegram message was injected for the owner test.

`LIVE_MESSAGE_DUPLICATION_TEST.json` re-delivered captured native message23 to the
bridge: the same receipt/job ID returned and the total receipt count stayed4.
This was a labelled local replay, not a second injected Telegram consumer.

The actual graph retry completed as unreviewed local machine vision; it is not
qualified numerical digitization. The final dashboard status panel refreshes every
15seconds. Controlled monitor-notification delivery remained DELIVERY_UNKNOWN;
its pending native result was not retried. Start/stage/completion notices26–28
remain the confirmed live job-notification evidence.
