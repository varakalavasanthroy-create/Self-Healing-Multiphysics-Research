# MODULE INTERFACE MAP — Stage 3

## Pipeline (per the requested architecture)

```
Research Evidence  (01_literature/)
        |  DataContract: EquationRecord, ParameterRecord  (see DATA_CONTRACTS.md)
        v
Scientific Model   (02_scientific_audit/ findings + phase0 evidence tables)
        |  DataContract: MaterialRecord, GeometryRecord
        v
MATLAB / Simulink  (existing phase0-10, simulink/)
        |  DataContract: SimulationInput -> SimulationOutput
        v
FEA / CFD / Experiments  (existing ANSYS/, CFD/, future experimental interface)
        |  DataContract: ValidationRecord
        v
UQ / Optimization  (existing phase10/)
        |  DataContract: UncertaintyResult, OptimizationResult
        v
Reports  (future 10_final/)
```

## Interface contracts by boundary

### Research Evidence -> Scientific Model
- **Input:** `01_literature/full_corpus/FULL_CORPUS_SCIENTIFIC_EVIDENCE.xlsx`, `RESEARCH_PAPER_REGISTER.csv`.
- **Output:** Updated entries in MATLAB's `phase0/parameterEvidenceTable.m` / `literatureEvidenceDatabase.m` — **as a proposed diff, reviewed before write**, since these are production MATLAB files (Stage 4 territory, not Stage 3).
- **Owner:** This assistant (literature synthesis) + `phase0/validateEvidenceTable.m` (existing MATLAB-side enforcement that a tier-F parameter carries `NaN`).

### Scientific Model -> MATLAB/Simulink
- **Input:** `ProjectConfig` property values, each tagged with its evidence tier.
- **Output:** `SimulationOutput` records with `Git_Commit` and `Config_Snapshot` captured at run time (reproducibility requirement).
- **Owner:** MATLAB phase functions directly; Simulink via `simulink/configFromBase.m` (existing bridge, confirmed present).

### MATLAB -> FEA/CFD
- **Input:** geometry + material properties + boundary conditions only (per `ansysInterface.m`'s own non-circularity discipline — no MATLAB stress values cross this boundary).
- **Output:** ANSYS/CFD's own independently-computed results, read back and compared, never substituted for the MATLAB result.
- **Status distinction enforced:** `feaReady` (deck written) vs. `feaValidated` (a genuine external results file has been read) — this exact two-flag pattern from `ansysInterface.m` is adopted project-wide for every external-tool boundary (CFD, Simulink, experimental).

### MATLAB/Simulink -> UQ/Optimization
- **Input:** `phase10/uncertaintyQuantityOfInterest.m`'s existing quantity-of-interest abstraction (confirmed present) — feeds `sobolIndices.m`, `morrisScreening.m`, `uncertaintyQuantification.m`.
- **Constraint:** any tier-F parameter entering a UQ run must be sampled from its documented sensitivity range (already enforced in `monteCarloHealingChain.m` for shellSigma0/shellWeibullM/fluid properties), never from a point value.

### Everything -> Reports
- **Input:** all of the above records.
- **Output:** human-readable reports with an explicit per-module evidence status (VERIFIED / VALIDATED / CONDITIONAL / NOT VALIDATED / BLOCKED) — never a single blanket project-wide claim, per this project's own Final Rule (`planning.md` §10, "Do not use a single overall scientific claim if individual modules have different evidence states").

## Orchestration layer (interface only — not implemented until Stage 5)

```
Claude Code
   |  reads/proposes via the record types above
   v
Antigravity  (existing python/agents/ pipeline, methodology audited in Stage 2)
   |  same record types, exchanged as structured files (JSON/CSV), not ad-hoc text
   v
n8n + CrewAI + OpenClaw  (NOT IMPLEMENTED -- Stage 5)
```

**Contract for the orchestration layer, fixed now so Stage 5 has no ambiguity to resolve:** any orchestration tool (Antigravity, n8n, CrewAI, OpenClaw) may READ any record type above and may PROPOSE a change (a new ParameterRecord, a new EquationRecord, a SimulationInput). No orchestration tool may WRITE a change to a scientific record (equation, parameter, model assumption) without passing through a REVIEW step performed by a source distinct from whichever tool proposed it — matching Antigravity's own `AgentManager` design (`manager.py`: "the Manager is explicitly not a scientific authority... never produces claims, equations or synthesis") and this project's standing rule that no agent may declare its own work validated.
