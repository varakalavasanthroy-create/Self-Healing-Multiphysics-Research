# VALIDATION INTERFACE MAP — Stage 3

## The three-way distinction (non-negotiable, carried from the original master prompt's Rule 5)

**Verification** ≠ **Calibration** ≠ **Validation**. Every interface below states which one it can produce evidence for — never more.

| Interface | Existing module | What crosses in | What crosses out | Evidence type it can produce |
|---|---|---|---|---|
| Analytical benchmark | `phase4/solveGoodierCavity.m` vs. the three-region solution | Limiting-case parameters (shell/core modulus -> 0) | Residual between the two solutions | **Verification** (internal mathematical consistency, not external validation) |
| MATLAB-Simulink | `simulink/compareMatlabSimulink.m`, `runSimulinkValidation.m` | Same `ProjectConfig`, same inputs | Side-by-side outputs, tolerance-checked | **Verification** (independent implementation agreement) — explicitly NOT validation, since both share the same governing equations and assumptions |
| FEA (ANSYS) | `ANSYS/ansysInterface.m` | Geometry, material properties, boundary conditions ONLY (no MATLAB stress values — enforced by the interface's own design) | ANSYS's independently-meshed, independently-solved result | **Verification** if assumptions match; potential **calibration** input if a free parameter is tuned to match; never validation unless ANSYS itself has been experimentally validated for this geometry class |
| CFD | `CFD/cfdInterface.m` | Transport case parameters (`transport_case.json`) | CFD's own flow-field solution | Same as FEA — verification/calibration, not validation, absent independent experimental confirmation |
| Experimental | Not yet implemented — no experimental interface module found in the MATLAB project | Would need real lab measurements on this project's actual specimens | Measured healing efficiency / rupture rate / etc. | The ONLY interface that can produce genuine **validation** evidence, per this project's own definitions |

## Status vocabulary (fixed, used consistently across all Stage 4-10 reports)
`VERIFIED / PARTIALLY_VERIFIED / UNVERIFIED / VALIDATED / NOT_VALIDATED / BLOCKED` — matches `planning.md`'s Stage 10 vocabulary exactly, applied per-module from Stage 4 onward rather than invented fresh at Stage 10.

## Current status of each interface (as of Stage 3, before any Stage 4-7 work)

- Analytical benchmark: **VERIFIED** (Goodier-vs-three-region residual check already exists in the code, per Stage 2 audit).
- MATLAB-Simulink: **UNVERIFIED** — `compareMatlabSimulink.m` and `runSimulinkValidation.m` exist but were not executed during Stage 2 (static audit only, per Stage 2's no-execution rule). Running them is Stage 6/7 work.
- FEA (ANSYS): **BLOCKED** — per `ansysInterface.m`'s own status flags, `feaReady=true` (deck can be written) but `feaValidated=false` until a genuine ANSYS results file exists; no evidence an actual ANSYS run has occurred. Requires ANSYS software access, not verified as available on this machine.
- CFD: **BLOCKED** — same reasoning; CFD software access not verified as available.
- Experimental: **BLOCKED** — no experimental interface exists yet, and no lab data for this specific project's specimens has been identified in the 39-paper corpus (the corpus's experimental papers are on *other groups'* specimens, useful for parameter provenance but not for validating *this* project's implementation).

## Testing architecture

Three layers, matching what already exists rather than inventing a new framework:
1. **Unit/regression** — `tests/runAllTests.m` (existing, confirmed present; already calls `validatePhysicalUnits`). Stage 4 additions go here.
2. **Audit-script verification** — the pattern established in Stage 2 (isolated, non-production scripts performing independent hand/symbolic checks, e.g. this stage's Capillary-number calculation) — kept in `02_scientific_audit/` and any Stage 4 equivalent, never merged into production code.
3. **Gate-based acceptance testing** — adopted from Antigravity's `PHASE4C_REAL_LLM_REPORT.md` pattern (explicit named gates, PASS/FAIL per gate, no overall claim until every required gate passes) — recommended for Stage 6's end-to-end workflow tests and Stage 7's multiphysics comparisons.

## Reproducibility architecture
Already exists and is adopted as-is: `phase0/reproducibilityMetadata.m` (MATLAB-side), Git commit hashes (MATLAB project preserved at `421862c`), SHA-256 source-PDF hashing (`01_literature/full_corpus/MASTER_PDF_INVENTORY.csv`). Stage 4 onward: every `SimulationOutput` record (per `DATA_CONTRACTS.md`) carries the MATLAB project's Git commit hash at run time, so any result can be traced back to the exact code state that produced it.
