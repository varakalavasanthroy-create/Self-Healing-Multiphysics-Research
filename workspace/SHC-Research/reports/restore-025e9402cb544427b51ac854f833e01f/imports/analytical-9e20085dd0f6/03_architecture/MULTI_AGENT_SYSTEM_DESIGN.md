# Multi-Agent Scientific Modeling System

## Purpose

This system coordinates literature research, RAG extraction, MATLAB implementation, testing, ANSYS analysis, and independent validation for the self-healing microcapsule project.

The system manager schedules work and enforces evidence gates. It does not invent scientific results and it does not allow an agent that produced a result to certify that same result.

## Agents

| Agent | Main responsibility | Writes | Must not certify |
|---|---|---|---|
| Research Agent | Find, rank, and summarize papers and source passages for a defined question | Research queue, source shortlist, citation candidates | Equation or parameter correctness |
| RAG Extraction Agent | Retrieve source passages and create structured `EquationRecord`, `ParameterRecord`, and `AssumptionRecord` objects with page/section citations | Evidence staging area only | Its own extraction |
| MATLAB Agent | Implement approved equations, adapters, tests, and MATLAB/Simulink runs | MATLAB staging branch and `SimulationOutput` records | Its own code or numerical result |
| MATLAB Test Agent | Run static analysis, unit tests, regression tests, dimensional checks, and reproducibility checks | `TestResult` and failure reports | Physical validity |
| ANSYS Agent | Build and run approved structural FEA cases, export mesh/solver/results metadata | ANSYS staging case/results and `SimulationOutput` | Its own mesh or solver result |
| Validation Agent | Compare MATLAB against analytical benchmarks, MATLAB against ANSYS, and both against experiments where available | `ValidationRecord` | A comparison it generated without an independent review |
| Review Agent | Review evidence, code changes, tests, and claims; detect unsupported promotion or terminology drift | Review decisions and required corrections | Itself; manager resolves final state |
| Agent Manager | Own the workflow state, permissions, retries, approvals, provenance, and final report | Run manifest, audit log, gate status | Scientific truth without passing gates |

The Review Agent is separate from both MATLAB and ANSYS agents. This is essential: a test pass proves execution against a criterion, while validation requires an independent comparison to a reference or physical observation.

## Workflow

```text
Research
   -> RAG Extraction
   -> Evidence Review
   -> MATLAB Implementation
       -> MATLAB Tests
   -> ANSYS Case/Run
       -> ANSYS Output Review
   -> Independent Validation
   -> Final Review
   -> Manager Report
```

MATLAB and ANSYS may run in parallel after the same approved `ParameterRecord` and `SimulationInput` snapshot exist. Validation waits for both outputs. If ANSYS is unavailable, the manager must mark the branch `BLOCKED` or `NOT_EXECUTED`; it must never convert a MATLAB-to-MATLAB comparison into ANSYS validation.

## Manager state machine

```text
CREATED
  -> RESEARCHING
  -> EXTRACTING
  -> EVIDENCE_REVIEW
  -> APPROVAL_REQUIRED
  -> IMPLEMENTING
  -> MATLAB_TESTING
  -> ANSYS_RUNNING
  -> VALIDATING
  -> FINAL_REVIEW
  -> COMPLETED | FAILED | BLOCKED | NEEDS_HUMAN_APPROVAL
```

Every transition records `Run_ID`, agent, timestamp, input checksums, output checksums, status, and reason. Retries create a new attempt record; they do not overwrite a failed attempt.

## Agent contract

Every agent receives the same explicit contract shape:

```json
{
  "agent_id": "matlab-test-01",
  "role": "MATLAB_TEST",
  "mission": "Run the approved MATLAB test plan",
  "input_ids": ["SIM-...", "EVID-..."],
  "allowed_tools": ["MATLAB", "filesystem.read", "filesystem.write:staging"],
  "read_scopes": ["01_literature", "03_architecture", "04_matlab_core", "staging"],
  "write_scopes": ["staging/test-results"],
  "prohibited_actions": ["change equations", "change parameters", "mark validation passed"],
  "output_schema": "TestResult",
  "validation_requirements": ["all declared tests execute", "failure output retained"],
  "escalation_rules": ["missing dependency", "unit mismatch", "test failure"]
}
```

