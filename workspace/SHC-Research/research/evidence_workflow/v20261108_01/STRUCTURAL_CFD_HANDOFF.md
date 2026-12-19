Execution: `evidence_workflow_20261108_01`. Date: 2026-11-08 (Asia/Calcutta). Runtime: Python3.12; MATLAB/ANSYS exact versions in actual run records. Input configuration: source-verified papers, conditional intact-capsule working points, private existing Prefect/n8n/Ollama.

# Structural-to-CFD data contract and gate

No coupled rupture/Fluent job is enabled by the intact elastic baseline. This specification is a prerequisite, not a claim that a CFD solve occurred.

A transferable manifest must contain schema/model version, unique parent structural caseID, exact artifactSHA256, execution/software IDs, evidenceIDs, material-formulationID, temperature, reference pressure and coordinate definition. SI is mandatory: coordinates/displacements/apertures m, time s, pressure Pa (explicit absolute/gauge), density kg/m3, dynamic viscosity Pa*s, surface tension N/m and contact angle rad. Orientations and outward normals must be explicit.

The present axisymmetric mesh coordinates are radial x and axial y; the matched analytical representation maps to (x,0,z) with z=FEy. Reported analytical sigma_yy is hoop stress; tau_xz maps FE radial-axial shear. A2D axisymmetric surface is revolved to3D only with documented volume/area Jacobians. Do not interpret2D cell area as a3D released volume.

A future crack-release handoff must supply an actually verified crack surface/opening, connected positive aperture field, rupture neck geometry/location and retained finite core reservoir. An intact shell or signed local stress is not a rupture surface. Both parent model and geometry uncertainties must accompany any mapping. No interpolation across disconnected faces; preserve integral available fluid volume when remapping. Report before/after volumes and mapping error. A zero/negative aperture stops transport rather than being clipped to an invented positive gap.

CFD admission requires stage_gate('CFD',...) to receive true evidence for structural numerical verification, crack activation geometry, finite supply and wetting properties. Initial/gas absolute pressure, venting/trapped-air behaviour, actual viscosity/density/contact-angle/surface-tension and temperature must be reviewed. Missing initial absolute pressure/cavitation in the current tensile-pressure fixture also requires review.

Only after admission choose models using Re=rho*U*L/mu, Ca=mu*U/gamma, We=rho*U^2*L/gamma and Bo=delta_rho*g*L^2/gamma, with defined scales and uncertainty. Evaluate transient laminar VOF/free surface where justified; do not enable every model or assume an infinite reservoir. Include predeclared mass-balance, spatial/time refinement, front-position/filled-volume checks and vent sensitivity. Slit-flow agreement is code/numerical evidence, not observed capsule release.

One-way exchange must be labelled one-way; matching labels/files is not fully coupled multiphysics. Reaction/conversion/viscosity coupling additionally requires an approved catalyst/formulation and measured kinetics. No generic gel time, recovered bonded area or mechanical healing efficiency is substituted for fluid volume fraction.
