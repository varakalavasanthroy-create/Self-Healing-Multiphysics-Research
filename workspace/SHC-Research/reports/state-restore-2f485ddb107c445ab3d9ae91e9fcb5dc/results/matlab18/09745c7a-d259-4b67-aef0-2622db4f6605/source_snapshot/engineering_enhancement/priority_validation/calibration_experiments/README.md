# Formulation confirmation and experimental calibration pack

Prepared 31 October 2026. This pack implements priorities 4–5 as laboratory plans, empty measurement contracts and import checks. **The actual formulation remains OPEN. No DCPD grade/isomer blend, catalyst identity/generation, loading, activity or location has been selected. No material observation or fitted parameter is supplied.** Both ANSYS Mechanical and Fluent validation are deferred; neither solver nor MATLAB is run here.

The controlling source is ../../framework/formulation/open_formulation.json and its formulation/experimental documentation. Earlier synthetic solver examples remain software fixtures.

## Start here

1. Assign F01–F09 in templates/formulation_evidence.csv to the chemistry/materials lead. Obtain the actual supplier lot certificates, raw composition assays, catalyst loading basis, post-cure functional activity and spatial location trace. Unknowns remain OPEN/null.
2. Follow LAB_PROTOCOLS.md to select a candidate with measured compatibility, useful release-to-gel window and interfacial bonding. Document the actual selection before target kinetic fitting. No literature formulation is a default.
3. Complete acceptance_plan.template.json and freeze independent batch assignments and pilot precision targets. Proposed experiments are in study_plan.json; unset levels/counts require laboratory decisions supported by the pilot.
4. Copy templates/ into a new acquisition directory. Populate from raw measurements only. Keep pilot, calibration and held-out batches distinct. Obtain certificates and reduction records before importing derived quantities.
5. Run the import check. Passing remains **NOT_VALIDATED** and awaits scientific review. Fit calibration data only after the relevant gate is signed; unlock held-out data after the model and tolerances are frozen.

Use the bundled Python executable, from this pack's directory:

    $labPython = 'C:/Users/vasan/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
    & $labPython ./validate_measurements.py ./templates --check-templates
    & $labPython -m unittest discover -s ./tests -v
    & $labPython ./validate_measurements.py 'C:/path/to/actual_measurements' --stage rupture --report ./import_report.json

The script also accepts an aggregate measurement_package.json beside formulation_evidence.csv. Real JSON provenance must be IMPORTED_REAL; only separate software tests use SYNTHETIC_TEST_ONLY. To create new empty contracts, run build_templates.py --output NEW_DIRECTORY; existing files are refused.

## Contracts

| File | Content |
|---|---|
| formulation_record.json | OPEN/null chemical and processing metadata; FINALIZED requires complete fields and F01–F09 human-reviewed evidence |
| formulation_evidence.csv | Nine OPEN evidence requirements, suggested assays, deliverables and raw/reviewer fields |
| specimens.csv, runs.csv | Batch/specimen/stage, frozen pilot/calibration/held-out assignment, protocol, environment and time |
| calibrations.csv, protocol_records.csv | Certificate range/expiry/uncertainty, raw hashes, reduction method, linked parent instrument calibrations and review status |
| catalyst_location_trace.csv | Registered phase/location, total assay and separate functional activity across manufacture/storage/rupture |
| observations.csv | One quantity per row with canonical SI unit, standard uncertainty, calibration and raw SHA-256 |
| capsule_tests.csv | Actual loading/stress conversion, competing failure outcome, event/censoring force bounds and exclusion reason |
| release_tests.csv | Neck/surface/clock registration, connected access, gas/vent condition and mass-ledger record |
| cure_tests.csv | DSC/spectroscopy/rheometry/activity method, actual temperature schedule, contact origin, baseline and gel/post-gel definitions |
| fracture_tests.csv | Separate I/II/III/mixed critical-energy labels, paired state, controls, front-wise partition and friction/path records |

The two *.schema.json files describe JSON syntax, including empty plans. The validator adds cross-file semantic/provenance checks. observable_units.json gives exact unit spellings; instrument exports in micrometres, degrees Celsius, MPa or degrees need documented conversion and preservation of raw originals. Relabelling a unit is invalid.

Use sample_id for a front station, image region or synchronized mass-ledger region. At the same run/sample/time there is one row per observable. Geometry at time_s=0 means pre-load paired measurements of that capsule; do not use population-mean thickness. Independently loaded capsules need distinct specimen IDs. A supporting record may bundle files in an immutable manifest with their hashes. A legitimate “not applicable” method needs an explanatory record; absent observations must not be entered as zero.

All uncertainty fields are standard uncertainties, with coverage conversion and systematic/correlated terms in the reduction record. Derived stress/energy/conversion uses a derived_reduction calibration record linked to its parent instrument calibrations; its certificate is the reviewed reduction/verification report.

The checker rejects missing/incorrect headers, non-finite numbers, wrong units, missing/expired/out-of-range calibration, broken calibration chains, missing/changed raw files, unfinalized/incomplete formulation, inconsistent composition, missing censor bounds, missing stage observables and held-out batch leakage. Geometry/mass residuals are diagnostics requiring scientific tolerance review. No metadata parser authenticates chemistry, proves gelation, establishes mode purity or approves healing.

## Evidence available and missing

| Item | Actual evidence now | Status / next evidence |
|---|---|---|
| Epoxy / PMMA / proposed DCPD branch | User-confirmed scope and existing OPEN formulation record | Scope confirmed; actual parameters OPEN |
| Lot composition, inhibitor, catalyst loading/location/activity | No target raw assay, CoA or activity dataset supplied here | F01–F09 OPEN |
| Rupture / release / cure / I–III recovery | No target observation supplied | G1–G5 require measurements |
| Primary literature | Method precedents with transfer limits in PRIMARY_PROTOCOL_SOURCES.md | No target constant adopted |
| Validator/schemas | Actual execution records in execution/; synthetic regressions in tests/ | Software evidence only |

The ready checklist is READY_CHECKLIST.md. Target fitting and independent experimental validation remain unavailable until the corresponding evidence gates are reviewed.
