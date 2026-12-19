# OpenClaw / Hermes / Telegram bridge

The controller intentionally does NOT poll Telegram. The user already has an OpenClaw Telegram connection, and two pollers using the same bot token can conflict.

Once OpenClaw's sandbox/EPERM is resolved using supported configuration, the existing gateway may invoke a **scoped local HTTP client** that POSTs `{ "kind":"audit", "instruction":"..." }` to `http://127.0.0.1:8765/jobs` with `Authorization: Bearer <local-token>`. Store the token in the gateway's approved secret store, never in a `SKILL.md` or Telegram message. For research jobs choose `kind=research`, which stops at missing adapters instead of improvising scripts. All solver stages require human approval. Calls MUST originate on the same Windows host: containerized/remote agents do not share its `127.0.0.1` network namespace.

The controller exposes `GET /health`, `GET /jobs`, `GET /jobs/<id>`, `POST /jobs`, `POST /approve`, and `POST /draft` (optional local Ollama advisory). No endpoint accepts arbitrary shell commands. Authenticated Basic login at `http://127.0.0.1:8765/` shows job statuses locally. It is **not** safe to expose this HTTP endpoint to a public network; for phone access, use a separate institution-approved authenticated private dashboard/proxy.

MCP servers should be connected to Hermes/OpenClaw using their supported stdio/client configuration, not launched redundantly by the controller. Only approved read-only MCP tools should be offered for paper and results inspection; license-consuming or arbitrary-code tools require additional safeguards. ChatGPT plugins/apps, MCP servers, and local skill packages are different things, and connecting third-party services always requires user consent.
