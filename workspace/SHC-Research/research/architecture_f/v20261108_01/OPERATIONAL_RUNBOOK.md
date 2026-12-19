Execution: architecture_f_20261108_01. Generated: 2026-11-08T16:11:46.118241+00:00.

Software: MATLAB R2026a Update5; ANSYS2026R1; Python3.12.14 science /3.12.10 isolated coordinator. Exact versions, source hashes and input configurations are in LOCAL_COMPATIBILITY.json, COORDINATOR_REQUIREMENTS.lock.txt and each raw execution record. No experimental target calibration is claimed.

# Operation and recovery

## Normal operation

Use the existing authorized private Telegram bot. `/research analyze` acknowledges receipt and maps only the fixed local-analysis deployment. A unique job ID is returned only after the actual Prefect API accepts it. `/job <job_id>` uses actual run/task timestamps. The existing plugin remains the only Telegram consumer; no extra getUpdates poller was added. The new command's identity/idempotence contract is tested locally, while actual new phone-origin use remains a live acceptance item.

An equivalent desktop-only, authenticated bounded API operation is POST /architecture/analyze with {request_id:UUID}; credentials come from the existing DPAPI helper, not argv/chat. Repeating a submission identity returns its existing durable state; SUBMISSION_UNKNOWN requires reconciliation by Prefect idempotency key. No automatic submission replay follows a timeout.

Dashboard http://127.0.0.1:8501/ has Research, Star Office and JARVIS views. They are projections, not simulation controls. The existing restricted upload stays on Research. GET /architecture/status, /architecture/evidence?q=... and /architecture/analysis/<UUID> require the existing bridge/upload credential. POST /architecture/review additionally requires the separate owner-only review credential and exact pending request/hash; approval is limited to verification intent. No raw SQL, arbitrary deployment, shell/APDL, file path or arbitrary URL API exists.

## Codex capacity / local continuation

Prefect numerical tasks do not depend on a Codex conversation or a local model process. A fixed submitted local review runs without cloud credentials, uses qwen3:4b at configured4096context with no tools and unloads on completion. Admission fails closed when a heavy numerical task owns resources, freeRAM<8GiB, another model is active, or qualification/model digest changes. It does not forcibly unload another user's model. Resource blocks require operator review/resubmission with a new approved identity, not infinite retry.

The existing OpenClaw layer retains its supported provider error/fallback policy. This change does not monitor or infer real Codex subscription exhaustion from generic HTTP429, network failure, invalid authentication or timeout. It adds no secondary provider retry loop and does not fabricate reset times. Existing routing should only resume its primary after actual successful supported provider verification. Standalone Codex CLI/chat cannot seamlessly transfer hidden state, tool calls or a partially executed action to Ollama. Use explicit reviewed request manifests/committed artifacts; never repeat an uncertain external side effect merely because a model changed.

## Startup and restart

Existing least-privilege interactive-login/minute watchdog now also starts the new serving runner when its private runtime.json enabled flag is true. No new Windows task, service privilege, auto-login or scientific recurring schedule was introduced. The original four deployments and runner are untouched. The additional runner serves two manual-only deployments with limit1 and no new webserver. Closing Codex does not intentionally stop those processes; a machine reboot without an interactive login was NOT tested or enabled as a logged-out Windows service. Scheduled tasks were inspected with LogonType3/RunLevel0 for the SHC interactive tasks. Existing Ollama/OpenClaw/n8n startup configurations remain intact; no claim that all user-session apps run before login.

To supervise once from the project directory: `.venv\Scripts\python.exe scripts\watchdog.py`. Never use `openclaw gateway restart` in place of this workstation's supported packaged `clawctl` supervision. Do not restart a live solver or the original runner to recover a model UI.

## Recovery rules

If a model fails, read the stored failure category and checkpoint. Completed roles are not replayed. A role with STARTED but no durable result is OUTCOME_UNKNOWN/BLOCKED; human reconciliation is required. If a queue submission times out, query Prefect by committed idempotency key/receipt before taking another action. If a laptop disconnects after launch, retain its ownership epoch and UNKNOWN outcome; do not run the same MATLAB task on desktop until its original result/termination is reconciled. These host semantics are locally tested; remote network/worker operation remains blocked by IT approval.

If ANSYS reports an error, keep deck/output/RST presence and input hash. Never call an open port or process a successful simulation. No auto-retry is enabled. If extraction fails after a completed solve, compare exact pre-SOLVE geometry/material/deck and source hashes before explicit extraction-only repair. The performed coarse-RST repair is documented, not a general arbitrary reuse mechanism. Check disk/RAM before jobs; existing solver locks and license budgets continue to apply.

Checkpoints/database backup uses SQLite backup API, not copying a live main database without its WAL. Only a fixed local drive may host WAL. Full machine power-loss/reboot, remote laptop and external missed-heartbeat alerting remain untested/approval-gated. External heartbeat and unattended Gmail are not enabled by this change; the previous Gmail OAuth consent/token setup remains incomplete.
