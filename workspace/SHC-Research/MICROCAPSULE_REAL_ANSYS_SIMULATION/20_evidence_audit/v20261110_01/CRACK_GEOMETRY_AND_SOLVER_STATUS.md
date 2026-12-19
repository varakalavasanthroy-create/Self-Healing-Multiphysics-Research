# Geometry and solver follow-up

Date2026-11-10. Original sources and unsuccessful revisions retained.

CFD02 zigzag:6255triangles, minimumSICN0.7182, connected fluid cavity and
successful STEP area re-import. CFD04 seeded random:6184triangles,
minimumSICN0.6657, seed250427, connected cavity and successful STEP re-import.
Both include finite capsule cavities and prescribed openings. Neither has been
solved in Fluent by this preparation workflow.

The initial CFD03_L0 geometry is connected and round-trips, but its mesh has
minimumSICN0.05524 and a25.7nm edge. Positive cells alone do not make it ready.
Do not use that mesh as a numerically qualified flow case.

Curved revisionsV2–V4 failed the one-connected-face CAD check. Their native
errors and source snapshots remain in the execution logs/mesh directories.
RevisionV5 uses a consistently oriented planar boundary and a40-segment
approximation of a quadratic Bezier centreline. The gap is10um vertically,
explicitly not a true normal offset. This is a different prescribed demonstration
path; it does not modify the old curved case or fit any flow outcome.

V5 paths:
`06_fluent_geometry/CFD03_BEZIER_V5/` — STEP/BREP/XAO.
`07_fluent_meshes/CFD03_L1_BEZIER_V5/` — mesh, topology, exact configuration
and generation-source snapshot.

V5 has13619triangles, minimumSICN0.772699, minimumedge0.804605um,
one connected cavity and successful STEP area roundtrip. The capillary time-step
screening bound for the demonstration fluid is28.3576ns. This screening is not
time-step convergence or native solver verification. See CURVED_GEOMETRY_V5.json.

The approved existing numerical dispatcher still targets the preserved original
case folders. V5 is not silently substituted into it. A future audited run must
pin this exact revised mesh and geometry explicitly.

CFD01_L1_A02 is executing independently under Prefect while this source audit
and small1CPU CAD work proceed. Its actual state and results live at
`14_numerical_verification/isolated_time_20261110_01/RESULT.json` and
`08_fluent_cases/CFD01_L1_A02/`. No downstream case is reported as a completed
simulation before its native time history, conservation and numerical checks.

Mechanical rupture, cure and recovery remain blocked by target-data gaps.
That does not block prescribed-opening flow demonstrations; current downstream
execution is gated by straight-benchmark numerical adequacy instead.
