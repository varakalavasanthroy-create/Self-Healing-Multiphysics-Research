# Architecture

Prefect owns execution state and orchestration. SQLite stores case identity and immutable parameter payloads, not a competing job-status queue. Each attempt has a UUID result directory. The flow validates fixed-schema inputs, checks resources, takes the strict shc-heavy-solver concurrency slot, executes MAPDL with two cores, validates FL/AE displacement and extracts DPF fields. No automatic solver retries are configured.

The verified pipeline is a synthetic one-dimensional elastic bar, not a microcapsule model. Capsule parameter volume checks exist but CAD, mesh and physics validation remain separate work. MATLAB has a fixed-operation adapter and verified batch arithmetic; it is not a mandatory step in the bar solve.

Codex is a development tool. Prefect and numerical programs run independently of model inference. Hermes/OpenClaw may eventually submit allowlisted approved cases to Prefect; currently no incoming message interface exists. n8n notifications are not connected. No second queue exists in agent tools. Source-based backups are verified separately from live Prefect database recovery.

Sources consulted: [Codex MCP](https://developers.openai.com/codex/mcp), [skill format](https://developers.openai.com/plugins/concepts/skills), [Prefect concurrency](https://www.prefect.io/docs/v3/how-to-guides/workflows/global-concurrency-limits), [n8n npm lifecycle](https://docs.n8n.io/deploy/host-n8n/install-options/install-with-npm.md). Current n8n docs mark npm deployment deprecated from 3.0; no automatic install was attempted.
