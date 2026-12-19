# Codex connection attempt and safe recovery

Execution: `codex_connection_20261107_02`.
Date: 2026-11-07. Software: Windows MSIX OpenClaw 2026.10.9 (8b18b55), package 2026.10.900.0; official Codex plugin 2026.10.9, managed Codex 0.160.0. Inputs: existing `shc-research` agent, existing current-profile ChatGPT auth metadata, exact-item migration preview `auth:openai`. Credential values are omitted.

## Current result

**Codex connection is NOT VERIFIED.** The user approved a scoped supported credential import. No migration apply was run and no credential was imported. Primary routing has not been promoted. A new supported agent-scoped device authorization is awaiting the account owner's interactive grant; its short-lived code is deliberately excluded from durable files.

## What was tested

1. Verified the current Windows profile has a ChatGPT-format Codex cache with a refresh token present; did not modify that file.
2. Official plugin was absent. Reviewed the exact host-compatible `@openclaw/codex@2026.10.9` from the npm registry, checked archive integrity and dependencies, and found no install lifecycle scripts. SHA-256: `7cb5f8eb3fed54936e75c96814e74dbae15dfb14284912ce3fc76b52ff6cc0ae`. Latest plugin was not installed because its host requirement differed.
3. Supported installation saved plugin files, but runtime preparation failed with EPERM creating a junction from packaged WindowsApps/app into plugin-captures. Runtime generation replacement was not applied. CLI discovery is not proof of gateway runtime activation.
4. Exact-item migration previews with temporary, individually ACL-restricted staging failed with: `The Codex credential reader could not stop. No credential was imported.` Noninteractive/read-only staging, writable scratch and interactive terminal modes were tried. No importer backup/apply exists because preview failed. All temporary auth staging folders were removed; the original Codex cache was preserved. No raw auth was put in research workspace, OmniRoute or public logs.
5. Disabled the saved Codex plugin through supported configuration. Kept its files for diagnosis, without deleting pre-existing plugin settings. Session catalog remained disabled; supervision, personal-history sharing and native plugins were not enabled.
6. Cleared a pre-existing stale resolved-secret snapshot by a supported, graceful gateway restart while active/waiting/queued work was zero. Existing Windows recovery task launched replacement supervisor PID 38236 / gateway child 14300. Temporary reload/identity fields were restored. Final gateway health RPC returned `ok:true`, duration 26 ms; agent-scoped model status returned exit 0, no OAuth profiles, resolved model `shc-omniroute/shc-local`.
7. Actual post-recovery research-agent request returned status `ok`, winner `shc-omniroute/shc-local`, fallbackUsed false. Exact marker assertion failed; this is a completed local route, not proof of exact instruction following, tool use or Codex success. See raw trace metadata in `codex-local-preserved-retest.json`.
8. Ollama, OmniRoute, Prefect and n8n each returned HTTP 200 after recovery. No new engineering solve, MATLAB/ANSYS process restart or research-file change was made.
9. Corrected activation helper rollback: a successful primary probe followed by failed fallback publication now restores the original model. Existing before-copy preserved in reports/history. Controlled new regression covers this failure. All 19 operational tests passed; these synthetic guard tests do not establish OAuth authentication.

## Scoped source changes

- `scripts/activate_primary.py`: distinguish a verified probe from a committed activation; restore previous route unless activation commits.
- `tests/test_oauth_activation.py`: regression for failure after a successful primary probe.
- Official reviewed plugin archive, metadata and versioned diagnostic reports added. Existing verification records retained.

## Next acceptance gate

The account owner must complete the supported OpenAI authorization in the open browser. If device login reports a disabled-device error, the owner can review device-code authorization in their ChatGPT Security settings; no security setting was changed automatically. Do not send tokens, passwords or callback codes in chat.

Then inspect agent-scoped auth and available models. Default automatic native Codex routing is blocked by the observed plugin preparation failure. A supported explicit OpenClaw runtime compatibility route may be evaluated for the one research agent after authentication; it is not native Codex harness continuation. Never globally change the main agent or silently grant tools. Require a completed primary-only result and actual runtime trace before enabling any fallback or recovery claim.

If native harness is required, isolate the Windows MSIX activation/reader issue and validate an official compatible repair in a backed-up deployment; do not patch signed application files, enable Developer Mode, bypass the reader cleanup guard or weaken endpoint protection. A related upstream issue exists, but it is not proof of the cause on this machine.

The Computer Use skill linked guidance says: “Do not automate user authentication dialogs.” Interactive account sign-in/consent is an owner handoff. Scoping an importer does not authorize manually editing auth databases or disabling credential safeguards.

## Evidence

- codex-plugin-package-review.json
- codex-login-import-plan-error.json
- codex-import-latest-plan.json
- codex-interactive-preview.json
- codex-plugin-rollback-state.json
- codex-before-graceful-refresh.json
- codex-graceful-refresh-request.json
- codex-graceful-refresh-restore.json
- gateway-health-final.json
- codex-models-final.json
- codex-local-preserved-retest.json
- codex-post-import-service-health.json
- codex-connection-regression.json

Sensitive CLI outputs are DPAPI-wrapped under private/. Auth staging was outside the model-readable workspace. Current agent main/local tool permissions and loopback boundaries were preserved. Login-at-startup and unattended-reboot behavior were not retested by this credential task.

## Sources

- [OpenAI authentication](https://learn.chatgpt.com/docs/auth)
- [OpenClaw authentication](https://docs.openclaw.ai/providers/openai/authentication)
- [OpenClaw runtimes and supported auth import](https://docs.openclaw.ai/providers/openai/runtimes)
- [Official scoped migration documentation](https://github.com/openclaw/openclaw/blob/main/docs/cli/migrate.md)
- [Related Windows MSIX startup/junction issue](https://github.com/openclaw/openclaw/issues/167406)
