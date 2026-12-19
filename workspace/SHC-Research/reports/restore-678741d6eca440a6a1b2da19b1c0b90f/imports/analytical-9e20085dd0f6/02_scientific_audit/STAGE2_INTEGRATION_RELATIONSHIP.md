# STAGE 2 — RELATIONSHIP BETWEEN CLAUDE MATLAB (EQUATION/MODEL) AND ANTIGRAVITY (METHODOLOGY/ORCHESTRATION)

The two source projects are not competing implementations of the same thing — they occupy different, complementary layers, and this audit's job is to state which parts of each should be retained, corrected, or replaced before Stage 5 (Codebase Integration) attempts to combine them.

## Layer division found by this audit

| Layer | Owned by | Status |
|---|---|---|
| Scientific equations and models (mechanics, transport, rupture, population) | Claude MATLAB project | Predominantly sound and well-evidenced (see `STAGE2_CODE_EQUATION_AUDIT.csv`) |
| Parameter provenance and evidence tiering | Claude MATLAB project (`phase0/parameterEvidenceTable.m`, `literatureEvidenceDatabase.m`) | Rigorous, already cross-verified against this project's own Stage 1 corpus (see `STAGE2_LITERATURE_DATABASE_CROSSCHECK.csv`) — **more authoritative than expected going in** |
| Literature extraction methodology (how to turn a PDF into a verified claim/parameter) | Antigravity project (`python/agents/`) | More rigorous than this project's own manual Stage 1 process — structural anti-fabrication checks, real operational validation |
| Multi-agent orchestration pattern (deterministic gates, non-authoring supervisor) | Antigravity project | Directly matches this project's own governance rules; worth adopting as the pattern for any future multi-agent work in this integrated project |

## RETAIN

1. **`phase0/parameterEvidenceTable.m` and `phase0/literatureEvidenceDatabase.m` (MATLAB)** — treat as an authoritative, pre-existing evidence register. Cross-checked against Stage 1's independently-built corpus: 8 of 10 checkable citations confirmed correct (EV-A01 through EV-C01), 1 confirmed as a genuine gap (EV-C02), 1 partially confirmed (EV-C03). This is a high-quality asset that predates and substantially agrees with this project's own Stage 1 work — it should be treated as a primary source to reconcile *into* the `claude_code project` evidence tree, not superseded by it.
2. **Every MATLAB module marked `KEEP` in `STAGE2_CODE_EQUATION_AUDIT.csv`** — `getMaterialProperties.m`, `williamsCrackField.m`, `solveGoodierCavity.m`, `TransportModel.m`, `healingCoverage.m`, `CapsulePopulation.m` — all physically sound, well-documented, and honestly evidence-tiered.
3. **Antigravity's multi-agent literature-extraction architecture** (`python/agents/`) — as the mechanism for any future deep-extraction of the 29 Tier-2 papers, once connectivity is re-verified (see `STAGE2_ANTIGRAVITY_METHODOLOGY_AUDIT.md`).
4. **Antigravity's deterministic-gate / non-authoring-supervisor pattern** — as the template for how any future agent orchestration in the integrated project should be structured, regardless of which specific tool executes it.

## CORRECT (specific, bounded fixes — not yet executed, Stage 4 territory)

1. **`shellThickness` (2.38 μm) provenance** — MATLAB's own evidence table cites this to a specific "Peng 2020 EV-B05 SEM cross-section, single measurement," but Stage 1's independent re-read of D27 did not re-locate this exact figure (found 2.64-2.92 μm sub-sample values for the matching diameter group instead). Needs a targeted re-read of D27's full page/figure set (not just the sections captured in this pass) to close the loop.
2. **`encounterProbability.m`'s unbenchmarked model choice** — the exact 3D Poisson-stereological result is mathematically valid but has not been compared against the two published alternatives now in the corpus (D18's mass-based model, D04/D05's 2D geometric-probability family). This is a Stage 3 architecture decision, not a Stage 2 code fix, but must be explicitly addressed rather than left implicit.
3. **`weibullFailure.m`'s parameters** — the equation is fine; `shellSigma0`/`shellWeibullM` remain tier-F/NaN by the code's own design. No fix needed at the code level; any future use must continue to report results as sensitivity bands, never as point predictions.

## Genuinely unresolved (neither project currently addresses)

1. **Three non-interchangeable healing-efficiency definitions** (D20's TDCB ratio, D03/D04's energy-integral method, D18's mass-delivery-saturation criterion) exist in the literature; neither MATLAB nor Antigravity currently reconciles them. This is Stage 3's job.
2. **EV-C02 (Alsheghri and Abu Al-Rub 2016)** is cited by MATLAB but absent from the 39-paper corpus — a genuine acquisition gap for a future extraction round.

## What NOT to do at Stage 5 (flagged now so it isn't attempted later without re-reading this)
- Do not let Antigravity's own phase-numbered literature outputs (`literature/`, `results/phase4/`) become a second, disconnected evidence tree alongside `claude_code project/01_literature/`. If its pipeline is used going forward, its outputs must write into this project's existing Doc_ID scheme.
- Do not treat MATLAB's `literatureEvidenceDatabase.m` as redundant with Stage 1's registers merely because both exist — they substantially agree and should be merged/cross-linked, not silently replaced by whichever was built more recently.
