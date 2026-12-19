# Continuation technical execution report — v20261116_03

Updated UTC2026-11-16T07:20:58.209226+00:00. Original4um/30us acceptance and all historic evidence preserved. This is an execution/progress report, not a claim of completed physical healing validation.

## Recovery and actual scheduler state
Parent Prefect6647cd39-cd91-42e7-b9b7-9ebbff600969 ended FAILED: its30minute resource wait expired before any Fluent case launched. Parent case_results was empty. Current revised campaign state: **WAITING_FOR_APPLICATION_EXIT_OR_RESOURCES**. See its CAMPAIGN_STATE.json and the live Prefect ID there. No overlapping heavy job was submitted during recovery.

The user's authorized graceful MATLAB review found zero base-workspace variables, editor documents, figures and timers, with Ready prompt. Normal window Close caused both3888/36816 to exit; no force-kill or save/discard prompt occurred. Review/preflight evidence is in01_baseline_audit/GRACEFUL_MATLAB_CLOSE_AND_SOLVER_PREFLIGHT.json. Disk fell below the original20GiB floor after recovery; originals were not deleted and that floor was not reduced. A checksum-verified D-drive backup proposal is recorded separately; backup alone frees no C-drive space.

## Native Fluent study
The prepared14981/33449/75273cell meshes and1.5ns step are retained byte-for-byte. The v03 adapter now records NATIVE phase2 cell inventory in crack/core/global regions AND oriented phase2 entrance/external flux on EVERY accepted time step, rather than inventory only every100steps.27physical/solver setting assignments match the parent AST exactly. Frozen mesh hashes and capillary screens passed prelaunch checks. This is implementation verification, not an executed native-API test of the revised monitor.

The common9us endpoint does not replace the original30us assessment. No Richardson/GCI estimate is generated without successful matched-time runs and demonstrated smooth/asymptotic behaviour. analyze_three_grid_v03.py handles missing/partial records fail-closed and reconciles right-end and trapezoidal phase-flux integrals with inventory; it retains temporal-placement caveats rather than falsely asserting exact phase-advection balance.

## New reverse-flow evidence
At30us native liquid entry remains-1.557284687e-11m3/s. An abs-flux-weighted adjacent-cell pressure difference across the original region cut is+89.9428Pa while the net flow is outward; only38.99%of absolute face transport is aligned with that simple adjacent-cell pressure difference. This demonstrates why raw pressure means alone do not establish a one-dimensional resistance cause. Capillary/viscous/inertial face forces have not been closed in a momentum budget.

No disconnected gas-rich cells occur at30us for alpha thresholds0.01,0.05,0.1. Small earlier disconnected components at lower thresholds are not robust to the0.1 threshold. Saved gas density is constant1.225kg/m3, so a compressible sealed-pocket pressure mechanism is not a demonstrated solved model. Graph segmentation cannot rule out all gas-access effects or subcell films. Native curvature was absent from the recorded public scalar-field metadata; no invented curvature or contact-line force is substituted. The unique reverse-flow cause remains unidentified.

## Independently advanced mechanics, curing and recovery
MATLAB26.1.0.3346908 (R2026a) Update 5 completed20spherical-shell radial FE cases,8curing-equation RK4 cases and18normalized axial-bar cases. These are actual numerical calculations with source, logs,CSV and execution.json, but explicitly MATHEMATICAL BENCHMARKS. No target failure strength, reaction rate, catalyst loading or healed material property was invented.

Shell: all five geometry cases refine monotonically over8/16/32/64radial elements. At inherited t/Ro=0.11817279,64elements give stress L2 error0.285885% and displacement error0.000360%. Independent Lamé boundary algebra matches normalized displacement within6.66e-15. This is3D spherical symmetry without a crack, matrix, damage or rupture law.

Curing: observed RK4 orders4.0301–4.1571, with a separate tight-tolerance DOP853 cross-check. Time is dimensionless; no actual DCPD gelation or cure completion is calculated. Existing restricted kinetics products remain identifiable only under their declared assumptions.

Recovery:18normalized virgin/disconnected/replacement bar cases agree with exact series compliance within9.99e-16. This is conditional axial stiffness, not fracture-toughness recovery. etaG=Gc_healed/Gc_virgin is preserved and remains uncalculated without compatible measured energies.

## Literature and calibration
A new accessible university-repository paper was acquired for personal research: Ahangaran et al., Polymer Testing64(2017)330–336, doi10.1016/j.polymertesting.2017.10.014. Methods and Table4 were visually checked. It concerns PMMA shells containing epoxy/PETMP, not DCPD. Its nanoindentation moduli are recorded as non-transferable comparators. No hardness value is treated as rupture strength. The original PDF remains local and is not intended for redistribution.

Minimum target experiments and conditions are in MINIMUM_CALIBRATION_REQUIREMENTS.csv. Sample sizes require pilot uncertainty/power design; literature sample counts are not universal requirements. No original target cure criterion or approved healed-interface law has been found. Calibration, independent validation and model uncertainty remain separate gates.

## Figures, limits and next actions
B01–B03 are actual MATLAB/Python mathematical benchmark plots, clearly labelled; R01 uses actual saved Fluent fields and native face flux. None depicts computed shell rupture, chemical cure or recovered target strength. No synthetic animation is created.

Current physical evidence matrix: filling FAILED; shell rupture BLOCKED; curing BLOCKED; recovery BLOCKED. Numerical benchmark checks may be PASSED without changing those physical stages. First resolve the documented storage preflight; then execute the sequential three-grid campaign and analyze per-step conservation. Investigate25–30us only after the shorter native study is stable and resources permit. Obtain target calibration before enabling fracture-to-flow-to-cure-to-recovery coupling. Native simulation results remain unexecuted where no actual solver records exist.
