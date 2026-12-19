# N8N ARCHITECTURE — Stage 5

n8n is the ONLY orchestration tool used or implemented this stage. CrewAI and OpenClaw are `NOT USED` (see `INTEGRATION_MAP.md`) — unverified as available anywhere in this environment across every tool audit this project has run.

## Confirmed real capability
This session has a genuine n8n connection (cloud instance at `vasanthroy.app.n8n.cloud`, personal project). Workflow creation, validation, and test-execution were all genuinely exercised this stage (see `INTEGRATION_TEST_REPORT.md`) — not assumed from documentation.

## Fixed pipeline (per the requested architecture, and Stage 3's orchestration contract)

```
n8n
 |  trigger: new research/evidence event, or a MATLAB job status report
 v
Antigravity / approved agents         [NOT YET LIVE-WIRED -- connectivity unverified, see below]
 |  proposes: a ParameterRecord, EquationRecord, or SimulationInput (per DATA_CONTRACTS.md)
 v
Research Evidence                     (01_literature/, read-only from n8n's perspective)
 |
 v
MATLAB / Simulink                     (existing phase0-10; n8n does NOT perform computation itself)
 |  produces: a SimulationOutput record
 v
Results
 |
 v
n8n
 |  routes on Status; logs/notifies
 v
(back to user / next trigger)
```

## Explicit inputs/outputs per node type used in the skeleton workflow

| Node | Input | Output | Notes |
|---|---|---|---|
| Manual Trigger ("New Research/MATLAB Job Event") | none (manual invocation, or pin data in test mode) | a job-event JSON payload | Represents where a real trigger (schedule, webhook from a MATLAB completion callback, or an Antigravity agent's proposal) would attach later |
| Set ("Build SimulationOutput Record") | raw event JSON | normalized fields: `Run_ID`, `Status`, `MATLAB_Phase`, `Routed_At` | Matches the `SimulationOutput` contract fields from `03_architecture/DATA_CONTRACTS.md` |
| IF ("Job Completed?") | the normalized record | routes true/false on `Status == "COMPLETED"` | No computation — pure routing, per the hard rule that scientific computation never moves into n8n |
| Set ("Log Success", stub) | routed record | a formatted log message | **Stub**: no notification channel (Slack/email) is configured or credentialed. Logging the message is real; delivering it anywhere is not implemented. |
| Set ("Log Failure/Partial", stub) | routed record | a formatted log message | Same stub status as above |

## Provenance
Every record flowing through n8n carries the same `Run_ID`/`Status`/`MATLAB_Phase` fields defined in Stage 3's `DATA_CONTRACTS.md` — no ad-hoc, undocumented field names were introduced.

## Permissions (per Stage 3's `AGENT_ORCHESTRATION_ARCHITECTURE.md`, now applied concretely to n8n)
This workflow is READ/ROUTE/LOG only. It does not write to any scientific record, does not call MATLAB, and does not modify either source project. No credential requiring write access to Antigravity, MATLAB, or the research corpus was configured or granted.

## Error handling / rollback
- The IF-based routing means a job report with an unrecognized `Status` value falls to the "Failure/Partial" branch by default (fail-safe: unrecognized status is treated as not-confirmed-successful, never silently treated as success).
- No retry policy is configured yet — this is a skeleton, not a production pipeline. Stage 6 (if/when this is exercised against a real MATLAB run) should add: a timeout on any real MATLAB-trigger step, a maximum-recursion guard if this is ever looped, and an explicit human-escalation path for the failure branch, per Stage 3's agent-governance rules.
- Rollback: since this workflow performs no writes to any scientific or source-project record, there is nothing to roll back. This remains true only as long as future extensions respect the same READ/ROUTE/LOG-only boundary.

## What is NOT yet live
- No connection from this workflow to an actual running MATLAB session (would require exposing the MATLAB MCP or a file-drop/webhook bridge — not built this stage).
- No connection to Antigravity's actual agent pipeline (its Qdrant/Ollama connectivity is unverified since Pre-Stage 0; wiring a live trigger to an unverified backend would risk exactly the "claim success without evidence" failure mode this project forbids).
- No real notification channel (Slack, email) — the logging nodes are stubs, honestly labeled as such.
