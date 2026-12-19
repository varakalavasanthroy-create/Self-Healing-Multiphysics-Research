# Security boundary and remaining IT approval

Execution ID: `phone_research_20261108_01`. Date: 2026-11-08.
Inputs: `config.json`; environment: `ENVIRONMENT_AND_REGRESSION.json`.

## Current authorized local connections

| Interface | Binding/purpose | Access control |
|---|---|---|
| Phone bridge20131 |127.0.0.1; fixed workflow receipts/status | Separate DPAPI bridge/upload secrets; explicit sender/chat IDs |
| Streamlit8501 |127.0.0.1; desktop status/upload | Local Windows session boundary; no remote exposure |
| Prefect4200 | Existing127.0.0.1 API | Existing local boundary retained; no authenticated remote API is claimed |
| Ollama11434 | Existing127.0.0.1 | Reviewed local-only adapter; no new public endpoint |
| n8n5678/Grafana3000 | Existing local services | Existing settings preserved |
| OpenClaw | Packaged isolated-session gateway | Native supported authorization/secrets; explicit Telegram allowlist; groups disabled |

Local administrators and the authorized Windows profile remain trusted. Loopback
alone is not multi-user authentication. Do not forward these ports, bind them to
0.0.0.0, publish them through a tunnel, or expose MCP/RDP/Prefect to the Internet.
Remote access would require a separate approved private-network/authentication design.

The bridge key's separate restricted handoff file gives the packaged OpenClaw
identity read access only to that key. Research originals and Admin's project are
not shared with that identity. The plugin can read only canonical staged inbound
media contained under its own inbound root. Agent tools cannot browse the bridge
key file. Native SDK hooks require conversation access and explicitly prohibit
prompt injection. Documents/images are treated as reference data, never instructions.

## Independent heartbeat approval request

Before enabling the template, obtain a written approval file covering:

1. The selected external heartbeat provider and exact HTTPS hostname, outbound
   TCP443, frequency60seconds and grace180seconds; no new inbound college port.
2. Metadata shared: UTC observation time and verified aggregate service-health
   boolean only. No research text, files, credentials, personal messages or case data.
3. Account owner, allowed retention, Gmail recipient and alert/recovery policy.
4. Permission to conduct an intentional missed-ping test without disabling the
   institutional network or firewall.
5. Whether off-campus/private network access is permitted; this deployment does
   not establish it.

Record the approval's path and SHA256 in `config.json`. Store the check URL
separately as DPAPI secret `SHC_EXTERNAL_HEARTBEAT_URL`; its UUID is a credential.
Use the reviewed provider's independent Gmail destination and enable both missed
heartbeat and recovery notifications there. Configure60second checks with180second
grace. The prepared client rejects redirects, nonapproved hostnames, missing or
changed approval, URL credentials, queries and fragments. Unknown local health
does not emit a success ping. Confirmed unhealthy state uses `/fail`; recovery
success is sent only when critical services and worker health are verified.

No provider account, subscription, OAuth authorization, external check, new
private-network link or firewall change was created by this monitoring extension.

## Credentials and failure handling

Do not paste passwords, bot tokens, OAuth secrets or pairing codes into chat/logs.
DPAPI restore requires the original Windows profile/key material. A restricted
backup archive is not a portable login credential. n8n Gmail OAuth consent must
be completed locally before claiming unattended delivery. External alerts remain
disabled until the approval and live provider tests succeed.
