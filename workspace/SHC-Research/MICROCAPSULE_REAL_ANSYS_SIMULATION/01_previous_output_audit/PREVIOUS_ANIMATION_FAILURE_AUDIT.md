# Previous animation failure audit

Execution: previous_animation_audit_20261110. Date: 2026-11-10T05:39:50.702105+00:00. Solver: Fluent2026R1 / PyFluent0.43.0; original parameters are in `simulation_capsule_healing\v20261109_01\fluent\common_middle_03/execution.json`. Original files are preserved.

The output is **rejected for the requested capsule-release objective**. It is retained as a separate simplified reservoir-fed slit benchmark. Its actual transient solve and its unsuitable geometry are distinct findings.

| Question | Evidence-backed answer |
|---|---|
| 1. More than one physical step? | Yes: 32000 native steps to 0.0005 s. See native.trn and history.json. |
| 2. Distinct nonzero times saved? | Yes: 50 nonzero saved times; 51 total states. |
| 3. Actual two-phase VOF? | Yes: native phase-2 SV_VOF exports and case/setup files; phase bounds checked. |
| 4. Did the interface advance? | Yes within the slit: equivalent front 124.456332 um, advance 24.456332 um from a prescribed 100 um initial patch. This is not capsule release. |
| 5. Capsule cavity? | No. The solved mesh is a 400 x 10 um rectangle. |
| 6. Shell rupture opening? | No. |
| 7. Capsule-to-crack connection? | No capsule exists in this solved domain. |
| 8. Load/shell failure computed? | No. This is a separate fluid-only benchmark. |
| 9. Static/repeated states? | 51 unique alpha arrays across 51 saved states; MP4 decoded51frames. No synthetic interpolated states. The poster/first frame is intentionally t=0. |
| 10. Why zero cell speed? | Initial standard initialization sets velocity to zero: maximum 0 m/s at t=0. At final time, maximum is 0.166596 m/s and mean 0.0439974 m/s. A still first frame cannot show later movement. |
| 11. Exact fixture generator? | `shc/healing_benchmark.py::rectangular_mesh`, called by `scripts/run_healing_native.py`. Each native case retains its loaded source snapshots. Initial patch: x<=100um. Inlet phase fraction:1.0. |
| 12. Supporting files? | `simulation_capsule_healing\v20261109_01\fluent\common_middle_03/slit.msh`, initialized_ready.cas.h5/.dat.h5, checkpoint pairs, final.cas.h5/.dat.h5, native.trn, residuals.out, liquid_flux.out, setup.json, history.json, execution.json. Full hashed inventory: PREVIOUS_OUTPUT_EVIDENCE.json. |

The original native adapter did not define Fluent solution-animation objects. `scripts/render_healing_fields.py` rendered the actual saved cell fields to PNGs; MATLAB VideoWriter encoded MP4 and VideoReader checked51frames. This produces a genuine computed slit animation, but it does not satisfy a microcapsule geometry or fracture-to-flow requirement.

The fine-mesh campaign failed near169.875us with AMG divergence/floating-point failure. Two late stopped-time snapshots are invalid; see the preserved `research/advanced_multiphysics/v20261109_01/INVALID_FINE_SNAPSHOTS.json`. Spatial/time independence remains unestablished. Low integrated mass residual cannot compensate for the failed numerical study.

Prefect campaign e57b011e-6e18-4ae5-8401-6a25a6a5bcbb is FAILED; the separate middle-grid MP4 encoding flow67234762-2cb2-4302-958b-f96162d3d063 completed. Both are source records, not evidence of capsule rupture. Existing reports and media are not overwritten. New capsule work is an independent, explicitly parameterized prescribed-opening demonstration, authorized by the current user instruction; it does not retroactively certify this slit benchmark.
