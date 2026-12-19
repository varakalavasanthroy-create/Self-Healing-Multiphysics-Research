# Actual capsule-and-crack ANSYS work

Date2026-11-10. Native Fluent2026R1, PyFluent0.43.0; Gmsh4.15.2; MATLAB R2026a Update5. Input configuration is per-case JSON. Original research and baseline results are preserved.

Open **RESULTS.html** for the completed CFD01 native/annotated diagnostic videos and exact case report. These show actual computed finite-capsule fields. The original numerical resolution gate remains FAILED; the movies are explicitly diagnostic, not a validated fracture/healing result.

Completed case: CFD01_L0_A07, Prefect88d4814b-1634-44fb-8b3c-895006546dc5. It completed1200 converged physical steps to30microseconds and saved31 distinct states. Two nonzero DAT states were reopened in a separate Fluent session with zero alpha readback error. MATLAB independently checked inventories and decoded both31-frame MP4s. The case predicted limited release:0.877% crack filling and approximately3.06micrometre half-liquid-front advance. It did not empty the capsule or heal the polymer.

* `15_reports/CFD01_L0_A07_FINAL_DIAGNOSTIC_REPORT.md`: fixed completed-case report, exact paths, physical/numerical limits and rerun command.
* `15_reports/CFD01_NATIVE_CAPSULE_RESULTS_20261110.zip`: actual geometry/mesh, case/data, fields, videos, native logs and source snapshots;412 members. CRC and matching HDD copy SHA256 were verified.
* `01_previous_output_audit/PREVIOUS_ANIMATION_FAILURE_AUDIT.md`:12 answers and evidence for the rejected slit output. That old solve was transient but had no capsule; it remains a separate historical benchmark.
* `03_mechanical_geometry/MECHANICAL_READINESS.md`: shell rupture and Mechanical-to-Fluent transfer are uncomputed; openings are prescribed.
* `14_numerical_verification/DIAGNOSTIC_VISUALIZATION_SCOPE.md`: diagnostic traceability does not promote the failed scientific gate.
* `15_reports/EXECUTION_REPORT.md`: timestamped projection of current attempts, including the independent opening-refinement diagnostic. Historical snapshots are retained separately.

CFD01_L1_A01 is a separate two-CPU diagnostic with nominal0.5micrometre opening cells and5ns steps to a planned10microseconds. Its live execution JSON and actual Prefect state are authoritative; a generated input is not a completed result. A bounded follow-on will compare saved quantities or report a failed solve. Grid, time step and partition differ from the first case, so this is a combined discretization diagnostic, not isolated mesh/time convergence. It runs independently of Codex availability.

CFD02–CFD10 have not executed. The bounded downstream campaign stopped correctly when the original CFD01 acceptance failed. Curved/zigzag/branched generator branches and continuation helpers are prepared code, not verified executed models. In particular, `extend_capsule_native.py`/`extend_flow.py` have not run; extending time is not assumed to fix a pinned interface. No Mechanical fracture, combined fracture-to-flow, curing or recovery movie exists.

The native diagnostic movie is assembled from Fluent-rendered PNGs with factual text labels in blank margins. The second movie plots the actual exported cell fields and actual CAD context. No generated/interpolated fluid states are used. Physical microseconds and playback seconds are distinct. All material inputs are clearly labelled parameterized demonstration assumptions; target PMMA/DCPD/epoxy calibration and experimental validation remain OPEN.

The existing private dashboard displays actual source records and completed diagnostic movies. Full application testing passed; phone connection/rendering was not tested here. Existing services, credentials and network security settings were not changed. The only existing application source modified in this increment is scripts/phone_dashboard.py; its backup is16_dashboard/phone_dashboard_before.py. New panel source is scripts/real_capsule_dashboard.py. No new public endpoint or automatic Windows startup entry was created.
