# AI routing deployment verification
Execution: `ai_failover_cab7c3ad-8af7-464a-953a-5d6c480c349f`. Date: 2026-11-07T08:11:43.491430+00:00.

**Status: local routing and controlled failover/recovery verified; real Codex primary and unattended Gmail remain open.**

## Verified results

| Check | Actual result | Evidence |
|---|---|---|
| Original archive | 2,169 files matched upstream v3.6.1; no differences before execution | `reports/archive-verification.json` |
| Isolated router build | Node 22.23.4, npm 11.21.2, updated locked dependencies, Next 16.4.5 standalone build | build/runtime/audit records |
| Dependency security scan | 0 critical, 0 high, 1 moderate, 5 low production findings | `reports/npm-audit-after-security.json` |
| Auth/model restriction | Missing key, invalid key and former test-bypass header: 401; unapproved model: 403 | `reports/authentication-tests-after-security.json` |
| OpenClaw actual tool execution | Real local Gemma model returned the status marker after one `read` tool call; no tool failures | `reports/openclaw-gateway-agent-test.json` |
| Hermes actual request | Local response `SHC_HERMES_LOCAL_OK`; its 64k minimum was satisfied | `reports/hermes-runtime-test.json` |
| OpenClaw controlled quota fallback | True; native reason billing, HTTP 429, real local fallback | `reports/openclaw-cooldown-recovery-test.json` |
| Supported cooldown recovery | True; after 660-second wait, same provider configuration, simulated primary won with fallbackUsed=false | same raw native execution traces |
| Negative results retained | Immediate retry produced auth failure rather than recovery; 16k Hermes configuration rejected; Qwen candidate failed tool calling and was removed | initial native/Hermes/model reports and histories |
| Ollama restart | Approved local daemon restarted via supervisor; response verified; no model remained loaded without a keep-alive override | `reports/ollama-restart-test.json` |
| Prefect independence | Same real flow completed correct arithmetic during router/monitor recovery; no solver process terminated | `reports/restart-independence-test.json` |
| Duplicate prevention | Two requests with the same native Prefect idempotency key returned one run ID; test run cancelled without execution | `reports/prefect-idempotency-test.json` |
| Notifications | Authenticated n8n receipt and durable transition dedup passed; one real Gmail connector test sent | n8n, transition and Gmail test records |
| Automated Gmail | OAuth not assigned; send node disabled; guarded finalization refused to activate it | `config/n8n-transition-workflow.json` |
| Dashboard | Live browser render verified required cards | `reports/status-dashboard.png`, `reports/dashboard-test.json` |
| Regression scope | 11 operational contract tests passed; 2,041 frozen research files unchanged | unit-test log and baseline integrity report |
| Client deadline | Controlled descendant-pipe test passed; a separate invalid-model attempt was inconclusive and was not counted as provider failure | `reports/client-timeout-control-test.json`, `reports/terminal-failure-integration-test.json` |

## Active configuration and startup

- `scripts/launch_router.py` is the actual router launcher. `scripts/supervisor.py` is the minute/login task action. It uses the supported built standalone server, not the development server.
- Native OpenClaw paths added: `secrets.providers.shc`, `models.providers.shc-omniroute`, and `agents.entries.shc-research`. The router key is in the native write-only store. The read/status agent is workspace-restricted. Main application routing was not replaced.
- Hermes uses the isolated `private/hermes-local/config.yaml` through the SHC launcher. Its existing main profile remains preserved.
- Production OmniRoute aliases: `shc-local` → `shc-gemma4:16k`; `shc-hermes` → `shc-gemma4:64k`. Each has one local target. No cloud provider connection is registered.
- All checked local endpoints bind to 127.0.0.1. No firewall, remote desktop, private-network enrollment, SYSTEM service or automatic login change was made.
- Startup is at interactive login. Manual Task Scheduler invocation and missing-process recovery were tested. A real reboot/logoff and unattended startup before login were not tested.

## Scope and remaining gates

The controlled primary was a loopback response fixture, not a real Codex account. Its quota was never intentionally exhausted. Actual Codex subscription authentication, supported account model selection and a primary-only success are still required. The guarded activation script leaves local routing in place until those checks pass.

OpenClaw owns subscription failover; OmniRoute is the authenticated local leg. A subscription-to-OmniRoute cloud bridge was not configured or assumed authorized. The native failure log masks some codes: billing does not independently establish subscription exhaustion, and reset time remains unknown when unreported.

The Gmail connector test sent message `1a1b4cb925dbd7b1` to the authenticated account. It does not prove unattended n8n OAuth. Authorize locally, then use `scripts/finish_gmail.py --send-test` to verify a real n8n delivery receipt.

The local 16k and 64k capacity tests were short prompts, not full-context quality benchmarks. Models use CPU/RAM offload. Large Codex sessions and every engineering reasoning task are not eligible local workloads. No active MATLAB/ANSYS solve was used for this restart test; their adapters and historical results were preserved.

Standalone Codex Desktop/CLI execution state cannot seamlessly transfer into another harness. Eligible SHC turns use the documented OpenClaw entry point; Prefect jobs remain independent. Live hung processes are reported rather than killed during an ambiguous operation.

See `OPERATIONAL_RUNBOOK.md`, `reports/deployment-manifest.json`, `reports/vendor-change-register.json` and `reports/backup-receipt.json` for configuration, raw evidence, exact changed files and recovery instructions.
