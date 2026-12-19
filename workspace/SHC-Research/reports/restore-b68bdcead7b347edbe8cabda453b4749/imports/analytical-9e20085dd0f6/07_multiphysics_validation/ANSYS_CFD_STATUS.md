# ANSYS AND CFD — STATUS (Stage 7)

Both interfaces were genuinely executed this session (`ansysInterface(cfg)`, `cfdInterface(cfg)` — not
merely read as source code). Both honestly report **NOT AVAILABLE / NOT EXECUTED**, exactly as every
prior checkpoint in this project has stated, because neither ANSYS nor a CFD solver is installed in
this environment. Nothing here claims otherwise.

## ANSYS (FEA) — objective, setup, assumptions, boundary conditions

- **Objective**: independently solve the single-capsule shell-mechanics problem (stress concentration,
  peak location, rupture-relevant stress) in a genuinely separate commercial FEA package.
- **Independence design**: the exported APDL deck (`self_healing_capsule.inp`, genuinely regenerated
  this session) contains geometry, material properties, and loading only — **no MATLAB stress values**.
  ANSYS would have to solve the boundary-value problem itself; importing MATLAB's own answer back in
  would make the "validation" circular and prove nothing. This was confirmed by reading the actual
  export code (`ansysInterface.m`), not assumed.
- **Exported parameters** (real, this session): matrixE, matrixNu, shellE, shellNu, coreBulkModulus,
  capsuleOuterRadius, capsuleInnerRadius, crackTipDistance, stressIntensity, remoteStress — see
  `STAGE7_ansys_exportedParameters.csv`.
- **Mesh plan** (real, exported): 4 levels (coarse/medium/fine/very-fine, element-size factors
  0.40/0.20/0.10/0.05) — see `STAGE7_ansys_meshPlan.csv`. This is the *plan* ANSYS would follow; it was
  not executed by any solver.
- **Comparison metric / acceptance criterion (as designed, not yet exercised)**: `mesh_level`,
  `element_count`, `sigma1_max_Pa`, `sigma_m_Pa`, `C0_Pa`, `C2_Pa`, `peak_theta_deg`,
  `peak_radius_over_b` — the same quantities already cross-checked against the PDE Toolbox FEA in
  `FEA_PDE_TOOLBOX_CROSSCHECK.md`, so a future real ANSYS run would slot into the same comparison
  framework already validated against a second independent method.

**Real status this session**: `feaReady = true` (deck genuinely written), `feaValidated = false`,
`status = "NOT AVAILABLE"`, reason (from the code's own honest self-report): *"No ANSYS results file is
present. ANSYS is not installed in this environment, so the independent structural validation has NOT
been executed. The deck is ready to run where ANSYS is available."*

## CFD — objective, setup, assumptions, boundary conditions

- **Objective**: independently solve the healing-agent transport problem (crack filling, flow rate,
  pressure, capillary effects) with a real CFD solver.
- **Independence design**: the exported case (`transport_case.json`, genuinely regenerated this
  session) specifies the physical problem only (tapered-crack geometry, fluid-property *intervals* —
  not single working-point values, since viscosity/surface tension/contact angle are all unmeasured
  data gaps DG-14/DG-12/DG-13 — wetting condition, release boundary condition) and the required
  outputs a CFD run must independently produce (transport distance/time, flow rate, front pressure/
  velocity, released volume, mass residual). No MATLAB transport result is embedded in the case file.
- **Regime expectation stated for consistency-checking only**: Reynolds << 1 (Stokes lubrication), Bond
  << 1e-2 (gravity negligible) — explicitly noted in the case file as a check on the CFD run's
  self-consistency, not a prescription of its answer.

**Real status this session**: `cfdReady = true` (case file genuinely written), `cfdValidated = false`,
`status = "NOT AVAILABLE"`, reason: *"No CFD results file is present. No CFD solver is available in
this environment, so the independent transport validation has NOT been executed. The case specification
is ready to run elsewhere."*

## Why this is not silently worked around

Per the Stage 7 hard rule ("do not claim validation merely because a simulation runs") and this
project's standing anti-fabrication rule, no ANSYS or CFD number is invented, estimated, or
approximated here. The honest, complete Stage 7 record for these two methods is: **export interfaces
built and genuinely exercised, both self-report NOT AVAILABLE, real deck/case files exist as evidence
and are ready for a future session with the actual solvers installed.**
