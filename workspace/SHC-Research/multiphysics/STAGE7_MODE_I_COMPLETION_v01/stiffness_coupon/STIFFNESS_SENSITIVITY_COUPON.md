# Native Mode I cohesive stiffness coupon

The Workbench INTER204 fixture passed all eight V11 acceptance checks over 40 saved substeps. Doubling the onset-to-completion opening ratio to `5e-5` halved the initial normal stiffness to `1.94821e17 Pa/m`. The specimen, 39 MPa peak traction, 78.071691 J/m² separation work and original verification limits were retained. The two early opening knots were aligned with half-onset and onset. [Pinned inputs](INTER204_VERIFICATION_PLAN.json)

| Quantity | Native result | Frozen limit |
|---|---:|---:|
| Peak normal reaction | 0.0312 N | Compared over the full loading path |
| Maximum normal reaction error / peak | 2.80048e-12 | 0.005 |
| Maximum combined support force / peak | 1.11200e-16 | 5e-5 |
| Maximum tangential reaction / peak | 1.41946e-16 | 5e-5 |
| Maximum opening error | 1.69407e-21 m | 1e-11 m |
| Full separation work per area | 78.07169117631 J/m² | 0.005 relative error |
| Relative full work error | 2.03793e-12 | 0.005 |

The independently computed work includes unloading and reloading. The converged solution reproduced the unloading response and zero-traction tail. The solver logged zero errors and four warnings associated with the coincident corners of the inherited triangular element, inactive solver shape checking and a small Newton reference force. Independent deck verification checked the positive solid Jacobians, coincident opposing faces and triangle area. [Preflight](MECHANICAL_PRE_SOLVE_RECEIPT.json) · [Native result checks](INTER204_NATIVE_LAW_VERIFICATION.json) · [All 40 saved responses](INTER204_NATIVE_TRACTION_SEPARATION.csv) · [Solver output](INTER204_Mode_I_Verification_files/dp0/SYS-1/MECH/solve.out)

Workbench preprocessing imported the pinned CDB and opened Mechanical. The batch journal reopened that project and called `Mechanical Solution.Solve(True)` on two cores under the existing lock. Launch readiness captured the free-memory, free-space and available ANSYS license checks. [Workbench model](INTER204_Mode_I_Verification.wbpj) · [Workbench archive](INTER204_Mode_I_Verification.wbpz) · [Readiness](LAUNCH_READINESS.json) · [Mechanical solve log](MECHANICAL_NATIVE_SOLVE.log)

The result verifies this implementation of a conditional pure opening law in an isolated coupon. G01 mesh and stiffness sensitivity, physical epoxy calibration, crack growth, and PMMA or interface failure remain independent assessments.
