# Blockers and deferred acceptance criteria

- Production CAD/mesh/composite pipeline: requires chosen material system, geometry scale, measured properties, experimental sources, model selection and approval of baseline. The elastic bar verifies infrastructure only.
- Fracture/rupture: no calibrated interface, strength or fracture-energy data supplied. Generic stress cannot justify rupture.
- Healing fluid and curing: no wetting/viscosity/kinetics evidence supplied. Fluent and geometry/meshing license entitlements remain unproven even where module folders exist.
- Gmail/phone notification: no recipient or securely provisioned OAuth credentials; no messages sent. n8n not installed or connected.
- Hermes: existing launcher reports no committed dependency environment. Repair would modify an existing installation and is not performed automatically under the preserve-config requirement.
- OpenClaw/A2A: existing processes found, but authenticated protocol/version and policy are unverified. Incoming requests disabled.
- Long-running deployment: local Prefect is running for tests, but reboot/logon startup and worker supervision are not installed. No 24/7 availability claim.
- Recovery: source backup/restore is tested where evidence exists. Running-solver interruption, Prefect DB crash recovery, cancellation and reboot recovery are not yet verified. Do not automatically resubmit interrupted solves.
- Standalone runtime: .venv references a Codex-bundled Python base. For maintainability, migrate to an independently managed compatible interpreter before production.
- GitHub/Zotero integrations and scientific online metadata access are deferred. No library data changed.
- Grafana is health-tested only. Live solver/queue dashboards and datasource configuration are deferred until the status exporter is implemented.
