# Delivery and actual check result

The laboratory pack is prepared. **Target formulation: OPEN. Target scientific validation: NOT_VALIDATED.** No target material measurements or selected catalyst/loading/isomer values were created.

Actual bundled-Python execution is recorded in execution/execution_record.json with commands, exit codes, timing and source hashes. The final run completed at 2026-10-30T18:38:51.919537+00:00 (31 October in India).

| Executed check | Actual result | Meaning |
|---|---|---|
| Synthetic import regression suite | 23/23 passed | Units, missing/expired calibration, changed raw files, OPEN formulation, composition, censor bounds, held-out leakage, cure observables, synchronized mass ledger and mode-specific energy guards tested |
| Empty CSV contracts | Passed | Ten measurement/metadata tables are header-only; evidence register has nine OPEN requirements |
| Empty aggregate JSON contracts | Passed | Schema-compatible OPEN/null formulation and empty arrays |
| Attempt to import OPEN templates as actual rupture data | Rejected with expected exit 1 | Empty plans cannot pass as actual calibrated/validated data |

All successful data imports retain NOT_VALIDATED and false fit/independent-validation readiness. A human must review the actual chemical/activity evidence, uncertainty, fit prerequisites and signed tolerances.

Read README.md for commands and contracts; LAB_PROTOCOLS.md for G0–G5 work instructions; study_plan.json for proposed allocation/cells; acceptance_plan.template.json for unset scientific thresholds; READY_CHECKLIST.md for required evidence. PRIMARY_PROTOCOL_SOURCES.md records verified methodological precedents and access/transfer limits.

**Ready now:** assign F01–F09 owners; request lot CoAs/raw NMR or GC composition assays and catalyst loading/activity/location evidence; review candidate-screening and acquisition designs. **Required before target fitting:** actual selected formulation, measurements, independent calibration, pilot-based allocation/tolerances and signed scientific gates. The initial rupture pilot budget is a proposal, not a sample-adequacy claim.

MATLAB, ANSYS Mechanical and ANSYS Fluent were not run by this pack. Both ANSYS validation tracks remain deferred.
