# Advanced multiphysics execution and scientific audit

Execution package: `advanced_multiphysics/v20261109_01`. Audit date: 2026-11-10 (Asia/Calcutta); raw records use UTC where marked. Software: ANSYS 2026 R1, MATLAB R2026a Update 5, Python 3.12.14, Prefect 3.9.1, PyDPF 0.16.3, PyFluent 0.43.0. Configuration: existing uncalibrated isotropic verification fixtures; see `matlab_before/checks.json`, native case manifests and `ENVIRONMENT_AND_RECOVERY_AUDIT.json`.

**The fixed-crack elastic and intact-shell benchmarks were executed and cross-verified. The complete fracture–rupture–release–cure–recovery chain is NOT validated. The Fluent capillary refinement study FAILED its advancement gate. No experimental validation is established.**

## What actually ran

| Work | Actual evidence | Classification and limit |
|---|---|---|
| Three pure fracture modes, three meshes each | Nine native MAPDL input/output/RST sets | CROSS_VERIFIED fixed-crack leading-field benchmarks; no growth |
| I+II, I+III, II+III, I+II+III | Four further native 3D MAPDL solves | CROSS_VERIFIED at one mesh each; mixed-mode mesh studies remain open |
| Intact bonded capsule cell | Three native axisymmetric MAPDL meshes, PyDPF extraction, fresh MATLAB comparison | CROSS_VERIFIED conditional elasticity; not a periodic RVE or rupture calculation |
| Existing analytical regression | Fresh MATLAB logs: 51 framework + 16 mechanics + 6 Weibull + 11 phase fixtures + 2 portable kernels | 86/86 executed tests passed; two optimizer tests excluded because required functions are unavailable |
| Fluent checkpoint diagnostic | 64 actual steps from 100 to 101 microseconds; native logs, case/data and nine field snapshots | EXECUTED; unchanged physics; does not resolve the later instability |
| Updated production Fluent adapter | 20 actual steps to 200 ns; native case/data and source snapshot | EXECUTED guard smoke test; insufficient advance for transport verification |
| Failure and coordinate-mapping checks | `ADVANCED_UNIT_TESTS.log`, `HEALING_REGRESSION.log` | 12 new tests + 31 existing tests passed |
| Scientific figures | `FIGURE_MANIFEST.json`, 13 compositions, PNG/SVG/TIFF | Actual solver-derived outputs; not all requested S01–S16/F01–F18 figures exist |
| Capillary animation | 51 actual saved middle-grid states, MP4/GIF/PNG frames | EXECUTED export; MP4: 51 frames decoded, 1920x1080, 12.75 s; GIF: 960x540, 15.3 s; both represent 0–500 microseconds |
| Dashboard | Existing dashboard extended; real-file/API Streamlit AppTest | PASSED, zero exceptions; phone/browser access not tested in this increment |

The numerical work was sequential under Prefect's strict `shc-heavy-solver` slot and the existing OS file lock. MAPDL used two CPU cores; Fluent used one CPU core. No parallel heavy solver campaign, GPU solver, package upgrade or new exposed endpoint was introduced. `FINAL_CHECKS.json` records the final artifact and live Prefect audit.

## Structural results and interpretation

The crack fixture is a radius-1 mm, depth-2 mm cylindrical solid with a fixed radial crack and a straight z-directed front. It contains **no capsule**. E = 3.4 GPa and nu = 0.35 are verification inputs. Exact isotropic leading-field displacements are prescribed on the outer cylinder and both ends. Each active imposed K is 0.4213 MPa sqrt(m). Genuine three-dimensional SOLID185 meshes have 768, 6,144 and 20,736 elements. CINT quantities use the central front node and contours 3–6.

| Pure mode, finest mesh | Maximum signed K error normalized by applied K | J error relative to analytical G |
|---|---:|---:|
| I | 0.110702% | 0.262357% |
| II | 0.171807% | 0.322254% |
| III | 0.069394% | 0.036968% |

