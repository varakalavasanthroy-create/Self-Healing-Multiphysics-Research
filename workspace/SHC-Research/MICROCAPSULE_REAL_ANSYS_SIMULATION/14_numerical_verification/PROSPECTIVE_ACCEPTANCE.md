# Prospective release and animation gates

Execution family: MICROCAPSULE_REAL_ANSYS_SIMULATION; recorded2026-11-10 before the first completed600-step capsule result. Fluent2026R1, PyFluent0.43.0, double precision CPU1. Case/mesh configuration is immutable in each native attempt folder.

This authorizes a **flow demonstration**, not closure of mesh/time verification or experimental validation. The earlier capillary refinement remains failed and unchanged. User permits an independent prescribed-opening finite-capsule demonstration; no new measured property or computed rupture is inferred.

Before any release MP4 is made, require all of the following:

1. Native physical end time equals requested steps x dt; no native divergence or nonfinite field markers.
2. At least10 nonidentical nonzero-time VOF arrays, matching separate saved DAT files and native PNG frames, each traced by SHA256 and exact time.
3. Liquid starts confined to the circular core. Initial patch selection on the unstructured cells is read back, corrected only at t=0 via documented native SVAR setter to the prescribed centroid IC, and independently integrated. No evolved field is edited.
4. Capsule inventory decreases by at least0.01% of initial inventory; crack inventory increases by at least0.001% of initial inventory; equivalent occupied crack length is at least two nominal wall cells. These are minimum observable-release conditions, not numerical error estimates.
5. Maximum saved-time global liquid balance error, including integrated native per-step boundary flux, <=0.001 of initial inventory. This retains the existing0.1% conservation budget. It does not imply accurate interface location or healing efficiency.
6. No liquid inlet; gas-only backflow at both pressure outlets. Boundary flux and remaining inventory are reported; total inventory is finite.
7. Every requested physical step has a native convergence announcement under configured1e-5 residual criteria. Inner-loop iteration limits are not a substitute for convergence.
8. Native images remain separate from annotated postprocessing. Rendered fields are original cell values, without invented intermediate states. Camera includes the capsule and crack; overlays use the actual CAD dimensions and prescribed openings. Video labels physical time and prescribed rupture.

Separate numerical studies must assess mesh and time sensitivity before quantitative predictive claims. Initially compare core release, actual crack liquid volume and penetration at the same physical time. Do not renormalize initial inventories between meshes to hide geometry error. No GCI or convergence order is inferred from two meshes or a nonmonotonic sequence.

Initial dt5e-8s is screened against0.4 sqrt(rho min_edge^3/(pi gamma)). Actual saved speed/min-edge Courant and native global Courant, residuals and bounded volume fractions remain additional checks. Gas reverse flow at a pressure outlet is expected for the prescribed gas replacement; liquid backflow is forbidden.

Physics and model limits: actual 2D cavity with finite initial liquid, explicitly prescribed right opening plus left gas-access opening, fixed walls and static assumed60degree wetting. The model omits mechanical rupture, moving crack geometry,3D curvature, cure and mechanical recovery. Flow-only success must retain these limits.
