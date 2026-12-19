# PROJECT STRUCTURE — Stage 3

Extends the existing `claude_code project` tree (already contains `00_governance/`, `01_literature/`, `02_scientific_audit/`) with the structure needed for Stages 4-10. This is a plan for what gets created as each stage executes — Stage 3 creates only the `03_architecture/` folder and its own files; nothing else on this list is created yet.

```
claude_code project/
├── 00_governance/              [EXISTS] roadmap, position tracker, stage checkpoints, tool audits
├── 01_literature/               [EXISTS] pilot + full_corpus evidence (D01-D39), extraction pipeline
├── 02_scientific_audit/         [EXISTS] equation audit, MATLAB literature cross-check, historical-issue audit
├── 03_architecture/             [THIS STAGE] architecture, data contracts, interface maps
├── 04_matlab_core/              [STAGE 4] research-backed corrections to the MATLAB modules named in
│                                 STAGE2_CODE_EQUATION_AUDIT.csv and STAGE2_HISTORICAL_ISSUE_AUDIT.csv --
│                                 NOT a rewrite of the whole MATLAB project, a targeted change log against it
├── 05_integration/              [STAGE 5] Antigravity <-> MATLAB integration mapping, orchestration
│                                 layer contracts (n8n/CrewAI/OpenClaw), NOT implemented until Stage 5
├── 06_workflow/                 [STAGE 6] end-to-end MATLAB Phase 0-10 execution wiring, regression tests
├── 07_multiphysics/             [STAGE 7] FEA/CFD/Simulink comparison runs and reports
├── 08_uncertainty/              [STAGE 8] UQ/sensitivity/reliability run outputs
├── 09_optimization/             [STAGE 9] design-optimization run outputs
├── 10_final/                    [STAGE 10] final reports, handover guide
└── research/                    [EXISTS, PRE-DATES THIS SESSION] research/PAPER_BY_PAPER_EXTRACTION
                                  (F01-F08) -- reconciled into 01_literature/full_corpus in Stage 1.1,
                                  left in place rather than moved, per the non-destructive integration rule
```

## Rationale
- Numbered folders mirror the Master Stage numbers 1-10 (see `00_governance/NUMBERING_AND_SCOPE_CONVENTIONS.md`) so the filesystem itself reflects project position without needing to cross-reference a separate index.
- Nothing is deleted or moved from what already exists — `research/PAPER_BY_PAPER_EXTRACTION` stays where it is; it was reconciled (not relocated) in Stage 1.1.
- `04_matlab_core` is explicitly scoped as a **change log against** the existing MATLAB project, not a parallel rewrite — per Stage 2's finding that most of the existing MATLAB code is sound (6/8 audited modules `KEEP`), a full-project rewrite would be unjustified and would violate the "smaller verified result over larger fabricated result" principle.

## What does NOT get its own top-level folder
- FEA/CFD/Simulink: these already exist as `ANSYS/`, `CFD/`, `simulink/` inside the MATLAB project itself (`ansysInterface.m`, `cfdInterface.m`, `SelfHealingMicrocapsuleTwin.slx`, `compareMatlabSimulink.m` — all confirmed present). Stage 7's `07_multiphysics/` holds **run outputs and comparison reports**, not a second copy of these interfaces.
- UQ/optimization: `phase10/` already contains `sobolIndices.m`, `morrisScreening.m`, `uncertaintyQuantification.m`, `designOptimization.m`. Stage 8/9's folders hold **run outputs**, not reimplementations.
