# Structural and Fluent readiness

Execution: literature_synthesis_20261108_corpus_01; continuation9 November 2026. Status: EXECUTED readiness audit. Inputs: existing source-pinned cases and actual raw result files; no new solver execution claimed in this corpus task.

Existing installation records identify ANSYS2026R1, PyMAPDL/PyMechanical/PyFluent and licensed solver executions. They are retained; no package upgrade, installation or new license checkout was performed for the collection audit. A live license inspection is still required immediately before another solve. Mere process or TCP availability is not an analysis state.

Existing conditional intact-capsule case efff5620-6ca7-4e6a-899a-8c7d7d7391d8 has an independent report in research/evidence_workflow/v20261108_01/verification/reports. It verifies an intact axisymmetric cell under its assumptions, including a mathematically computed negative core pressure; absolute pressure/cavitation remains unknown. It is not crack-triggered capsule rupture.

Existing case7f5252d1-d0d7-442f-b6b4-9277ac3211c8 has three actual MAPDL homogeneous patch meshes, native results and an independent scalar/field comparison. Every region uses the same elastic material in that verification limit. It tests implementation and faceted capsule geometry; it does not establish heterogeneous PMMA/DCPD effective stiffness. Its three native Fluent steady-slit meshes have actual case/data files, convergence and conservation evidence. Fine flow error≈0.1954%; fine/middle flow change≈0.5816%; original failed attempts are preserved. That steady, single-phase pressure-driven case is not VOF, meniscus transport, finite-capsule release or curing. No time-step independence is inferred from a steady solve.

## Next structural gate

1. Keep the accepted homogeneous patch and intact-cell cases as separate verification baselines.
2. Resolve exact core/epoxy/shell formulation and interface behavior; approved exploratory inputs must carry their conditional status.
3. Use the audited D/t/vf geometry and confirm actual mesh region volumes, minimum shell resolution, quality, contact/interface definitions and reaction balance.
4. Compare analytical and solver quantities under equivalent geometry, loading, constitutive assumptions and boundary conditions. Affine KUBC is not periodic homogenization.
5. For fracture, require measured or explicitly exploratory matrix/interface energies, strengths, crack geometry and activation mechanism. Mesh convergence of a regularized fracture observable is separate from solver residual convergence. Do not choose a peak nodal stress at a crack singularity as the rupture criterion.

No new crack-capsule simulation was submitted because the scientific gates above remain open. Repeating an existing elastic solve would not resolve the missing target evidence.

## Separate transient capillary benchmark

Before a target release model, define an independent synthetic or source-matched planar channel with verified fluid phase, μ,ρ,γ,θ,T, initial inventory and gas venting. Select transient laminar VOF only if the free surface is the intended observable. Establish Re,Ca,We,Bo and h/x along the full time range, including startup. Prespecify front-position, inventory-balance, residual and mesh/time-step acceptance thresholds from the engineering requirement. Refine mesh and time step independently. Contact-angle implementation and contact-line/grid sensitivity require explicit checks. A single-phase steady slit case cannot satisfy these gates.

The new MATLAB finite-supply slit fixture is a code-verification reference, not a calibrated transient Fluent input. It includes no neck resistance, evolving aperture, trapped gas, roughness, contact-angle hysteresis or curing-induced viscosity.

## Structural-to-fluid contract

Required immutable fields: case UUID, upstream solver run UUID, source/input/result SHA256, evidence IDs and approval ID; SI units; right-handed coordinate frame x=crack advance,y=opening,z=front; geometry revision and mesh-region tags; crack-surface coordinates and normal aperture; rupture opening geometry and event time; initial connected DCPD volume; temperature and fluid-property provenance; gas/outlet boundary condition; mapping/interpolation method and error; volume mapping residual; applicable uncertainty.

Only nonnegative connected apertures may define a liquid-flow domain. Pure smooth ModeII/III slip does not create a normal opening automatically. Enforce available liquid inventory at mapping and throughout the CFD mass balance. Preserve the source and mapped meshes. Label exchange ONE-WAY unless a tested bidirectional scheme actually exists. Reject absent source hashes, units, geometry, rupture evidence or invalid inventory. No current image-based schematic supplies these quantities by itself.
