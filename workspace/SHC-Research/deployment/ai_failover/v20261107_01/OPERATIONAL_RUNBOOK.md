# SHC local AI routing and recovery

Deployment: `v20261107_01`. Date: 2026-11-07. Execution identity and file hashes: `reports/deployment-manifest.json`.
Use `FINAL_VERIFICATION_REPORT.md` for the actual tested outcomes and open gates.

## Active architecture

```mermaid
flowchart LR
  R[Approved read-only SHC request] --> O[OpenClaw shc-research]
  O -->|Current local route| M[Authenticated OmniRoute on loopback]
  M --> L[Ollama Gemma 16k or 64k on demand]
  H[Isolated Hermes research profile] --> M
  O -. After local sign-in and primary-only verification .-> C[Supported Codex subscription runtime]
  O --> E[Supported fallback logs and completed execution receipts]
  E --> S[Durable transition state and notification outbox]
  S --> N[Authenticated n8n webhook]
  N -. User must authorize Gmail OAuth .-> G[Gmail]
  P[Existing Prefect processes] --> A[Existing MATLAB and ANSYS adapters]
```

OpenClaw owns provider failover for the subscription route. Each production OmniRoute combo has exactly one local target and zero configured combo retries. Hermes has an empty fallback chain in the SHC profile. No cloud connection is configured in OmniRoute. A future approved API-key primary through OmniRoute would require a separate reviewed policy change; ChatGPT Plus is not treated as an API key or unlimited API credit.

The regular OpenClaw main agent and Hermes main profile retain their existing routing. Use the dedicated SHC agent/profile for this integration. The research agent allows read/status tools and denies shell, write, edit, browser, process, cron, nodes and session spawning. This integration does not enable solver submission by an LLM.

## Endpoints and credentials

| Component | Local endpoint | Protection |
|---|---|---|
| OmniRoute | `http://127.0.0.1:20128/v1` | Required API key; SHC key restricted to local model aliases; management login protected |
| Status monitor | `http://127.0.0.1:20130/` | Metadata only; signed simulation events and authenticated delivery callbacks |
| Ollama | `http://127.0.0.1:11434` | Loopback; supervised process disables cloud and demand-loads models |
| n8n | `http://127.0.0.1:5678` | Owner login; authenticated webhook `/webhook/shc-ai-transitions` |
| Prefect | `http://127.0.0.1:4200/api` | Existing loopback configuration retained; no remote access added |

No firewall, RDP, NetBird enrollment, public tunnel or college-network rule was changed. Prefect's existing local API configuration was preserved; this deployment does not implement distributed API authentication.

`private/` is restricted to Admin and SYSTEM. Router secrets use current-user Windows DPAPI. OpenClaw's router key lives in its native write-only secret store and is host-bound to `127.0.0.1`. Its packaged runtime uses Windows identity `Z3-F9`; no access was granted to Admin's research directory. `C:\Users\Public\SHC-Research-AI` contains synthetic fixtures and secret-free configuration, with access restricted to Admin, SYSTEM and that application identity. Temporary private handoffs are removed after use. Never copy credentials into the public configuration JSON or a command argument.

## Normal operation

From this deployment directory, use the existing project Python:

```powershell
$python = '..\..\..\.venv\Scripts\python.exe'
& $python scripts\agent_profiles.py openclaw
& $python scripts\agent_profiles.py hermes
& $python scripts\run_research_agent.py --message-file C:\path\approved-short-request.txt
```

The final command creates a fresh eligible read-only turn and records completed native execution receipts. Requests are limited to 4,000 input characters. The local 16k context cannot carry an arbitrarily large Codex conversation. Keep research results and prompts out of the synthetic shared workspace unless an approved private handoff is used.

