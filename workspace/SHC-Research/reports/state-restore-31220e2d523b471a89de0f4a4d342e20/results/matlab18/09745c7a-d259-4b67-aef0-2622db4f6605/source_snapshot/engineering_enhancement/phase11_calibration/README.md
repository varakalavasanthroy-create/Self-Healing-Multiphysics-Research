# Phase 11 — Experimental parameter identification and calibration

Status: **prepared for acquisition; target calibration NOT STARTED; experimental validation NOT COMPLETED**. DCPD grade/composition and catalyst identity, loading, activity and location remain OPEN. ANSYS remains deferred.

This phase freezes the existing governing model and regression sources, organizes the five laboratory work packages and defines how real observations will become identifiable parameters and independently tested predictions. It does not add design candidates, alter the optimizer, select a catalyst or invent experimental results.

## Deliverables

- [Parameter identification matrix](PARAMETER_IDENTIFICATION_MATRIX.csv): measurements, parameters, model destinations, controls and held-out outputs.
- [Calibration and validation protocol](CALIBRATION_PROTOCOL.md): failure statistics, rupture/path competition, release, ROMP/rheology, mode recovery, uncertainty and independence requirements.
- [Phase status](PHASE11_STATUS.json): explicit OPEN dependencies and fit/validation state.
- [Frozen source manifest](FREEZE_MANIFEST.json): actual SHA-256 identities of the framework, corrected-model, connected assessment, 53-test framework sources and 16-test independent suite.
- Existing [laboratory protocols](../priority_validation/calibration_experiments/LAB_PROTOCOLS.md), [empty acquisition contracts](../priority_validation/calibration_experiments/templates), and [import validator](../priority_validation/calibration_experiments/validate_measurements.py) are reused. They already contain observation units, raw hashes, censoring, calibration-chain and batch-separation checks. No competing measurement schema is introduced.

## Corrections to the pasted assessment

The nominal capacity ratio 0.0000413623 already includes the assumed capsule rupture probability through `n * 2Ri * Vcore * Pf / meanGap`. The strong-shell endpoint ratio is approximately 0.000000335106. Neither is an all-capsules-activated hydraulic-flow calculation. Thus the result supports investigating activation, geometry, volume supply and access; it does not establish hydraulic resistance as the dominant bottleneck. Increasing shell strength would generally reduce rupture opportunity under the same load.

The selected 50 um diameter is interior to the declared [30,40.28,50,60] um grid. Its 4 um thickness is at the declared upper thickness level. Neither observation establishes manufacturing optimality.

The matrix-initiation and formal rupture-quantile comparison uses the illustrative 100 mm half-crack fixture. Its 0.981268 MPa and 5.91223 MPa stresses are conditional geometric conversions, not measured target-material thresholds. The incident crack-tip field is already included; the missing interaction is evolving crack path/contact/rupture geometry and competing failure, not absence of stress concentration altogether.

## Start sequence

1. Select and document the actual formulation with the laboratory lead using the existing F01–F09 register. Literature benchmarks remain separate.
2. Assign specimen/batch roles and predeclare acceptance metrics using the existing acceptance-plan template. Counts and tolerances require pilot evidence; no arbitrary values are filled here.
3. Measure paired capsule geometry and processing survival; distinguish shell rupture, debond, deflection and through-capsule propagation.
4. Acquire nonreacting transport/wetting and independent chemistry/rheology after formulation selection. Couple them only after their individual parameters are identified.
5. Fit on calibration batches only, freeze the candidate parameters and preprocessing, then evaluate held-out batches/thermal histories/mixities once.

The laboratory must decide actual formulation, equipment, factor levels and sample numbers before acquisition. This is the first evidence dependency, not a request to approve completed simulated calibration.

## Freeze and future changes

Run `freeze_phase11.py --create` once, then `freeze_phase11.py --verify`. Creation refuses to overwrite a freeze. Verification detects removed or changed frozen sources and new MATLAB source files in the frozen trees. New datasets/reports do not invalidate the source freeze.

Keep the existing 53 and 16 suites intact. Any future calibration/code change needs a separately versioned candidate and a documented change record; rerun the frozen regressions and add checks that exercise the newly identified behavior. A legitimate model-form failure must be reported rather than hidden by changing test tolerances. Parameter calibration never overrides a failed physics applicability gate.

The freeze is a checksum baseline, not filesystem write protection or proof of independent human review. The source snapshot includes the verified connected-profile refinement and optional half-crack mapping. Historical test evidence and the later rerun of the changed connected scenarios remain separately identified in the formal report.
