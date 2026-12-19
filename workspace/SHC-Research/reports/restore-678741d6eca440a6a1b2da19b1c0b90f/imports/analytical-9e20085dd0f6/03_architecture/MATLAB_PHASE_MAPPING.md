# MATLAB PHASE 0-10 MAPPING — Stage 3

Maps the **existing, unrenamed** MATLAB computational phases to the Master Stages, and to Stage 2's audit findings. Per `00_governance/NUMBERING_AND_SCOPE_CONVENTIONS.md`, "MATLAB Phase" and "Master Stage" are always named separately below.

| MATLAB Phase | Real modules (confirmed present) | Feeds Master Stage(s) | Stage 2 status |
|---|---|---|---|
| Phase 0 | `parameterEvidenceTable.m`, `literatureEvidenceDatabase.m`, `assumptionRegister.m`, `uncertaintyRegister.m`, `reproducibilityMetadata.m`, `validateEvidenceTable.m` | Stage 1 (evidence), Stage 2 (audit authority), Stage 10 (reproducibility) | Authoritative — cross-checked against Stage 1's corpus, 8/10 citations confirmed. **Retain as-is.** |
| Phase 1 | `getMaterialProperties.m`, `dcpdPhysicalState.m`, `fluidPropertyStatus.m`, `materialSensitivity.m` | Stage 2 (audited), Stage 4 (implementation target for any correction) | `getMaterialProperties.m` audited `KEEP`. |
| Phase 2 | `capsuleGeometry.m`, `crackGeometry.m`, `geometry2D.m`, `geometry3D.m`, `intersectionGeometry.m` | Stage 2 (not yet audited), Stage 4 | **Not yet audited** — flagged open issue from Stage 2. |
| Phase 3 | `williamsCrackField.m`, `crackTipStressState.m`, `principalStresses.m`, `finiteFieldValidity.m` | Stage 2 (audited: Williams field `KEEP`), Stage 4 | `williamsCrackField.m` confirmed standard LEFM, correctly implemented. |
| Phase 4 | `solveGoodierCavity.m`, `solveThreeRegionDeviatoric.m/Hydrostatic.m`, `threeRegionStressField.m`, `shellStressCoefficient.m`, `verifyNavierResidual.m` | Stage 2 (Goodier benchmark audited `KEEP`), Stage 4, Stage 7 (FEA cross-check target) | Three-region solution is the production single-capsule model; Goodier is its own verification benchmark. |
| Phase 5 | `encounterProbability.m`, `outerSurfaceTraction.m`, `weibullFailure.m`, `principalStressFailure.m`, `ruptureProbability.m` | Stage 2 (audited, `CONDITIONAL`/resolved historical issues), Stage 4 | Factor-of-three bug already fixed; encounter-probability model choice is an **unresolved architecture question — addressed below**. |
| Phase 6 | `TransportModel.m`, `youngLaplaceGate.m`, `transportSensitivity.m`, `contactAngleMode.m` | Stage 2 (audited `KEEP`), Stage 4, Stage 7 (CFD cross-check target) | Rigorously self-verified (closed-form + numerical + mass-conservation checks). |
| Phase 7 | `CapsulePopulation.m`, `monteCarloHealingChain.m`, `pairCorrelation.m`, `ripleyK.m`, `rsaHardCore.m` | Stage 2 (audited `KEEP` for population sampling; `NEEDS REVIEW` for the MC chain's fixed-distance stress evaluation, HI-03) | Correction target for Stage 4 per HI-03/HI-09. |
| Phase 8 | `healingCoverage.m`, `successChain.m`, `runSelfHealingDigitalTwin.m` | Stage 2 (audited `KEEP` — principled abstention from claiming "healing efficiency"), Stage 6 (digital-twin integration) | No change recommended. |
| Phase 9 | `generateAllFigures.m`, `generateAnimations.m` | Stage 2 (not scientific logic, reporting only — correctly out of audit scope), Stage 10 | Not applicable to scientific audit. |
| Phase 10 | `sobolIndices.m`, `morrisScreening.m`, `uncertaintyQuantification.m`, `designOptimization.m`, `designObjective.m`, `designMaps.m` | Stage 8 (UQ), Stage 9 (optimization) | Not yet audited — Stage 8/9 will exercise these directly rather than re-implementing. |

Outside the phase folders, already present and mapped:
- `ANSYS/ansysInterface.m` + `self_healing_capsule.inp` → Stage 7 FEA interface (non-circular by design: exports geometry/material/loads only, imports ANSYS's own solution).
- `CFD/cfdInterface.m` + `transport_case.json` → Stage 7 CFD interface.
- `simulink/SelfHealingMicrocapsuleTwin.slx` + `compareMatlabSimulink.m`, `runSimulinkValidation.m` + bridge functions (`outerTractionAmplitude.m`, `shellStressFromTraction.m`, `deliveredVolumeForFront.m`, `frontPositionForVolume.m`, `releaseVolumeForState.m`) → Stage 6 (workflow wiring), Stage 7 (Simulink cross-check).
- `tests/runAllTests.m` → Stage 4/6/10 testing architecture (see `VALIDATION_INTERFACE_MAP.md`).

## Unresolved architecture question this mapping surfaces (for Stage 4 to implement, decided here)

**Decision: retain `encounterProbability.m`'s exact-3D-Poisson formulation as the primary model, but require Stage 4 to add an explicit comparison mode against D18's mass-based delivery model, documented as an alternative assumption rather than silently replaced.**

Rationale: the 3D-Poisson result is mathematically rigorous for the stated assumption (fully random 3D capsule dispersion), which matches the project's own `CapsulePopulation.m` sampling model more directly than D18's 2D mass-based approximation (which assumes a specific weight-fraction/rupture-zone geometry not otherwise used in this project) or D04/D05's 2D crack-network models (which target irregular cementitious crack patterns, a different application domain than this project's controlled composite specimens). Replacing a verified, internally-consistent 3D model with a 2D approximation from a different application domain would not be justified by the evidence; but the alternative should be implemented as a documented, switchable comparison rather than left unaddressed.
