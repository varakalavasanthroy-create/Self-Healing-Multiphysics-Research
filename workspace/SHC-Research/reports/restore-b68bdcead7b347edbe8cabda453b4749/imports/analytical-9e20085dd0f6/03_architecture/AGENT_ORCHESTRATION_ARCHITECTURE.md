# AGENT ORCHESTRATION ARCHITECTURE — Stage 3

Defines the permission model now so Stage 5 has no ambiguity to resolve when n8n/CrewAI/OpenClaw are actually implemented. **Nothing in this file is implemented in Stage 3** — no workflow, crew, or automation is built.

## Layering (matches the user-supplied Stage 5 proposal, reviewed in Stage 3 rather than built)

```
Claude Code            (this assistant — engineering/integration environment)
   |
Antigravity            (existing python/agents/ pipeline — methodology audited Stage 2, RETAIN)
   |
n8n + CrewAI + OpenClaw  (proposed orchestration additions — Stage 5, NOT YET VERIFIED as available tools)
```

## Tool verification status (as of Stage 3 — do not assume any of these became available since Stage 0/2)

| Tool | Status | Evidence |
|---|---|---|
| Antigravity agent pipeline | INSTALLED, PARTIALLY VERIFIED | Real 12-gate LLM execution report exists (`docs/phase4/PHASE4C_REAL_LLM_REPORT.md`), but Qdrant/Ollama connectivity not re-tested since Pre-Stage 0 |
| n8n | A real n8n MCP connection is available in this Claude Code session (workflow/agent creation, node search, execution tools) | Confirmed by tool inventory this session — genuinely usable, not aspirational |
| CrewAI | NOT VERIFIED — no installation or MCP access found anywhere in this project's tool audits (Pre-Stage 0 through Stage 2) | Absence, not a failed check — it was simply never in the ~30-tool inventory |
| OpenClaw | NOT VERIFIED — not found in any tool audit, not recognized as installed software on this machine | Same as CrewAI; treat as unconfirmed until independently checked in Stage 5 |

**Architectural consequence:** Stage 5's design must not assume CrewAI or OpenClaw are available. If Stage 5 finds they are not installed, the orchestration layer should degrade to `Claude Code -> Antigravity -> n8n` (a real, three-tool chain) rather than block on tools that were never confirmed to exist in this environment.

## Agent governance (the permission model, fixed now)

Every autonomous agent or orchestration tool, regardless of which one it turns out to be, must declare:

```
ROLE
INPUT
ALLOWED_TOOLS
READ_PERMISSIONS
WRITE_PERMISSIONS
OUTPUT_FORMAT
VALIDATION_REQUIREMENTS
ESCALATION_RULES
```

matching the `AgentContract` pattern already used by Antigravity's `manager.py` (`contract = AgentContract(name=..., mission=..., prohibited_actions=[...])`) — this project adopts that exact pattern as its standard rather than inventing a new one.

## The one rule that overrides all tool choices

**No orchestration system may silently alter a scientific equation or model.** Concretely: READ → ANALYZE → PROPOSE → REVIEW → APPROVE → WRITE for any change to a `ParameterRecord`, `EquationRecord`, or MATLAB production file. A PROPOSE step from one tool (say, CrewAI) must be REVIEWed by a distinct source (this assistant, or a deterministic gate as Antigravity's Traceability/QA agents already do) before it may reach WRITE. This mirrors both Antigravity's own `DeterministicAgent` pattern (Stage 2 finding: "an LLM there could hallucinate a pass") and this project's standing rule against agents self-certifying their own work.

## Human approval gates (unconditional, regardless of which tool is asking)
Modifying source MATLAB code; modifying Antigravity source; deleting files; changing research evidence, equations, or model assumptions; changing material parameters; running expensive simulations; downloading large model weights; changing credentials; deploying persistent services. None of these are delegated to any agent or orchestration tool without your explicit approval, at Stage 5 or any later stage.

## Filesystem scope (once Stage 5 implementation begins)
Per the READ→WRITE gate above, any orchestration tool's default scope should be **read-only** across the Antigravity source, the MATLAB source, and the research PDF library — write access, if ever granted, goes only to `claude_code project`'s own numbered stage folders, and only for outputs that have passed the REVIEW step.
