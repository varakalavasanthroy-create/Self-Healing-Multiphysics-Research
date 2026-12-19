Execution: architecture_f_20261108_01. Generated: 2026-11-08T16:11:46.118241+00:00.

Software: MATLAB R2026a Update5; ANSYS2026R1; Python3.12.14 science /3.12.10 isolated coordinator. Exact versions, source hashes and input configurations are in LOCAL_COMPATIBILITY.json, COORDINATOR_REQUIREMENTS.lock.txt and each raw execution record. No experimental target calibration is claimed.

# Corrected architecture

```mermaid
flowchart TD
  T[Authorized Telegram / existing desktop upload] --> O[OpenClaw supported channel / authenticated loopback bridge]
  O --> P[Prefect: only authoritative job scheduler]
  P --> L[Isolated typed LangGraph coordinator]
  L --> H[Existing Hermes role contracts]
  H --> Q[Qualified local Ollama JSON proposals; no tools]
  E[Hashed full texts + exact source locations] --> L
  L --> A[Durable hash-bound review gate]
  A --> I[Limited verification intent; no automatic solver submission]
  P --> M[Validated MATLAB batch adapters]
  P --> S[Reviewed native Mechanical APDL / PyAnsys adapters]
  S --> D[In-process PyDPF actual RST extraction]
  D --> V[Independent numerical comparisons]
  V --> F[Separate Fluent benchmark; target handoff BLOCKED]
  P --> N[Existing notification outbox / n8n review path]
  V --> R[Local WAL registry; authenticated bounded API]
  R --> UI[Research / Star Office / JARVIS read-only projections]
```

OpenClaw retains channel authorization and ownership of existing provider failover. OmniRoute and existing Hermes credentials/routing were preserved. No second cloud failover loop, proxy-based subscription extraction or fabricated quota reset time was introduced. Native Ollama analysis is explicitly a separate bounded backend using Hermes's reviewed proposal contract; it is not falsely described as a full Hermes CLI turn.

LangGraph1.2.20 is isolated in `.venv-coordinator`. Checkpoint-sqlite3.1.3 stores synchronous local checkpoints with JSON-safe serialization and pickle disabled. Seven fixed roles have a finite step budget, no recursive delegation, no shell, no solver tools and no permission to approve themselves. An interrupted model call with an unresolved STARTED event becomes BLOCKED rather than being automatically repeated. A completed checkpoint resumes without replaying completed roles. [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence) and [interrupt semantics](https://docs.langchain.com/oss/python/langgraph/interrupts) explain why idempotence must be explicit.

Prefect's original four deployment IDs, schedules and application runner remain intact. Two additional manual-only deployments share one new serving runner. Heavy numerical tasks also use the existing `shc-heavy-solver` concurrency capacity and OS locks. No scientific recurring schedule was enabled. [Prefect global limits](https://www.prefect.io/docs/v3/how-to-guides/workflows/global-concurrency-limits) support cross-flow resource admission.

SQLite WAL files stay on a fixed local desktop drive. Clients receive bounded metadata/evidence operations over the existing authenticated127.0.0.1:20131 API, never raw SQL or filesystem paths. Owner review uses a separate DPAPI-protected local key not supplied to OpenClaw or a model. These are application boundaries within the same Windows account, not isolation against a fully compromised administrator. [SQLite WAL](https://www.sqlite.org/wal.html) requires same-host use. The new coordinator initially bundledSQLite3.49.1; its private runtime now uses the already-installed, snapshotted3.53.1 C library, with source hashes and regression evidence in COORDINATOR_SQLITE_RUNTIME.json. Existing applications were not upgraded.

Laptop selection is explicit before launch. A running/disconnected or ambiguous laptop job becomes OUTCOME_UNKNOWN; desktop execution cannot steal it. Epoch/owner checks reject stale completion. These local contract tests do not establish a live remote worker or license portability. No tunnel or remote listener was created. Off-host routing waits for IT approval, an approved address/TLS/authentication design and licensed execution access.

Evidence → equation/property → approved physics specification → input manifest → MATLAB/ANSYS outputs is immutable by hash. The LLM can propose gaps; it cannot convert different-system evidence into a target property. Structural and Fluent stages are one-way only where actual mapped files exist. No fully coupled multiphysics claim is made.
