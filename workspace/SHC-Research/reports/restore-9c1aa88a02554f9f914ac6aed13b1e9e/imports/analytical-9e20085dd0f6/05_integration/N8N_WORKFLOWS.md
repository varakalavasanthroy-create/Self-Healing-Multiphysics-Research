# N8N WORKFLOWS — Stage 5

## Workflow 1: SHM Stage 5 — Research/MATLAB Job Orchestration Skeleton

| Field | Value |
|---|---|
| Workflow ID | `M8uT7j83FbLVxOVC` |
| URL | https://vasanthroy.app.n8n.cloud/workflow/M8uT7j83FbLVxOVC |
| Project | Personal (`varakala vasanth roy`) |
| Trigger | Manual Trigger, "New Research/MATLAB Job Event" |
| Node count | 5 |
| Status | **VERIFIED OPERATIONAL** (genuinely created and test-executed this session — see below) |

### Purpose
Demonstrates the fixed trigger → build-record → route-on-status → log skeleton defined in `N8N_ARCHITECTURE.md`, using the project's own `SimulationOutput` record shape. Scoped intentionally small and credential-free so it could be both created and genuinely tested within this stage.

### Structure
```
New Research/MATLAB Job Event (Manual Trigger)
  -> Build SimulationOutput Record (Set)
    -> Job Completed? (IF: Status == "COMPLETED")
       true  -> Log Success (stub)
       false -> Log Failure/Partial (stub)
```

### Test executions (real, this session)
| Execution ID | Input | Routed to | Output | Result |
|---|---|---|---|---|
| 1 | `{Run_ID: "TEST-RUN-001", Status: "COMPLETED", MATLAB_Phase: 5}` | Log Success | `"MATLAB job TEST-RUN-001 (Phase 5) completed successfully."` | **PASS** — correct branch, correct message |
| 2 | `{Run_ID: "TEST-RUN-002", Status: "FAILED", MATLAB_Phase: 6}` | Log Failure/Partial | `"MATLAB job TEST-RUN-002 (Phase 6) did NOT complete: status=FAILED"` | **PASS** — correct branch, correct message |

Both executions confirmed via `get_workflow_execution` with full node output data, not merely an execution-ID return.

### What this workflow does NOT do (explicitly, to avoid overclaiming)
- Does not call MATLAB.
- Does not call Antigravity.
- Does not send a real notification anywhere (Slack/email not configured).
- Does not read or write any file in either source project or in `01_literature/`.

This is a **routing-logic smoke test**, not an end-to-end pipeline test. Labeled `VERIFIED OPERATIONAL` only for what it actually does (trigger, build a record, route on status, produce a log message) — not for a full research→MATLAB→results loop, which was not built or claimed this stage.

## Workflows NOT built this stage (and why)
- **Antigravity trigger integration** — blocked pending Antigravity connectivity re-verification (Stage 3's own flagged Stage 5 requirement, not yet performed).
- **MATLAB job trigger integration** — would require a webhook/file-bridge from the MATLAB MCP or a file-drop watcher; not built, since it would be new infrastructure beyond "orchestrate what exists," and no such bridge exists yet on either side.
- **Real notification delivery** — would require a Slack/email credential the user would need to explicitly grant; not requested, not configured.
