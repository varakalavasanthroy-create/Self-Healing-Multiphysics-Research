# NUMBERING AND SCOPE CONVENTIONS

Quick reference. Read this before writing or reading any document that mentions "Stage" or "Phase" in this project.

## Three separate numbering systems exist

| System | Range | Where it lives | What it numbers |
|---|---|---|---|
| **Master Stage** | Stage 1 – Stage 10 | `PROJECT_MASTER_ROADMAP.md` (this governance layer) | The overall project-management workflow: research → audit → architecture → implementation → integration → workflow → multiphysics → UQ → optimization → final handover |
| **MATLAB Phase** | phase0 – phase10 | `matlab\SelfHealingMicrocapsule_PHASE0_PHASE10_v2\phase0` … `phase10` | Computational modules of the MATLAB self-healing microcapsule simulation (geometry, mechanics, crack interaction, rupture, transport, healing, population, digital twin, verification, UQ) |
| **Antigravity Phase** | phase0 – phase4 (with sub-stages 4b, 4c) | `.gemini\antigravity-ide\scratch\self_healing_research\` (`python/agents/`, `docs/phase4/`, `configs/phase4/`) | Development phases of the Antigravity multi-agent literature-extraction pipeline itself (agent implementation, provenance infrastructure, real-LLM execution validation, etc.) |

**"Phase 4" alone is ambiguous** — it could mean the MATLAB three-region 3D mechanics phase, or the Antigravity multi-agent system's Phase 4 (real LLM execution). Always qualify: "MATLAB Phase 4" or "Antigravity Phase 4."

## Hard rules (from `planning.md`, restated)

1. There are **exactly 10 main project development stages**: Stage 1 through Stage 10. No Stage 11, no Stage 12, ever.
2. Pre-Stage 0 (environment/path/tool audit) and Pre-Stage 0.5 (Git preservation checkpoint) are **completed preparatory checkpoints**, not additional development stages.
3. The MATLAB `phase0`–`phase10` directories are never renamed or renumbered merely to align with the Master Stage numbering.
4. The Antigravity `phase0`–`phase4`/`4b`/`4c` structure is never renamed or renumbered merely to align with either other system.
5. Any document, commit message, or report referring to more than one numbering system must disambiguate explicitly (example: "Stage 6 integrates MATLAB Phase 0–10 and Antigravity Phase 0–4c").
6. The workflow is strictly sequential: Stage N+1 does not start while Stage N is still awaiting approval. No stage is skipped silently.
