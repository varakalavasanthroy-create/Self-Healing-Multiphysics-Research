# INTEGRATION MAP — Stage 5

Non-destructive integration: both source projects remain exactly where they are, untouched. "Integration" here means the `claude_code project` now holds the manifests, contracts, and orchestration layer that reference them — not copies or merges of their code.

## Source-to-destination correspondence

| Source | Location (untouched) | Referenced from `claude_code project` via |
|---|---|---|
| Antigravity multi-agent pipeline | `.gemini/antigravity-ide/scratch/self_healing_research/python/agents/` | `03_architecture/AGENT_ORCHESTRATION_ARCHITECTURE.md` (methodology adopted, not copied); `05_integration/N8N_ARCHITECTURE.md` (orchestration trigger point) |
| MATLAB Phase 0-10 | `matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2/` | `03_architecture/MATLAB_PHASE_MAPPING.md` (phase-by-phase mapping); `04_matlab_core/` (additive corrections, addpath-based testing only) |
| Stage 1 evidence | `01_literature/` (already inside `claude_code project`) | Direct — this IS the integrated project's own evidence tree |
| Stage 2 audit | `02_scientific_audit/` (already inside `claude_code project`) | Direct |
| Stage 3 architecture | `03_architecture/` (already inside `claude_code project`) | Direct |
| Stage 4 MATLAB core corrections | `04_matlab_core/` (already inside `claude_code project`) | Direct |

## What Stage 5 actually adds
The orchestration layer (`05_integration/`) that can trigger, route, and log around the above — without any of them being modified or copied. n8n workflows reference these components by ID/path/record, not by embedding their content.

## Components integrated this stage
1. **n8n** — a real orchestration skeleton (`SHM Stage 5 - Research/MATLAB Job Orchestration Skeleton`, workflow ID `M8uT7j83FbLVxOVC`) demonstrating the trigger → build-record → route-on-status → log pattern, using the `SimulationOutput` record shape from `03_architecture/DATA_CONTRACTS.md`. Genuinely created and executed (see `INTEGRATION_TEST_REPORT.md`), not merely designed.
2. **Literature freeze** — `LITERATURE_FREEZE.md`, preventing the unreconciled `research/PAPER_BY_PAPER_EXTRACTION/` growth from silently entering the evidence base used by this integration.

## Components explicitly NOT integrated (per hard rules)
- CrewAI — `NOT USED`. No installation, MCP access, or evidence of availability found in any tool audit this project has run (Pre-Stage 0 through Stage 3).
- OpenClaw — `NOT USED`. Same reasoning.
- Antigravity's own pipeline — not wired into any live trigger this stage (its actual Qdrant/Ollama connectivity remains unverified since Pre-Stage 0, per the Stage 3 architecture's own flagged requirement). The orchestration architecture defines where it *would* plug in, but no live connection was established or tested.
- No scientific equation, parameter, or MATLAB production file was changed as part of integration.
