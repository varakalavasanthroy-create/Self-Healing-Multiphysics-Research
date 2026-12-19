# Two-computer deployment — staged, not enabled

## Observed baseline

Desktop audit: 2026-11-06. NetBird daemon reports NeedsLogin. Prefect listens on 127.0.0.1:4200. n8n was observed listening on :: port 5678; its launcher now specifies N8N_LISTEN_ADDRESS=127.0.0.1, effective after a controlled restart. Firewall reachability has not been verified. No laptop connection or IT approval has been supplied. Existing scheduled services predate this deployment; no new distributed scheduling is enabled.

Local Prefect pools `desktop-ansys` and `laptop-matlab` now exist with concurrency limit 1. The watchdog and n8n logon tasks are present. The pools do not imply remote access or authentication.

## Architecture and approval gates

Laptop process worker -> approved encrypted private network -> authenticated HTTPS gateway -> localhost Prefect API. Desktop process worker uses the same authenticated API. Keep MCP on localhost and RDP unexposed. Create separate desktop-ansys and laptop-matlab process pools only after connectivity and API authentication tests. Pool names alone are not authorization boundaries: restrict deployment creation and worker credentials at the gateway, or use an orchestration product with verified role enforcement.

Before enrollment, record college IT approval, approved network provider/management endpoint, permitted peers and ports, and laptop owner authorization. Before remote use, validate gateway authentication, TLS certificate verification, rejected anonymous requests, and firewall restrictions. Store credentials in an OS protected credential store; never in manifests, source files or logs. Previously shared passwords and bot tokens must be replaced before reuse.

## Required execution order

1. Test approved peer connectivity, including denied access from an unapproved peer.
2. Run fixed remote Python smoke operation; record interpreter/version and host identity.
3. Run fixed MATLAB -batch operation on laptop; check exit status, finite numeric output and expected units/value.
4. Transfer its small JSON result and verify manifest identity, size and SHA-256.
5. Run reviewed Mechanical example, verify convergence and numerical tolerance, then archive inputs, logs and results. Existing MAPDL verification does not establish Mechanical validation.
6. Send one explicitly identified success email through authenticated Gmail and record provider acceptance.
7. Only after these pass, enable distributed schedules and startup recovery.

## Durable execution contract

Use UUID case and attempt IDs. Immutable manifests specify schema version, approved operation/version, canonical input digest, units and resource bounds. Do not accept code, shell expressions or arbitrary paths. Maintain durable states: accepted, staged, running, succeeded, failed, interrupted, awaiting-review. Enforce unique submission keys in a transactional registry. Reserve work using leases and fencing tokens; expired leases require reconciliation with surviving solver processes before retry. A laptop timeout does not prove its calculation stopped. Fallback to desktop MATLAB requires a new fenced attempt and discarding late results from the old attempt.

Transfer only allowlisted JSON/CSV/numerical archives over authenticated transport. Stage within a dedicated spool, reject traversal/symlinks and oversized files, validate schema/checksum/units before atomic publication. SHA-256 checks integrity, not sender authentication. Preserve original research files. Archive immutable attempts; never overwrite prior successful results.

Admit ANSYS jobs only after checking free memory reserve, configured core ceiling and verified available license. Start with one heavy solve. License denial is a recorded failure, not an infinite retry. OpenClaw/Hermes receive only status and approved-operation submission interfaces. n8n receives authenticated completion/failure events through a durable outbox with event deduplication; notification failure must not change solver success.

## Recovery and acceptance tests

Before enabling schedules, exercise restart before/after dispatch, laptop loss during execution, late result arrival, duplicate submissions, malformed units/checksums, solver failure, license denial and failed email delivery. Verify one accepted terminal result, preserved logs and explicit interrupted states. Restore databases and n8n encryption material from a consistent backup into an isolated directory and verify hashes. No restart, network-failure, remote MATLAB or Mechanical acceptance test has passed in this deployment yet.

For incidents: pause new submissions, inspect persisted leases and process ownership, preserve logs, reconcile active solvers, restore only into an isolated location, then resume reviewed jobs. Do not delete existing project data or kill unrelated application processes.