The largest normalized net reaction imbalance was 5.915e-15. The normalization is norm(sum of boundary reaction vectors) divided by sum of their norms. MATLAB and separately implemented Python reductions agree within the tolerances recorded in `final_checks.py`; all 13 native output checksum sets match.

The inherited 5% numerical test gate passed. It is a historical software benchmark criterion, **not a newly justified publication accuracy standard**. K errors for II and III are nonmonotonic with refinement; no asymptotic order or GCI is claimed. J error decreases across these meshes, but that does not prove every field quantity has converged. Axially elongated element warnings remain in the logs. This mesh is restricted to the z-invariant leading-field fixture and must not be transferred directly to spatial crack–capsule interactions. These results verify extraction, signs, units and equivalent-boundary calculations, not real specimen fracture resistance.

The intact-cell benchmark uses outer radius 20.14 micrometres, inner radius 17.76 micrometres, shell E = 3.12 GPa and nu = 0.37, matrix E = 3.4 GPa and nu = 0.35, and assumed liquid bulk modulus 1.5 GPa. These values are not a jointly measured PMMA/DCPD/epoxy specimen. The model combines hydrostatic and deviatoric linear solutions with a liquid pressure–volume closure. Fine-mesh errors against the independent analytical implementation are 0.002572% displacement L2, 0.009794% stress-tensor RMS and 0.001617% core pressure. Its inherited comparison/refinement gates passed. The predicted core gauge pressure is approximately **−7.317 MPa**; absent initial absolute pressure and a cavitation law, physical admissibility is unresolved. No damage, debonding, shell instability, rupture or shell-element-versus-solid comparison was executed.

## Fluent results: retain the failure

The existing reservoir-fed slit uses L = 400 micrometres, h = 10 micrometres and initial liquid length x0 = 100 micrometres. Fixture properties are rho = 970 kg/m3, mu = 0.004 Pa s, gamma = 0.032 N/m and theta = 60 degrees. They are not an approved measured target fluid formulation. Numerical settings and native state are retained in each case's `execution.json`.

| Run at 500 microseconds | Coarse, 800 cells | Middle, 3,200 cells |
|---|---:|---:|
| Volume-equivalent front position | 128.175065 micrometres | 124.456332 micrometres |
| Advance from x0 | 28.175065 micrometres | 24.456332 micrometres |
| Analytical gas-resistance-corrected advance | 28.813979 micrometres | 28.813979 micrometres |
| Relative advance disagreement | 2.217374% | 15.123378% |
| Liquid fraction of full slit volume | 32.043766% | 31.114083% |
| Integrated liquid-balance residual / initial inventory | 3.853121e-10 | 1.146102e-10 |

The middle-grid advance is 13.20% below the coarse-grid advance, normalized by coarse advance. Conservation alone does not establish transport accuracy. The volume-equivalent front is liquid volume/(aperture x unit depth), not necessarily the local alpha = 0.5 meniscus or wetted area. Two-dimensional native values labelled `m3_unit_depth` represent m3 per metre of depth, numerically m2. The slit is supplied by an inlet reservoir; its filling percentage must not be interpreted as finite-capsule delivery efficiency.

The fine 12,800-cell solve diverged near 169.875 microseconds with native AMG divergence and floating-point errors. It did not reach the common 500-microsecond endpoint. Two later history snapshots pair requested step indices with stopped native time and are excluded in `INVALID_FINE_SNAPSHOTS.json`; their originals remain preserved. Mesh and time-step independence are **NOT ESTABLISHED**. The short checkpoint test proves controlled restart/readback only, not recovery through the divergence time.

The existing prospective protocol (`simulation_capsule_healing/v20261109_01/reports/REFINEMENT_PROTOCOL_v3.md`) specifies mass residual <= 0.001, finest/middle volume-front mesh change <= 0.02, time-step change <= 0.01, analytical front error <= 0.05 after 55 microseconds, at least 20 micrometres advance, and native completion of every requested step. These gates were retained. The reported 15.1% advance error is an additional diagnostic, not a retroactive replacement of the front-error criterion. Fine-grid completion and refinement evidence are absent, so the campaign cannot pass.

