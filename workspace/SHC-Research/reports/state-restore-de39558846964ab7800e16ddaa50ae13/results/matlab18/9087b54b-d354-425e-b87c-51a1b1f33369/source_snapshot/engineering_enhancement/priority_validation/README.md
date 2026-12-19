# Prioritized audit and experimental-readiness handover

This is the current follow-up to the earlier enhancement release. The user explicitly deferred **both ANSYS Mechanical and Fluent validation until later**. No solver validation is claimed or attempted in this follow-up. The target remains epoxy / PMMA-shell / proposed DCPD-core, with grade/composition and catalyst identity, loading/activity and location OPEN.

## Priority and actual status

| Priority | Current outcome | Evidence / next action |
|---|---|---|
| 1. Independent code audit | Completed within the stated mathematical scope; three findings addressed | [Independent report](audit/INDEPENDENT_MECHANICS_AUDIT.md), [16-test suite](audit/testIndependentMechanics.m), retained pre/post execution records |
| 2. ANSYS Mechanical | **DEFERRED_BY_USER** | [Saved source/documentation findings](mechanical/DEFERRED.md); no solver run or new deck generation |
| 3. ANSYS Fluent | **DEFERRED_BY_USER** | No transport/contact simulation validation claimed; future cases must use measured/solved accessible gaps |
| 4. Formulation confirmation | **OPEN — not confirmed** | [F01–F09 evidence register](calibration_experiments/templates/formulation_evidence.csv), [OPEN formulation record](calibration_experiments/templates/formulation_record.json) |
| 5. Experimental validation | Protocols/data contracts ready; **no target experiments performed** | [Lab sequence G0–G5](calibration_experiments/LAB_PROTOCOLS.md), [readiness checklist](calibration_experiments/READY_CHECKLIST.md), [validator execution](calibration_experiments/VALIDATION_SUMMARY.md) |

## Independent audit and actual fixes

The reviewer constructed checks separately from the original implementation tests: five-point displacement differentiation, direct circular J integration, tensor-projected tangential-stress maximization, an independently eliminated hydrostatic capsule solution, physical surface-volume integration, spherical angular moments, inverse failure probabilities and distinct stress/strain/shear thresholds.

The retained initial run was **14/16 passed**. The two failed tests reproduced finite-input numerical overflow outside ordinary material scales. They were fixed without relaxing tolerances:

- Energy, mixity and energy-equivalent K now scale before squaring/multiplication; normalized MTS coefficients also avoid avoidable intermediate overflow.
- Weibull positive/negative infinite log terms now saturate to the correct hazard/probability instead of producing NaN.
- The practical sensitivity-study finding was corrected separately: its deterministic peak field now includes both shell surfaces plus interior samples. Weibull still uses only its original physical volume weights and fixed reference volume. The output is explicitly a **sampled maximum**, not a proof of a global extremum.

The strengthened independent suite then passed **16/16**, and the complete framework regressions passed **53/53**, each with zero failed/incomplete. Both overflow regressions were added to the normal framework test suite. Direct signs, energy, mixed-mode criteria, liquid-core interface/volume conditions and failure-volume normalization passed the independent checks within their stated assumptions.

The updated 20-input conditional sensitivity study was rerun. [AUDIT_SUMMARY.json](AUDIT_SUMMARY.json) links exact records and the numerical before/after comparison. This is mathematical/software verification of an isotropic, small-strain, locally uniform capsule model, not evidence that the chosen uncalibrated failure law predicts target experiments or a real evolving crack.

## Next executable laboratory work

1. **Confirm/select the actual formulation (G0).** Assign the evidence-register owners. Obtain lot certificates plus quantitative composition assays; establish total loading basis, surviving active catalyst concentration and registered location/accessibility. A total Ru measurement alone does not establish active catalyst.
2. **Measure geometry and rupture (G1).** Pair each capsule's geometry with load/displacement/video, competing shell/debond outcomes and censoring. Verify the inverse stress conversion; compression force is not directly a tensile Weibull strength.
3. **Measure release/access (G2).** Register neck/gap/contact, finite reservoir, gas conditions, wetting and independent mass/volume closure. Begin with nonreacting controls; closed smooth shear is a negative-access control.
4. **Identify cure/rheology (G3).** Use actual formulation activity, multiple thermal histories, independent spectroscopy, multifrequency gel assessment and post-gel data. Fit identifiable parameter combinations; freeze held-out histories/batches before fitting.
5. **Measure bonding and mode-dependent recovery (G4–G5).** Separate I/II/III and mixed energies, mode partition, friction/debris, path and bonded area. Torsion alone does not establish pure Mode III. Keep unavailable properties OPEN until the corresponding gate is met.

The lab pack provides empty contracts, proposed pilot/design budgets, acceptance-plan fields and strict import checks. Its **23 synthetic software regressions passed**; its attempted import of OPEN templates as real measurements was correctly rejected. A successful import never establishes calibration or scientific validation.

## Reproduce or inspect

In MATLAB, from `engineering_enhancement/framework`:

```matlab
setupFramework();
independent = runtests('../priority_validation/audit/testIndependentMechanics.m');
regression = runtests('tests');
```

Use [calibration pack README](calibration_experiments/README.md) for acquisition/import commands. Do not populate empty measurement tables with literature values or synthetic examples as target observations.

The earlier `framework/EXECUTION_SUMMARY.json` and delivery manifest describe the preceding release. This audit revision preserves those historical results and adds [current source/test provenance](AUDIT_SUMMARY.json), [updated framework revision](../framework/AUDIT_REVISION.json), [integrity checks](HANDOVER_CHECKS.json) and [new manifest](MANIFEST.csv). The sensitivity results in this audit supersede the earlier interior-only peak responses. Original research files and all 128 original MATLAB source files remain preserved.
