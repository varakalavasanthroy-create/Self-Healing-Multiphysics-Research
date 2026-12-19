# Quantified mesh warnings

Execution stage5_20261116_05;2026-11-16. Python3.12.14; NumPy2.5.4; native MAPDL2026R1 Build26.1 Academic Research. Inputs: criteria.json, per-export manifest.json, native decks and source SHA256. All reported fracture results are numerical, not experimental.

Stage4 maximum reported aspect ratios grow245.2 ->978.6 ->2201.0. Warning element IDs, centroid radius, native warning ratios, quadrature Jacobian determinant/conditioning/scaled metric and independently integrated energy are stored in mesh_quality/*.csv. These are actual warned IDs, not estimated element counts. Per-domain signed/absolute contributions are in MESH_QUALITY_SUMMARY.json and per-domain NPZ files.

The warning regions are close to the front; fine3D Jacobian conditioning reaches about15860. Positive Jacobians are necessary, not proof of general mesh quality. Thus neither singular-tip stress nor arbitrary heterogeneous fracture is admitted by these meshes. The bounded domain-J result is supported by separate domain/quadrature/refinement/reference checks and the new energy-release branch.

The quality branch changes radial spacing and axial depth/constraint as well as shape quality. It is a separate controlled plane-strain benchmark, not an isolated causal aspect-ratio experiment. Its fine run has no aspect-ratio warnings, retaining wedge-at-high-gradient recommendations and CHECK,ESEL messages. This distinction prevents claiming that every difference is caused only by aspect ratio. Native .err warnings are never removed or hidden.

A small finest-middle difference alone is not used as mesh independence. In the independently computed J values, reference error, domain spread, quadrature stability, field-reconstruction discrepancy and energy-release agreement all pass the frozen tolerances. This admission is for integral J only. Future near-capsule tip/damage/contact quantities need their own mesh study and appropriate element technology.