## Shared records

Use the existing contracts in `03_architecture/DATA_CONTRACTS.md` and extend them with these records:

```text
ResearchTask
  task_id, question, scope, required_material_system, status

EvidenceRecord
  evidence_id, doc_id, source_path, page_or_section, quote_or_extraction,
  equation_or_parameter_id, evidence_tier, checksum, extractor_id, review_status

TestResult
  test_id, run_id, test_name, command, expected, observed, units,
  status, log_path, environment, agent_id

ValidationRecord
  validation_id, component, reference_type, reference_id, metric,
  observed, tolerance, status, limitations, reviewer_id

AgentRun
  run_id, parent_run_id, agent_id, input_checksums, output_checksums,
  started_at, ended_at, status, error_class, retry_count
```

An evidence record cannot become `SUPPORTED` until the Review Agent confirms source identity, page/section, material system, units, and value-level applicability. A citation match alone is insufficient.

## Permissions

| Operation | Default permission |
|---|---|
| Read supplied literature and project documents | Allowed |
| Write a draft extraction | Allowed in staging only |
| Modify MATLAB production code | Human approval required |
| Modify equations or model assumptions | Human approval required |
| Change material parameters | Human approval required |
| Run expensive ANSYS or CFD jobs | Human approval required initially; manager may repeat an approved immutable run |
| Mark verification passed | Independent Test Agent plus Review Agent |
| Mark validation passed | Validation Agent plus independent Review Agent |
| Publish final design recommendation | Human approval required |

The production MATLAB source and research corpus remain read-only to autonomous agents. All writes go to a versioned staging area until approved.

## Gate rules

1. `EVIDENCE_GATE`: every model input has a source, unit, material/system scope, evidence tier, and checksum.
2. `IMPLEMENTATION_GATE`: MATLAB changes map to approved evidence IDs and include a test plan.
3. `MATLAB_GATE`: tests pass, logs are retained, and the configured source commit is recorded.
4. `ANSYS_GATE`: geometry, materials, mesh, loads, solver version, convergence, and result files are present. A case export alone is `NOT_EXECUTED`.
5. `VALIDATION_GATE`: comparison method, metric, tolerance, reference, and limitations are explicit. Verification, calibration, and validation remain separate labels.
6. `PUBLICATION_GATE`: no unsupported claim, stale figure, malformed record, or unreviewed parameter remains in the final package.

## Failure handling

- Missing source passage: return to Research Agent with a narrower query.
- Ambiguous equation: preserve `AMBIGUOUS_EXTRACTION`; do not reconstruct silently.
- Unit/material mismatch: block promotion and create a review issue.
- MATLAB test failure: MATLAB Agent may propose a fix; Test Agent reruns it; Review Agent decides whether the fix is admissible.
- ANSYS unavailable: preserve the input deck and report `NOT_EXECUTED`.
- MATLAB/ANSYS mismatch: preserve both outputs, classify likely numerical/model/material causes, and block final validation until resolved or explicitly accepted by a human.
- Agent timeout: retry only idempotent read/test jobs. Never blindly retry a write or expensive simulation.

## First implementation slice

Build the manager and contracts before adding live agents:

1. Create a local run manifest and JSON schemas for the records above.
2. Implement Research and RAG Extraction in read-only/staging mode.
3. Add deterministic evidence validation for IDs, units, page references, material systems, and checksums.
4. Connect MATLAB Agent to the existing MATLAB MCP through an approval-controlled adapter.
5. Add MATLAB Test Agent and immutable test logs.
6. Add the ANSYS adapter with a safe `NOT_EXECUTED` state when ANSYS is absent.
7. Add Validation Agent and independent Review Agent.
8. Add the manager's gate dashboard and final report.

The current project already has useful starting points in `03_architecture/DATA_CONTRACTS.md`, `03_architecture/AGENT_ORCHESTRATION_ARCHITECTURE.md`, and `05_integration/N8N_ARCHITECTURE.md`. The existing n8n workflow is a routing skeleton, so it should be used as an outer trigger/logging layer after the local manager and gate logic are deterministic.