Ollama remains available while cloud AI is healthy. Its supervised environment sets `OLLAMA_KEEP_ALIVE=0`, `OLLAMA_NUM_PARALLEL=1`, `OLLAMA_MAX_LOADED_MODELS=1` and a loopback host. The three demand-loading/concurrency settings are also set for the current Windows user; originals are in `reports/ollama-user-env-before.json`. Gemma uses CPU/RAM offload on this GPU. The short 64k-capacity test observed roughly 5.4 GiB of additional system RAM use; this is an observed system delta, not an isolated peak allocation guarantee. Existing engineering resource guards remain authoritative. A full GPU-resident model or simultaneous maximum-size solver workloads were not established.

## Finish the two local authorization gates

1. Complete the supported Codex subscription sign-in in OpenClaw. Choose an account-supported model from the current OpenClaw model catalog. Then run:

   ```powershell
   & $python scripts\activate_primary.py --model openai/ACTUAL_ACCOUNT_SUPPORTED_MODEL
   ```

   The helper requires an OAuth profile, probes the primary with fallback disabled, and enables the local fallback only after a verified primary result. It changes only `shc-research`. A failed probe restores the previous agent model. No subscription token is imported into OmniRoute.

2. Open n8n locally. Its newly initialized owner account uses `varakalavasanthroy@gmail.com`. The generated local n8n password is stored under `N8N_OWNER_PASSWORD` in the DPAPI store. An administrator can retrieve it on this workstation using the `scripts/common.py` `secrets()` helper locally; do not send the password in chat. In the workflow named **SHC AI transitions — receipt; Gmail OAuth pending**, select the Gmail node, create/assign its Gmail OAuth credential, and authorize the intended account. Use the exact redirect URL shown by n8n when registering the Google OAuth client. Then run:

   ```powershell
   & $python scripts\finish_gmail.py --send-test
   ```

   This enables Gmail and its delivery receipt together, publishes the workflow, and verifies a real returned Gmail message ID. Without assigned OAuth, it exits without changing the workflow. The Gmail connector test already sent in this chat does not provide daemon credentials. If the n8n owner password is changed, use the UI rather than resetting the owner account.

## Transition and retry rules

The 2026-11-07 OAuth connection work, current account handoffs and native gateway
snapshot issue are documented in [OAUTH_CONNECTION_SETUP.md](OAUTH_CONNECTION_SETUP.md).
The Google client is imported into local n8n storage; Gmail consent and delivery
must be verified separately before enabling its notification nodes.

The observer consumes supported `model_fallback_decision` events, especially `fallbackStepFinalOutcome=succeeded`, and the request wrapper consumes final `executionTrace`/`terminalReceipt` data. An attempted switch or HTTP stream acceptance is not counted as verified recovery. Billing, unclassified rate limit, authentication, timeout and availability remain separate. Redacted codes and missing reset times stay unknown; billing alone is not labelled confirmed Codex subscription exhaustion.

SQLite records transition state and notification outbox before delivery. Repeated failures in the same fallback state do not create another transition alert. A successful completed primary turn is required to notify recovery. The request wrapper never resubmits an ambiguous failed turn. Native OpenClaw owns its supported cooldown, stickiness and primary retry behavior.

The client records its session ID before submission. A Windows client deadline produces `CLIENT_OUTCOME_UNKNOWN`, an explicitly unverified outcome alert and no automatic resubmission. The server may still finish that turn; reconcile the saved session before retrying. A controlled invalid-model attempt exposed this pipe/timeout edge case and remains inconclusive in its report. A separate controlled descendant-process test verifies that the wrapper now returns within its deadline. A normal real private-file request through the wrapper subsequently completed successfully.

n8n/Gmail are outside the solver path. A refused local TCP connection can be retried because it was not delivered. A timeout or uncertain send is retained as `delivery_uncertain`; check n8n execution history and Gmail before retrying. Gmail's returned message ID is the delivery evidence. Simulation events carry an explicit simulation flag and are not flushed as real backlog when OAuth is enabled.

## Windows startup and recovery

