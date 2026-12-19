# Structural and Fluent readiness
Local ANSYS 2026 R1 executables are installed. Existing LINK180 smoke evidence is only an elastic-bar execution. The latest user prompt authorizes local research benchmarks; no service exposure, private network enrollment or automatic simulation schedule is enabled.

1. Execute the existing intact axisymmetric liquid-core capsule generator with PLANE183, not a shear-bearing solid DCPD core. Compare displacement, stress tensor and pressure against the same analytical uniform-tensor problem. Refine shell/radial/angular mesh and outer radius independently.
2. Execute the separate 3D capsule-free cracked-matrix benchmark. Check signed KI/KII/KIII, J, contour stability and displacement refinement. Exact leading-field outer/end displacement conditions are a verification fixture, not the actual finite specimen.
3. A crack-containing capsule specimen requires actual geometry, interface/activation evidence and a defensible propagation law. It is not supplied by combining plots from 1 and 2.
4. Target CFD remains gated until a defensible opening/aperture/supply/vent geometry exists. A converged intact-shell benchmark alone does not open that gate. Measured wetting and liquid grade are also required for target validation.

Predeclared benchmark tolerances, chosen as engineering verification targets rather than universal validation rules: capsule pressure relative error <=0.5%; capsule nodal shell displacement relative L2 <=1%; element-mean versus centroid analytical shell stress RMS <=2% on finest mesh (sampling difference disclosed); finest/middle metric change <=2%; largest/next domain change <=1%; normalized liquid closure residual <=1e-8. Crack SIF and J error <=5% outside the first two contours with contour spread <=5%, fine/middle change <=2%. Failure leaves the affected stage unverified and all failed raw evidence retained.

Resource ceiling: one heavy solver at a time, two cores, requested 1 GiB MAPDL memory, at least 8 GiB available RAM and 20 GiB free disk before launch. License availability is established only by successful actual solver startup/solution, not installation. Do not retry license failures indefinitely. No target experimental validation is implied.

Execution: `engineering_05ae65d5-83d9-479b-ac56-a64f2f11a249`. UTC: 2026-11-06T14:45:54.400077+00:00. Software: Python 3.12; current MATLAB and solver versions recorded by actual runs. Inputs: Preserved analytical-v1 and formal connected_consistent; conditional SI verification fixtures.
