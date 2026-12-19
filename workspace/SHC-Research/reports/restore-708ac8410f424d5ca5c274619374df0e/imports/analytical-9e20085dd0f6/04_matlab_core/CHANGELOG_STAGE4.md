# CHANGELOG — STAGE 4

## Added
- `04_matlab_core/implementation/crackPlaneStressField.m` — NEW function. Extracts and documents the 2D Williams-field-to-3D-shell-stress coupling previously inline in `phase7/monteCarloHealingChain.m` (original file, unmodified). Adds a K-dominance validity check. Regression-verified to reproduce the original formula exactly (rel. error = 0).
- `04_matlab_core/implementation/STAGE4_ASSUMPTION_RECORD.md` — documents all 5 named Stage 2 findings with real evidence (1 resolved-by-code, 1 documented-by-code, 1 documented-as-assumption, 1 confirmed-already-correct, 1 fully resolved by re-reading source evidence).
- `04_matlab_core/tests/test_crackPlaneStressField.m` — 3 real tests, executed via MATLAB MCP, all pass (regression parity, K-dominance check against the project's actual `capsuleDistanceOverD=5.0`, vectorized-input monotonicity).
- `04_matlab_core/tests/test_deliveredVolumeScalingVsD18.m` — composes existing, unmodified project functions (`releaseFraction.m` + the exact encounter-probability formula) to check emergent scaling against D18's literature-stated trend. Executed via MATLAB MCP. Result: real, honest discrepancy found (slope 0.32 vs. literature's ~1.0), reported as an open item, not silently corrected.

## NOT changed
No file in `matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2/` was modified. `crackPlaneStressField.m` is a new, additional file in the integrated project (`claude_code project`); the original `monteCarloHealingChain.m` continues to use its own inline calculation unchanged, since Stage 5 (not Stage 4) is the authorized point for merging/replacing production files in the original MATLAB project.

## Evidence upgrades
- `shellThickness` (2.38e-6 m): `PARTIALLY_SUPPORTED` → `VERIFIED_FROM_SOURCE` (exact source sentence located in D27).

## Not implemented (explicitly, with reason)
- D18's own encounter-probability formula was NOT implemented as executable code — it exists in the Stage 1 evidence register only as a `LOW confidence`, prose-reconstructed approximation, and implementing it as if verified would risk exactly the fabrication this project forbids. A scaling-consistency check was implemented instead (see above), which uses only literature content that was read verbatim.
