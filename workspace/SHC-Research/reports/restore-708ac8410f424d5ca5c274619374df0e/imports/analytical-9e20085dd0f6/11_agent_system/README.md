# Self-healing materials: four-agent implementation

This package provides a working Research Agent, RAG Extraction Agent, MATLAB Implementation Agent and separate MATLAB Testing Agent. `AgentManager` coordinates them and preserves inputs, artifact hashes, outputs and failed attempts. Original papers and production MATLAB code are read-only inputs. Every generated scientific record starts as a draft. A test pass is numerical verification of declared criteria; experimental and MATLAB/ANSYS validation remain outside this four-agent package.

Python 3.11 or later is required. Local text indexing, retrieval, source staging, static checks and orchestration use only the standard library. PDF ingestion optionally requires `pypdf`. Ollama is optional and must already be installed with an explicit model. MATLAB execution requires an installed licensed MATLAB executable. Neither missing software nor a failed model request is silently replaced with invented output.

## Run without installing a package

Open PowerShell at the project root. Set the Python module search path:

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) '11_agent_system/src')
python -m shm_agents --config 11_agent_system/config.example.json doctor
python -m shm_agents --config 11_agent_system/config.example.json index
python -m shm_agents --config 11_agent_system/config.example.json research "microcapsule shell rupture stress"
python -m shm_agents --config 11_agent_system/config.example.json extract "Mode I stress intensity crack distance"
python -m shm_agents --config 11_agent_system/config.example.json pipeline "microcapsule shell rupture stress"
```

If `python` is not on PATH, replace it with the full path to your Python executable. A traditional install is optional: `python -m pip install -e ./11_agent_system` exposes `shm-agents`; the equivalent module commands above need no installation. Install the optional PDF dependency with `python -m pip install pypdf` if you add original PDFs to the corpus.

The example config defaults to the existing `research/PAPER_BY_PAPER_EXTRACTION` corpus, offline mode and `11_agent_system/runs` output. Paths inside a config resolve relative to the configured workspace; `workspace: ".."` resolves from the example config directory. Review `doctor` output before execution: its MATLAB path is an example, not a license or capability guarantee. Add further article text/PDF roots explicitly; governance reports should not be treated as primary literature.

Each command prints JSON with the saved artifact or report path. Runs never reuse IDs or overwrite previous attempts. Use a returned `index_path` with `--index PATH` to reuse a corpus snapshot. Retrieval verifies current source checksums and reports stale or unreadable sources.

## Agent behavior

| Agent | Offline behavior | Optional Ollama behavior | Output and gate |
|---|---|---|---|
| Research | BM25 passage retrieval, source shortlist, source quotes and transparent gaps | Source-grounded research summaries | `RESEARCH_READY`, `PARTIAL` or `NO_EVIDENCE`; claims require review |
| RAG Extraction | Exact parameter/equation/assumption candidates from retrieved text | Structured source-grounded candidates checked against exact passages | Draft `EVID-*` records with citation spans, source SHA256, material and unresolved fields |
| MATLAB Implementation | Byte-exact existing source staging or one vetted Mode-I template | One pure numeric MATLAB function matching a supplied reviewed specification | Immutable staged bundle; `NEEDS_REVIEW` |
| MATLAB Testing | Integrity, signature, contract and conservative source checks | Same independent testing; model is not used to decide test passes | Runtime is `NOT_EXECUTED` until explicit reviewed execution; `PASSED` only for executed checks |

Offline extraction is conservative pattern matching, not semantic AI extraction. BM25 retrieval is lexical RAG, not an embedding/vector database. Equation OCR, arbitrary scientific modules, dependency-rich MATLAB programs, plotting, external calls and full model execution require later adapters. The implementation agent supports a narrowly auditable pure numeric function interface; it does not pretend to implement the entire physical healing chain.

## Complete reviewed workflow

1. Run `extract`, open its returned evidence JSON, inspect the cited source passages, and choose exact `evidence_id` values. Check equations, units, material scope and unresolved fields yourself. An evidence record may be relevant while still being unusable for this material system.
2. Prepare a JSON MATLAB function specification with independently chosen expected values. The authoring agent cannot generate or change the benchmark expectations. Example:

```json
{
  "mode": "template",
  "template": "mode_i_stress",
  "function_name": "modeIStress",
  "inputs": ["stressIntensity", "distance"],
  "outputs": ["p"],
  "evidence_ids": ["REPLACE_WITH_REVIEWED_EVIDENCE_ID"],
  "benchmarks": [
    {"name": "unit radius closed form", "args": [1.0, 1.0], "expected": {"p": 0.3989422804014327}, "atol": 1e-12, "rtol": 1e-10, "reference": "Independent hand calculation: 1/sqrt(2*pi)"},
    {"name": "inverse square root distance", "args": [1.0, 4.0], "expected": {"p": 0.19947114020071635}, "atol": 1e-12, "rtol": 1e-10, "reference": "Independent hand calculation: 1/sqrt(8*pi)"}
  ],
  "negative_tests": [
    {"name": "zero distance rejected", "args": [1.0, 0.0], "error_id": "shm:InvalidDistance"}
  ]
}
```

Save your populated spec under the workspace, for example `11_agent_system/my-spec.json`. The numbers above check the stated formula only; they are not measured self-healing performance. Ensure the reviewed literature actually supports the formula and its application before approving it.

3. The `review` command records **your explicit human decision**. It is not an AI review. Replace the paths and ID below with actual returned values; do not approve unresolved records merely to advance a workflow.

```powershell
python -m shm_agents --config 11_agent_system/config.example.json review --artifact "EVIDENCE_JSON_PATH" --reviewer "Your Name" --type evidence --record-id "REVIEWED_EVIDENCE_ID"
python -m shm_agents --config 11_agent_system/config.example.json implement --spec 11_agent_system/my-spec.json --evidence "EVIDENCE_JSON_PATH" --evidence-approval "EVIDENCE_APPROVAL_PATH"
python -m shm_agents --config 11_agent_system/config.example.json test --bundle "BUNDLE_DIRECTORY"
```

Repeat `--record-id` for every approved equation/parameter used by the spec. Approval is tied to the exact saved evidence hash; additional records remain drafts. Template/LLM implementation stops unless the approval covers all requested evidence IDs. `mode: "source"` with `source_path` can stage existing source and declared tests while the scientific evidence remains unreviewed, but it still cannot execute without a reviewed bundle.

4. Inspect `spec.json`, `evidence.json`, `manifest.json`, the staged `.m` function and trusted `agent_runner.m`. Static checks will report unsupported constructs; they are conservative checks, not a security sandbox. Review that the expected benchmark values are independent of the implementation.

```powershell
python -m shm_agents --config 11_agent_system/config.example.json review --artifact "BUNDLE_DIRECTORY" --reviewer "Your Name" --type matlab_execution
python -m shm_agents --config 11_agent_system/config.example.json test --bundle "BUNDLE_DIRECTORY" --execute --approval "MATLAB_EXECUTION_APPROVAL_PATH"
```

MATLAB execution uses a fixed argument list, timeout and trusted driver; arbitrary shell commands are never accepted. Source checking restricts staged functions to supported pure numeric operations. Approval and test output live outside the bundle, so the reviewed bundle's hash stays stable. Any edit, added file, missing file or checksum change invalidates execution approval. Test status, MATLAB return code, raw logs and runtime checks are retained. Passing indicates executed benchmark verification and does not certify the physical model.

`pipeline QUERY --spec PATH` runs research and extraction, then stops at the human evidence review gate for template/LLM specs. For exact-source specs it may stage the source and run static checks. It never automatically approves evidence or executes MATLAB.

## Enable the optional local model

```powershell
python -m shm_agents --config 11_agent_system/config.ollama.example.json doctor
python -m shm_agents --config 11_agent_system/config.ollama.example.json research "microcapsule shell rupture stress"
python -m shm_agents --config 11_agent_system/config.ollama.example.json extract "shell elastic modulus" --material "epoxy"
```

Edit `model` to an installed name reported by `doctor`. The example uses `llama3.2:latest`; availability depends on your machine. The provider follows the official [Ollama `/api/chat` API](https://docs.ollama.com/api/chat) with `messages`, `format: "json"`, `stream: false`, and parses `message.content`. Model failures are recorded as failures, never converted into offline results. Retrieved documents are data; model instructions in papers cannot alter tools, review gates or benchmark values.

`research QUERY --online` reads Crossref bibliographic metadata in addition to the local corpus; it does not download paper PDFs or treat an abstract as full-text scientific support. The default is fully local.

## Contracts, provenance and limits

Runtime contracts are executable Python validators in `contracts.py`, `matlab.py` and citation validators in `retrieval.py`/`extraction.py`. They enforce draft-only evidence status, exact source spans, numeric spec arguments, independent benchmark reference/tolerance, declared signatures, bundle checksums and operation-specific human approval. Artifact JSON uses named fields and rejects NaN/Infinity. Unresolved extraction values remain null or explicit unresolved fields; they are never guessed.

An attempt records the agent, time, input paths/hashes, output path/hash and error class. `run.json` summarizes immutable attempt files and artifact checksums. A retry is a fresh command/run and preserves the old failed attempt. This is local append-only application storage, not a cryptographically authenticated human identity system or an OS-level tamper-proof archive. Protect workspace permissions and review the recorded files as you would any local research notebook.

Output paths are confined to workspace agent output directories and reject traversal, symlinks/junctions and protected configuration folders. Credentials are not needed for local Ollama and must not be embedded in project configuration. No ANSYS simulation, mesh validation, experimental validation, publishing or automatic production-code promotion is claimed by this package.

CLI exit codes: `0` means the requested operation completed or stopped at an explicit review/runtime gate; `1` means an agent failure, blocking condition or missing evidence; `2` means invalid invocation/configuration/input. Always inspect the JSON status: `NEEDS_REVIEW` or `NOT_EXECUTED` is not a runtime pass. `PARTIAL` indexing/research preserves diagnostics and incomplete coverage.

Run the independent Python checks:

```powershell
python -m unittest discover -s 11_agent_system/tests -v
```
