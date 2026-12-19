Execution: `evidence_workflow_20261108_01`. Date: 2026-11-08 (Asia/Calcutta). Runtime: Python3.12; MATLAB/ANSYS exact versions in actual run records. Input configuration: source-verified papers, conditional intact-capsule working points, private existing Prefect/n8n/Ollama.

# Evidence-driven scientific workflow

The operational order is research problem → paper discovery → authorized full-text analysis → data/physics extraction → theory verification → MATLAB analytical model → structural simulation → CFD → independent validation → calibrated optimization → cited report. Later stages have separate acceptance gates. Three cited papers, real MATLAB/ANSYS elastic execution and source-backed retrieval are verified; this is not a completed physically validated healing system.

```mermaid
flowchart TD
 P[Precise public research problem] --> D[Bounded OpenAlex / Crossref discovery]
 D --> F[Authorized full text + DOI + hashes]
 F --> X[Exact-locator extraction / material applicability]
 X --> H[Hermes scientific reviewers: proposals only]
 H --> R[Physics specification / human law review]
 R --> M[Prefect fixed MATLAB batch]
 M --> S[Prefect fixed structural benchmark]
 S --> V[Independent checks / mesh evidence]
 V --> C{Crack activation and fluid evidence sufficient?}
 C -->|No| O[Open evidence blockers / n8n review]
 C -->|Yes, reviewed| CFD[Approved Fluent job]
 CFD --> E[Independent physical validation]
 E --> OPT[Calibration-gated optimization]
 V --> REPORT[Cited conditional report]
 OPT --> REPORT
```

## Components and authority

Existing kernels, source IDs, formal verification records and application profiles remain preserved. `shc/evidence.py` adds executable strict contracts, append-only papers/facts, FTS retrieval, a bounded search ledger, durable unique case inputs and result classifications. Its database is `research.sqlite` in this versioned package. `scripts/research_evidence.py` generates schemas, imports verified evidence and retrieves original supporting passages. `mcp/research_database.py` exposes one read-only STDIO retrieval tool; it has no shell, solver, write or delegation endpoint. Project MCP configuration is extended without replacing old servers. A running chat must reload its project tools before claiming they appear here; direct MCP initialize/retrieval is tested.

`integrations/scholarly_discovery.py` supports at most3 first-page records per approved public question, no retries and a durable3-query/provider budget. Raw metadata remains unreviewed until a full text is acquired and inspected. OpenAlex and Crossref actual calls succeeded; repeated OpenAlex query was suppressed. No new API account/key or paywall bypass was used.

Hermes has seven fixed reviewer roles. It receives only bounded supplied evidence through the existing authenticated local OmniRoute→Ollama route, with no cloud, tools, nested delegation or self-approval. A fixed proposed next role is not execution permission. LLM prose never becomes MATLAB/APDL/Fluent code or a material parameter. Numerical Prefect jobs continue without Hermes, Codex, OpenClaw or Ollama. Actual reviewer smoke/round evidence is stored under integrations/; schema validity is not scientific approval.

Prefect is the sole scientific dispatcher. `workflows/evidence_research.py:evidence_baseline` checks3 original full texts and3 exact quoted facts, runs MATLAB first, then3 sequential fixed intact-cell meshes and a MATLAB comparison. Shared `shc-heavy-solver` capacity remains1, numerical retries0, resource reserves8GiB RAM/20GiB disk, solver2threads. OS locks also coordinate with older adapters. The native fixed MAPDL batch creates no new gRPC listener; PyDPF reads actual result files in-process.

The existing `scripts/serve.py` and watchdog now serve both original `synthetic-verification` and new `evidence-first-elastic-baseline`. Both remain unscheduled; 24/7 availability does not mean repeated uncontrolled simulations/searches. Current logged-in startup/recovery mechanism is reused, without installing a new Windows task or claiming unattended-reboot verification. Existing MATLAB/ANSYS application configurations are preserved.

## Running and retrieving

From the project root using the existing .venv Python, set PREFECT_API_URL=http://127.0.0.1:4200/api and run `python -m workflows.evidence_research --request-id <new UUID>`, or submit the fixed named deployment through the local Prefect UI. A duplicate active/failed request is not replayed. A completed identical-input case returns its intact checksummed result. Changed software/inputs require a new identity; do not recycle a request ID.

Retrieve with `python scripts/research_evidence.py retrieve --query "capsule gel"`. Each response contains the DOI, original path, original/derivative hashes, exact location/quote, published-system applicability, evidence class and associated case IDs. Integrity failure is explicit, not replaced by an invented answer.

## Integration state

Zotero10.0.7 imported3 verified paper metadata records through its supported local RIS import (UI reported3 items). No Zotero cloud login, private API key or automatic live API sync was configured. Source files stay in the project; metadata import does not prove PDF attachment synchronization.

n8n now hosts one dedicated authenticated loopback scientific review receipt workflow. It rejects missing/wrong credentials and malformed input; acknowledgments grant no scientific approval and dispatch no jobs. Secrets stay in DPAPI/n8n encryption. The review ledger binds identities and artifact hashes. Gmail's saved credential lacks OAuth token data, so no Gmail delivery or permanent unattended Gmail authorization is claimed.

The structural-to-CFD gate is closed because crack activation/opening, wetting and finite supply evidence are absent. Existing fracture/Fluent results from other reduced benchmarks are retained but not silently promoted to this study. No catalyst formulation is selected. No physical healing recovery or calibrated optimum is claimed.

Read `RESEARCH_TEST_REPORT.md`, `ANALYTICAL_MODEL_VALIDATION.md`, `SCIENTIFIC_VALIDATION_RULES.md` and `RECOVERY_AND_ROLLBACK.md` before submitting further work.
