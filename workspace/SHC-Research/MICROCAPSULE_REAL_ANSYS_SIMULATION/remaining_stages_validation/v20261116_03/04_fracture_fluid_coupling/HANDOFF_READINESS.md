# Structural-to-fluid readiness

Status: BLOCKED for predicted rupture transfer; existing CFD uses a prescribed opening.

The normalized spherical-pressure benchmark verifies elasticity only. It contains no matrix crack, shell damage law, or matrix-shell interface law, and cannot supply a predicted rupture aperture. Its displacement field must not be substituted for a fractured geometry. The existing fixed-crack fracture benchmarks likewise do not demonstrate capsule failure.

Before a predicted transfer is enabled, retain immutable references to the structural input, native result, load step, material calibration and mesh-verification record. Export deformed shell and crack surfaces with length units, coordinate frame, surface orientation, rupture location, aperture definition and load/time metadata. A structural load parameter is not automatically the CFD physical clock.

Validate the resulting void independently: positive volumes, no overlapping solids, connected capsule-to-crack passage, resolved opening, documented gas access and boundary labels. Identify whether surfaces were repaired or simplified; quantify any change to crack volume and hydraulic opening. A topology-changing opening requires a staged remesh unless an independently tested alternative is available.

Initial liquid inventory must be calculated from the actual fluid domain. A two-dimensional section uses area multiplied by its declared reporting depth; it must not be assigned a spherical core volume. Preserve the original crack-region definition when calculating volume-equivalent filling length. Record core, neck and crack inventories separately and reconcile native liquid-phase entry and external boundary fluxes with inventory changes.

Release does not establish curing. Conversion requires an identified formulation and calibrated kinetics; mechanical recovery requires supported healed-material and interface properties. Preserve etaG = Gc_healed/Gc_virgin as distinct from conditional stiffness recovery. No cross-stage transfer is approved by passing the dimensionless mathematical benchmarks alone.

Next action: resolve the storage preflight, complete the native three-grid inventory/flux study, and obtain the target fracture calibration listed in the calibration requirements register. Continue the prescribed-opening flow study independently, with its existing label and physical parameters unchanged.
