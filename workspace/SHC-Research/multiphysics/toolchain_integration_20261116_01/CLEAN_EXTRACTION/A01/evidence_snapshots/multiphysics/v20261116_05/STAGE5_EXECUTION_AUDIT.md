# Stage5 actual execution

Execution stage5_20261116_05;2026-11-16. Python3.12.14; NumPy2.5.4; native MAPDL2026R1 Build26.1 Academic Research. Inputs: criteria.json, per-export manifest.json, native decks and source SHA256. All reported fracture results are numerical, not experimental.

The fresh version was reserved without replacing earlier evidence. Stage4's711-file manifest and ZIP CRC passed;26 native attempts and12 benchmark conditions were independently audited,255 backups and255 live sources matched, and source-specific SIF/J errors were recomputed. Stage4's ten new Python methods were reproduced; its other eight passing methods remain supported by archived logs, not newly rerun here. Historical99 MATLAB passes and two optimizer EXCLUDED tests remain historical; no new MATLAB execution was necessary or performed.

Implemented independent FE interpolation, quadrature, stress/energy reconstruction, front-localized q domains, adjacency validation and per-element contributions. Executed540 old-native domain evaluations and81 new energy-baseline evaluations. Eighteen Stage5 regression methods pass. Initial16/18 test results and corrections are disclosed in INITIAL_TEST_FAILURES.md, not erased.

Actual new MAPDL solves:11 energy-perturbation benchmark attempts and2 official2D diagnostic attempts=13. No new capsule Structural case, contact trial or Fluent run. Two initial external Fluent processes blocked the guard; none was terminated; only a later cleared, locked recheck admitted the native sequence. Native runs used2 SMP CPUs,1024MB startup memory,180s own-process deadline and the shared byte lock. No license bypass or global configuration change occurred. Successful native license checkout is evidenced by Academic Research headers; no license availability is assumed for future runs. The deadline handler never kills a process.

First official diagnostic is REJECTED as fracture evidence because POST1 had not loaded its result set, despite exit0. Fresh SET,LAST resolves its values but not member-list visibility. No false zero values are used in a comparison or calibration.

|Mode family|G reference N/m|Independent J mean N/m|Max reference error %|Domain spread %|Fine/middle change %|
|---|---:|---:|---:|---:|---:|
|I|45.8090332|45.899523|0.205957|0.011342|0.23592|
|II|45.8090332|45.8814614|0.170134|0.00899495|0.183715|
|III|70.4754357|70.5889573|0.190573|0.0082025|0.158472|
|I_II_III|162.093502|162.369942|0.192917|0.00237928|0.187509|

Gate: PASS only for the explicitly tested homogeneous stationary straight-front J method. Native membership identity, contact, heterogeneous fracture, rupture and production CFD remain separately BLOCKED. Four historical conditional capsule IDs remain four; no homogeneous condition was counted as a production capsule result. Independent experiments/cure/recovery calibration: NONE.

Exact commands and cwd, native command arrays, process IDs, exit codes and warnings: EXACT_COMMANDS.json. Every native input/result and exported field is pinned in NATIVE_FIELD_EXPORT_MANIFEST.json or NATIVE_EVIDENCE_MANIFEST.json. Large local scratch/derived quadrature outputs may be omitted from the ZIP only with exact paths, size and SHA256 in the manifest.

Clean extracted archive: read-only integrity, independentJ replay and18 methods passed from package-relative exports. All711 Stage4 sealed hashes and255+255 original/backup hashes were rechecked after work; unchanged. Final packaging omits regenerable native factors/DB and large derived quadrature arrays only with exact paths,sizes,SHA256 indexed.