`SHC-Research-AI-Supervisor` runs as the existing user, least privilege, at login and every minute. It runs `scripts/supervisor.py`, which starts missing Ollama, this router and the metadata monitor. It reuses the packaged OpenClaw recovery task when its session host is absent. It never terminates MATLAB, ANSYS, Prefect or an unknown listener. Live but hung processes are reported for inspection rather than killed in the middle of an operation.

The existing Prefect watchdog and n8n task remain separate. n8n's existing restart policy is one minute with 999 retries. This deployment's Python launchers do not require an active Codex app, Hermes or model request. Their pinned executable files must remain present on disk.

**After login:** the supervisor task was invoked and tested in the current session; its actual logon trigger is installed. **After an unattended reboot before login:** this is an interactive-user configuration and is not guaranteed to start. No SYSTEM service, auto-login, reboot or logoff was performed. The earlier approved operating mode remains logged in, awake, with recovery at login. Reboot/logoff testing requires arranging safe interruption of current applications first.

Check `reports/status.json`, `reports/supervisor-status.json`, the Task Scheduler history and the protected logs. To recover a missing local component, run `scripts/supervisor.py` once. For a hung router, inspect active requests and saved receipts before an intentional restart. For a lost AI response, inspect the native session/run and durable job state before submitting another operation.

Standalone Codex CLI/Desktop sessions cannot automatically migrate their hidden execution state, pending approvals or partially executed tools into Hermes/Ollama. This integration covers eligible OpenClaw-routed requests. It does not automatically resume the current Codex chat when its subscription allowance ends. Engineering jobs already submitted to Prefect continue under their own durable state and concurrency rules.

## Backup and rollback

See `reports/backup-receipt.json` for the HDD archive and restore verification. The separate `SHC-Research-AI-Backup` task runs at 02:15 in the approved logged-in mode and starts when available after a missed run. It leaves the existing research backup task unchanged. The archive preserves source/configuration/test evidence and hot SQLite backups, with sensitive configuration wrapped by DPAPI. DPAPI recovery requires the original Windows user profile; a replacement workstation requires new local credentials/OAuth authorization. Cached dependencies and base model weights are not duplicated in this small deployment backup. Preserve the existing Ollama base model and project backups. Archives are retained without automatic deletion; the job defers when the HDD has less than 20 GiB free.

To roll back, disable the **new** AI supervisor task first. Stop only processes whose executable/arguments and listener ownership match this deployment. Restore the three Ollama user environment values from the before record. Remove the SHC provider/secret-provider configuration paths only after checking no other agent references them. Keep native test-agent history; its retired configuration is strict local with only a read-only status tool and no channel bindings. Restore the n8n workflow snapshot if necessary, without resetting or deleting any existing application database. The original research baseline is unchanged. The input ZIP's initial fingerprint and its file-identical upstream snapshot are retained. The original input ZIP is no longer present at its initial path; this task did not delete it. See `reports/input-archive-current-state.json`.

## Reproducibility and sources

The supplied ZIP matched upstream v3.6.1 file-for-file before execution. Exact archive, Node download, npm integrity and native SQLite binary checksums are recorded in `reports/`. The active isolated build applies a documented authentication fix, metadata-only audit adapter and dependency security updates; it is not an unmodified upstream binary. Use its saved `package-lock.json`, Node 22.23.4 and npm 11.21.2. Automatic audit fixes failed under npm 10; the final clean locked installation/build and security scan succeeded under npm 11.

Primary documentation: [Codex authentication](https://learn.chatgpt.com/docs/auth), [Codex app-server integration](https://learn.chatgpt.com/docs/app-server), [OpenClaw failover](https://docs.openclaw.ai/concepts/model-failover), [OpenClaw OpenAI routes](https://docs.openclaw.ai/providers/openai), [OmniRoute upstream](https://github.com/cheaper-inference/OmniRoute), [Ollama chat/keep-alive](https://docs.ollama.com/api/chat).