The production adapter now rejects fatal transcript markers, requested-versus-native time mismatch, nonfinite fields and out-of-range volume fractions before saving accepted snapshots. This changes failure detection, not the physical model or numerical controls. Its actual 20-step native smoke test passed.

## Evidence and geometry

This increment checked source pages from two research papers and added one derived geometric evidence record to the existing provenance database. It did not review all 39 original PDFs. Historical inventory includes 39 text derivatives, incomplete original-PDF coverage and draft extractions; these are not interchangeable with verified full-text reviews. The local target remains PMMA-shell/DCPD-core/epoxy, with no complete target calibration dataset. See `SCIENTIFIC_GAPS_AND_METHODS.md` and `literature/EVIDENCE_APPEND_RESULT.json`.

G01–G12 CAD and meshes remain preserved in `microcapsule_geometry_library`. They were not used to claim new crack growth or flow. Repaired STEP round trips exist; G06/G11 legacy-volume differences and actual ANSYS import/feature-resolution qualification remain open. Geometry-generation defaults D = 180 micrometres, t = 1.8 micrometres and Vf = 0.10 give L = 312.563825 micrometres and core/outer-volume fraction 0.941192. Fresh MATLAB and Python geometry checks passed. A CAD opening is a prescribed opening, not predicted shell rupture.

## Figures and animation locations

Open `RESULTS_GALLERY.html` for all current figures, captions and the computed animation. Current figure outputs are in `figures_v2/`. The earlier `figures/` set is rejected because a floating-point coordinate-sort error scrambled raster rows; it is retained with `NOT_FOR_USE.json`. The corrected mapping was independently tested for initial inventory, complete grid coverage and permutation invariance.

Animation directory, relative to the research root:

`simulation_capsule_healing/v20261109_01/animations/common_middle_03_v2/`

Files: `computed_capillary.mp4`, `preview.gif`, `frames/frame_0000.png` through `frame_0050.png`, `frame_manifest.json`, `mp4_verification.json`. No interpolated crack growth, rupture, cure or recovery frames were created. The actual animation is the unresolved **reservoir-fed capillary benchmark**, not a capsule-release movie.

## Preservation and integration

All 355 historical baseline files still match their recorded hashes. Of 56 increment-start source hashes, 54 remain unchanged. The only two existing source files changed are `scripts/run_healing_native.py` (native failure guard) and `scripts/phone_dashboard.py` (read-only result projection). Verified original copies are in `backups/`. New supporting modules are `shc/native_step_guard.py` and `scripts/advanced_multiphysics_dashboard.py`. No credentials, successful deployments, original CAD or historical solver outputs were overwritten.

Scientific evidence was appended to the existing local SQLite database after a consistent backup; no competing database or scheduler was created. Dashboard status comes from actual files and Prefect API reads. No Telegram notification, reboot test, desktop–laptop failover test or model-provider failover test was performed in this increment. Previous claims about those services are not re-certified by these numerical results.

## Acceptance decision

**Continue using these elastic benchmarks as numerical verification fixtures. Do not advance a publication claim of calibrated capsule rupture or validated healing.** First resolve the capillary stability/refinement failure under a documented controlled study. Separately obtain compatible matrix fracture, shell failure, interface and wetting data before constructing an actual crack–capsule activation model. Chemistry and mechanical recovery remain blocked by formulation/calibration evidence. `DELIVERABLE_STATUS.csv` and `FIGURE_REQUEST_STATUS.csv` enumerate every requested deliverable without forcing a COMPLETE status.

Use `RECOVERY_AND_REPRODUCTION.md` for checks, safe reruns and rollback. The raw execution records, failures and limitations are part of the deliverable, not discarded exceptions.

`REGISTRY_INTEGRATION.json` records the additive research-database registration and retrieval check. `BACKUP_RECEIPT.json`, when present, identifies the separately verified HDD archive; it is not a claim that every historical workspace file is included.
