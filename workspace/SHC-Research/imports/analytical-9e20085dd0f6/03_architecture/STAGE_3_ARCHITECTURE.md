# STAGE 3 — SCIENTIFIC + SOFTWARE ARCHITECTURE

Master architecture document. Companion files: `PROJECT_STRUCTURE.md`, `MATLAB_PHASE_MAPPING.md`, `DATA_CONTRACTS.md`, `MODULE_INTERFACE_MAP.md`, `VALIDATION_INTERFACE_MAP.md`, `AGENT_ORCHESTRATION_ARCHITECTURE.md`.

## Scope discipline
This stage designs. It does not implement. No MATLAB file was modified, no Simulink model was touched, no source project was merged, no orchestration tool was installed or configured. Every decision below is grounded in Stage 1 (evidence) and Stage 2 (audit) findings — nothing here invents a scientific requirement Stage 1/2 didn't already surface.

## The two pipelines, as built from what actually exists

**Scientific pipeline** (`Research Evidence -> Scientific Model -> MATLAB/Simulink -> FEA/CFD/Experiments -> UQ/Optimization -> Reports`) — every stage of this already has a real, confirmed MATLAB or Antigravity module behind it (see `MODULE_INTERFACE_MAP.md`). Stage 3's job was to define the *contracts* between these existing pieces, not to build new ones.

**Orchestration pipeline** (`Claude Code -> Antigravity -> n8n/CrewAI/OpenClaw`) — only the first two links are confirmed real. n8n has a genuine MCP connection in this session; CrewAI and OpenClaw are unconfirmed. The architecture is designed to degrade gracefully if Stage 5 finds they aren't actually available (see `AGENT_ORCHESTRATION_ARCHITECTURE.md`).

## Key architecture decisions (each with rationale, per the hard rule)

1. **One evidence-ID system, not three.** MATLAB's `EV-xx`/`DG-xx` and Stage 1's `Doc_ID` (D01-D39) are cross-referenced, not replaced by a new scheme. *Rationale:* Stage 2 found MATLAB's own evidence database 8/10 correct against independent Stage 1 verification — it's a proven asset, not legacy to discard.
2. **`encounterProbability.m`'s 3D-Poisson model is retained as primary**, with D18's mass-based model required as a documented, switchable comparison in Stage 4. *Rationale:* full reasoning in `MATLAB_PHASE_MAPPING.md` — the 3D model matches the project's own capsule-sampling assumptions more directly than the 2D alternatives found in the literature.
3. **FEA/CFD interfaces are not rebuilt** — `ansysInterface.m`/`cfdInterface.m` already exist with the right non-circularity discipline (no MATLAB values cross into the external solve). Stage 3 documents and adopts their existing `feaReady`/`feaValidated` two-flag pattern project-wide. *Rationale:* reinventing this would risk a worse design than what's already there, per Stage 2's finding that this code is well-engineered.
4. **Verification/Calibration/Validation are kept structurally separate**, mapped one-to-one onto specific interfaces (analytical benchmark = verification; Simulink = verification; FEA/CFD = verification/calibration; only a not-yet-built experimental interface can produce validation). *Rationale:* this is the original master prompt's Rule 5, restated as an enforceable interface map rather than a prose reminder.
5. **Agent governance adopts Antigravity's own `AgentContract`/`DeterministicAgent` pattern** rather than inventing a new one. *Rationale:* Stage 2 found this pattern already exceeds this project's own manual practice; reusing it is both less work and higher quality than a fresh design.
6. **No orchestration tool gets write access to scientific records without a distinct-source REVIEW step.** *Rationale:* directly required by this project's own non-negotiable rule ("no agent may declare its own work scientifically validated") and independently matches Antigravity's own supervisor design.

## Unresolved design issues (carried forward, not silently resolved)
- Phase 2 (geometry) and Phase 10 (UQ/optimization) modules remain unaudited at Stage 2's depth — Stage 4/Stage 8-9 should audit them before relying on their outputs as anything more than `NOT_YET_AUDITED`.
- `shellThickness`'s exact source figure in D27 is still unlocated.
- Whether `claude_code project` itself should get its own Git repository is an open question — significant work already lives here (00_governance, 01_literature, 02_scientific_audit, now 03_architecture) with no version control. **Recommendation, not executed in this stage:** initialize Git for `claude_code project` at the start of Stage 4, mirroring the Pre-Stage 0.5 precedent for the MATLAB project, since Stage 4 is the first stage that will actually modify files this project has created.
- CrewAI/OpenClaw availability is unconfirmed; Stage 5 must independently verify before designing around them further.

## Stage 4 implementation requirements (what Stage 4 must do, per this architecture)
- Correct `monteCarloHealingChain.m`'s rupture-stage stress calculation per HI-03/HI-09 (either couple it to each capsule's sampled offset, or explicitly document the fixed-distance approximation the way every other module in this project documents its assumptions).
- Add the D18 mass-based encounter-probability model as a documented comparison mode, per decision #2 above.
- Audit Phase 2 (geometry) modules at the same depth as Stage 2's other audited modules.
- Initialize Git for `claude_code project` before making further changes to it (per the unresolved-issue recommendation above).

## Stage 5 integration requirements (what Stage 5 must do, per this architecture)
- Independently verify CrewAI and OpenClaw's actual availability before building anything around them; degrade to the `Claude Code -> Antigravity -> n8n` chain if they are not confirmed.
- Re-verify Antigravity's Qdrant/Ollama connectivity (not assumed from the Pre-Stage 0/PHASE4C historical record).
- Implement the READ→ANALYZE→PROPOSE→REVIEW→APPROVE→WRITE gate concretely for whichever orchestration tools are actually available.
- Build the Antigravity ↔ MATLAB integration mapping using the `DATA_CONTRACTS.md` record types, not ad-hoc file exchange.
