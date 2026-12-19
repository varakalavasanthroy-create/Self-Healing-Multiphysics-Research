# STAGE 3 CHECKPOINT — SCIENTIFIC + SOFTWARE ARCHITECTURE

Status: **ARCHITECTURE COMPLETE. Stage 3 approval NOT YET GRANTED — awaiting your review. Stage 4 NOT started.**

## OBJECTIVE
Design the research-grade architecture for the integrated project — module structure, MATLAB phase mapping, data contracts, validation interfaces, and the orchestration-layer permission model — using Stage 1 evidence and Stage 2 audit findings as fixed requirements, without rewriting any MATLAB/Simulink code or implementing any orchestration tool.

## WORK COMPLETED
Read the MATLAB project's existing FEA (`ANSYS/ansysInterface.m`), CFD (`CFD/cfdInterface.m`), Simulink (`simulink/`), reproducibility (`phase0/reproducibilityMetadata.m`), and UQ/optimization (`phase10/`) infrastructure to ground the architecture in what actually exists rather than inventing parallel systems. Designed 7 architecture documents plus this checkpoint, each with explicit rationale per the hard rule.

## FILES CREATED
`03_architecture/`: `STAGE_3_ARCHITECTURE.md`, `PROJECT_STRUCTURE.md`, `MATLAB_PHASE_MAPPING.md`, `DATA_CONTRACTS.md`, `MODULE_INTERFACE_MAP.md`, `VALIDATION_INTERFACE_MAP.md`, `AGENT_ORCHESTRATION_ARCHITECTURE.md`, `STAGE_3_CHECKPOINT.md` (this file).

## FILES MODIFIED
None in either source project. `00_governance/PROJECT_POSITION_TRACKER.md` (governance only).

## KEY DECISIONS (full rationale in `STAGE_3_ARCHITECTURE.md`)
1. Unify MATLAB's `EV-xx`/`DG-xx` citation IDs with Stage 1's `Doc_ID` scheme rather than inventing a third.
2. Retain `encounterProbability.m`'s 3D-Poisson model as primary; require D18's mass-based model as a documented comparison in Stage 4, not a silent replacement.
3. Adopt existing `ansysInterface.m`/`cfdInterface.m` and their `feaReady`/`feaValidated` pattern project-wide rather than rebuilding FEA/CFD interfaces.
4. Structurally separate Verification/Calibration/Validation, mapped one-to-one onto specific interfaces (only a not-yet-built experimental interface can produce genuine validation evidence).
5. Adopt Antigravity's `AgentContract`/`DeterministicAgent` pattern for all future agent governance rather than designing a new one.
6. No orchestration tool gets write access to scientific records without a distinct-source REVIEW step.

## TOOLS USED
Direct reads of MATLAB source (ANSYS, CFD, simulink, phase0, phase10 directories) — no execution. No MATLAB MCP execution calls made (static structure inspection via file reads was sufficient and lower-risk).

## TOOLS NOT USED
n8n (confirmed available via MCP this session, but Stage 3 is design-only — no workflow built). CrewAI, OpenClaw (unconfirmed as installed anywhere in this environment — flagged as a Stage 5 verification requirement, not assumed). `claude-context`, `agency-agents`, token optimizers — direct reading and this assistant's own synthesis were sufficient for a design-only stage.

## UNRESOLVED DESIGN ISSUES
- Phase 2 (geometry) and Phase 10 (UQ/optimization) modules remain unaudited at Stage 2's depth.
- `shellThickness`'s exact source figure in D27 still unlocated.
- Whether/when to Git-initialize `claude_code project` itself — recommended for the start of Stage 4, not executed now.
- CrewAI/OpenClaw availability genuinely unknown.

## STAGE 4 IMPLEMENTATION REQUIREMENTS
See `STAGE_3_ARCHITECTURE.md` §"Stage 4 implementation requirements" — correct the MC rupture-stage distance coupling, add the D18 comparison mode, audit Phase 2, initialize Git for `claude_code project`.

## STAGE 5 INTEGRATION REQUIREMENTS
See `STAGE_3_ARCHITECTURE.md` §"Stage 5 integration requirements" — verify CrewAI/OpenClaw, re-verify Antigravity connectivity, implement the REVIEW gate concretely, build the Antigravity↔MATLAB mapping on the data contracts defined here.

## RISKS
Same standing risk as every prior checkpoint: multiple processes may operate on this project concurrently — re-check this file before assuming nothing has changed.

## NEXT-STAGE REQUIREMENTS
Per the hard-gate rule, Stage 4 (Research-Backed MATLAB Core) does not begin until you review this checkpoint and explicitly approve. Stage 4 is the first stage authorized to modify MATLAB production files — do not let it start on this checkpoint alone.

---

**Stage 3 is complete. No Stage 4 or Stage 5 work has been started. Awaiting explicit approval for Stage 4 — Research-Backed MATLAB Core.**
