# Codex/OpenClaw and Gmail connection setup — 2026-11-07

Execution: `oauth_connections_20261107_01`. Software inspected: OpenClaw 2026.10.9,
n8n 2.46.6, Windows packaged OpenClaw isolated runtime. Existing engineering
and model routes remain in place. This supplements the operational runbook.

## Evidence collected and changes

- OpenClaw device authorization started successfully but expired after 15 minutes
  without an approved account grant. Do not reuse the old device code.
- A supported browser OAuth login was started for `shc-research`. Its automatic
  localhost:1455 callback timed out; the CLI requested manual completion.
  Neither event proves an authorized Codex connection.
- Fixed `activate_primary.py` to inspect `models status --agent shc-research`;
  previously it inspected the default agent despite using an agent-scoped login.
  Its before copy is retained in `reports/history/`.
- Model status/auth-list currently fail because the gateway's resolved secret
  snapshot contains the removed controlled-fixture provider
  `shc-simulator-70d02964`, although the source has only `ollama` and
  `shc-omniroute`. `secrets reload` succeeded but did not remove the stale entry.
  The external-supervisor installation rejected the CLI gateway restart.
  Invoking the existing Windows recovery task returned success but did not prove
  a new gateway generation. No forced process termination or application reset
  was performed.
- A cosmetic identity-name publication was attempted using supported CAS config
  RPC; the reply failed after the source label changed. The label was restored to
  `shc-research` with the supported CLI. No primary/fallback or tool permission
  was changed by this diagnostic attempt.
- A fresh actual OpenClaw turn completed through `shc-omniroute/shc-local`, with
  the expected marker and native terminal receipt. This is local routing proof,
  not Codex subscription authentication proof.
- Router, Ollama, Prefect and n8n each returned HTTP 200 in the local health check.
  No new MATLAB/ANSYS solve, solver restart, licence change or research-data
  modification was performed.

## Google and local n8n setup

The user explicitly approved the Google policy submission, OAuth client creation,
Gmail API enablement, local encrypted credential storage, send-only scope and
registration of the intended test account.

Project: `gen-lang-client-0907882159` (existing Default Gemini Project).
Application: `SHC Local Research Notifications`.
Web client: `SHC n8n Loopback Gmail`.
Callback, verified from authenticated running n8n settings:

`http://127.0.0.1:5678/rest/oauth2-credential/callback`

Gmail API is enabled. External audience is in Testing mode, with
`varakalavasanthroy@gmail.com` registered as the sole test user. The approved
scope is `https://www.googleapis.com/auth/gmail.send`. No inbox-reading,
deletion or Drive permission is part of this notification credential.

The browser's generated JSON download was not retrievable through its download
event or file-link interface. Instead, visible client details were transferred
through a one-time, CSRF-protected loopback form. It had a random path, strict
Origin check, body-size limit, no request logging and no external dependencies.
It exited after one successful save. This is a **reconstructed client export**,
not a claim that the original Google-generated file was downloaded.

The requested Downloads export has a current-user/SYSTEM-only ACL. A second copy
is protected with Windows current-user DPAPI under `private/`. Exact file paths
are recorded in `reports/gmail-client-local-export.json`; no secret value is in
that report. `prepare_gmail_client.py` validated the client type and exact
callback, stored it as encrypted n8n credential `SHC Gmail send-only OAuth`, and
assigned it to the existing disabled Gmail node. Credential assignment is not
Google authorization, a refresh-token test or a successful email send.

## Required interactive handoff

1. Sign in to the existing local n8n owner account at `http://127.0.0.1:5678/`.
   Its generated local password is separate from the Google password. The
   `show_n8n_login.ps1` helper displays that existing password locally; it never
   changes or submits it. Launch it with the already installed PowerShell 7
   runtime. Windows PowerShell 5 rejected the script under its existing policy;
   no policy was changed. Do not send this password in chat.
2. Open Credentials and select `SHC Gmail send-only OAuth`. Complete **Sign in
   with Google** in the same browser so n8n's browser binding and CSRF protections
   remain intact. Review the account and send-only permission personally. Do not
   transfer browser cookies or disable OAuth browser binding.
3. After the connected credential is confirmed, run `scripts/finish_gmail.py
   --send-test` with the project's `.venv` Python. It enables Gmail and the
   delivery receipt, publishes the existing workflow and checks for a real Gmail
   message ID. Reconcile an uncertain send before retrying.
4. Complete supported OpenClaw account authorization locally. Device sign-in
   may require the account's device-code option to be enabled by its owner. If
   the page fails again, record its exact non-secret error text. Never paste
   passwords, tokens or callback authorization codes into this chat.
5. Resolve the stale native gateway snapshot using its supported host lifecycle
   when idle, then rerun agent-scoped auth status and discover an account-supported
   model. Run `activate_primary.py --model openai/<verified-supported-model>`.
   The helper must obtain a primary-only completed result before enabling local
   fallback. Do not copy subscription tokens into OmniRoute or treat Plus as
   unlimited API access.

The Computer Use skill's linked guidance says “Do not automate user authentication
dialogs.” Sign-in and account consent are therefore user handoffs. They are not
requests for another installation or a new network exposure.

## Continuous-operation limit

Google External/Testing OAuth grants for Gmail expire after seven days under the
documented testing-mode rules. A first successful send does not establish
indefinite unattended operation. Production publishing, app configuration and
any applicable Google verification must be handled separately before making a
24/7 credential-durability claim. No publishing or verification is claimed here.

## Validation records

- `reports/oauth-service-health.json`
- `reports/oauth-local-route-retest.json`
- `reports/oauth-local-callback.json`
- `reports/oauth-gateway-before-restart.json`
- `reports/oauth-gateway-restart.json`
- `reports/oauth-config-publication-attempt.json`
- `reports/gmail-google-setup.json`
- `reports/gmail-client-local-export.json`
- `reports/gmail-client-import-created.json`
- `reports/gmail-client-assignment.json`

The operational unit/regression suite passed 18/18 tests after the scoped-login
guard, client-validation additions and assigned-but-unconsented Gmail activation
guard. A real `finish_gmail.py --send-test` invocation also exited before any
workflow change because Google consent was absent; no test email was sent.
Synthetic client fixtures are clearly
labelled and are not OAuth grants or email-delivery evidence. Historical results
remain preserved.

The masked local n8n sign-in helper was visually observed. The helper does not
submit the login. Copy its existing password, close the helper, and complete
the local browser login personally. A new supported OpenClaw device-code flow
was subsequently started after cancelling only the waiting manual-login CLI;
its short-lived code is intentionally omitted from this durable document.

Sources: [OpenAI authentication](https://learn.chatgpt.com/docs/auth),
[n8n Google OAuth](https://docs.n8n.io/integrations/builtin/credentials/google/oauth-single-service),
[Google Gmail scopes](https://developers.google.com/workspace/gmail/api/auth/scopes),
[Google OAuth overview](https://developers.google.com/identity/protocols/oauth2).
