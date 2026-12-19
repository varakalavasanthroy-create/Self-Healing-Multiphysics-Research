# Executed Stage6C2 diagnostic increment

Execution v20261116_06C2; 2026-11-16 Asia/Calcutta. Python/native versions: ENVIRONMENT.json. Inputs and SHA-256: SOURCE_ARTIFACT_MANIFEST.json and PACKAGED_SOURCE_MAPPING.json. Frozen input criteria: FROZEN_STAGE6C_CRITERIA.json.

Gate6A remains REJECTED. One new homogeneous native structural solve and one metadata-only MAPDL invocation completed. No capsule/G01, propagation, rupture, production CFD, MATLAB, cure or recovery operation was executed. Historical files and thresholds remain unchanged. The copied240-row registry is byte-identical to Stage6C, with four historical conditional capsule case IDs and zero capsule admission counts.

Environment: Python3.12.14, NumPy2.5.4, MAPDL2026R1. Native executable and launch options appear in each execution.json. Native headers identify an Academic Research license; successful startup/solve demonstrates availability for this invocation only, not future license entitlement. The preserved shared byte-range lock, active MATLAB/Fluent/ANSYS process check, >=8GB available RAM check,2CPU SMP,1024MB startup allocation and180s own-child timeout guard were used for both invocations. No user process was terminated and no license/global/network setting was changed. Exact RAM amount at launch was not separately persisted; the runner enforces its threshold.

Commands actually executed from SHC-Research (each starts `rtk proxy .venv\Scripts\python.exe`):

1. `multiphysics\v20261116_06C2\forensic.py`: historical hash verification, independent16-row reproduction, QUAD4 force integration and full-patch region diagnostics.
2. `multiphysics\v20261116_06C2\native_checks.py`: copied original fine DB/RST, read-only ETLIST/RLIST/CNCHECK and native *GET target IDs. No SOLVE. Copied RST unchanged. Raw native metadata commands/outputs in NATIVE_METADATA_PROBE.
3. `multiphysics\v20261116_06C2\edge_trial.py`: one planned nodal-z grading correction. PLAN.json and INPUT_MANIFEST.json were written before launch. New input SHA256 8c41d8ecdaab731bef97881691f085fefc52045cef2d4c7159a2ba45ce804de1.
4. `multiphysics\v20261116_06C2\diagnostics.py`: actual RST pressure/penetration/displacement/solid connectivity extraction, new deformed Jacobians and spatial comparisons.
5. `multiphysics\v20261116_06C2\energy_audit.py`: read-only ENG schema and native warnings for four mesh conditions,24 saved substeps.
6. `multiphysics\v20261116_06C2\prepare_portable.py`, `plot_diagnostics.py`, and `build_reports.py`: immutable source snapshots, three scientific plots,30-method tests and evidence-based reports. No native physics solve in these commands.

Both native invocations used exactly: `"C:/Program Files/ANSYS Inc/v261/ansys/bin/winx64/ANSYS261.exe" -b -smp -np 2 -m 1024 -j crack -i crack.inp -o solver.out` in their separate directories. NATIVE_METADATA_PROBE has status METADATA_ONLY_COMPLETED; the new graded solution is SOLVED_NOT_QUALIFIED. Six saved substeps converge to final time1.0; this is not pressure-field qualification.

| Native mesh condition | Errors | Warning records | Max aspect warning | Converged substeps |
|---|---:|---:|---:|---:|
| compression_s1_fkn1 | 0 | 199 | 30.65 | 6 |
| compression_s2_fkn1 | 0 | 1544 | 61.16 | 6 |
| compression_s3_fkn1 | 0 | 5192 | 91.7 | 6 |
| AXIAL_EDGE_COSINE_A01 | 0 | 4616 | 142.4 | 6 |

Warnings include SOLID185 wedges, high aspect ratios, shared front nodes, initially open pairs, small force-reference tolerance, intermediate-iteration penetration (middle/fine/graded), and CHECK/ESEL selection. Solver-suppressed repeated message markers are counted transparently; no warning was suppressed by this investigation. Native CINT/domain limitations from prior increments remain outside this compression diagnostic and unresolved for capsule fracture.

New graded maximum point penetration0.052906738nm vs original1.5625nm scientific limit; projection-gap residual1.76132e-18m; min evaluated scaled deformed Jacobian0.999656783; normalized full-body reaction imbalance7.35806e-16. Max aspect142.4 worsens relative to uniformfine91.7. Pressure failures remain. Historical scalar screens are not blanket model acceptance.

All generated files have execution/configuration provenance. Large native files omitted from the portable ZIP are indexed by exact path,size,SHA256; the new RST is included where package budget allows. No POSIX runtime was exercised; Windows clean-extraction replay is separately recorded. Regression success is software/numerical evidence, not experimental validation.

## Baseline scope correction

The reported 0.057398 nm is the fine FKN=1 value. The middle FKN=1 maximum is 0.0574008861 nm. Across all six saved variants, the actual maximum is 0.1147762024 nm in the FKN=0.5 sensitivity run. All remain below 1.5625 nm. Native/reconstructed discrepancy 9.8852328e-18 m, tangential residual 3.9091465e-19 m, minimum scaled Jacobian 0.9970489217, maximum total work-energy residual 2.3694665e-7 and unit differences 1.9326103e-16 / 3.1472777e-16 were rechecked from hash-verified source fields/records. These aggregation checks do not provide missing native projected-point coordinates. See BASELINE_CLAIMS_RECHECK.json.

The original Stage6C 23-method suite was replayed read-only with Python -B and passed 23/23; its full output is HISTORICAL_STAGE6C_TEST_REPLAY.log. The separate new suite passed 30/30 (24 synthetic/analytic, six actual-data methods). No tests were excluded in these two suites. Earlier optimizer exclusions in other stages remain exclusions and are not included in these counts. The read-only replay writes logs only in the new increment.
