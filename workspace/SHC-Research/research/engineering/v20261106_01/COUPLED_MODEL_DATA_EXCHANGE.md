# One-way analytical / structural / CFD exchange contract
No fully coupled multiphysics or real structural-to-Fluent case has been executed. The current workflow is independent benchmark comparisons plus a validated manifest contract.

| Stage | Input | Output | Gate |
|---|---|---|---|
| Analytical matrix | SI K, plane state, E,nu, geometry/provenance | signed tensor and displacement/aperture query | validity of leading field, actual specimen Y |
| Structural intact capsule | matching uniform tensor/materials/geometry | shell tensor, displacement, pressure, mesh/integral diagnostics | benchmark accuracy only; no release geometry |
| Crack-capsule target | actual crack/capsule, contact/interface/rupture evidence | shell activation and connected opening/aperture history | OPEN; no substitute from separate fixtures |
| Transport / CFD | finite initial liquid, actual neck/crack/gas/wetting | front, volume, flux, retained mass histories | structural geometry, mesh/time/mass checks |
| ROMP | approved grade/catalyst and calibration IDs | conversion/network/temperature/gel/viscosity history | OPEN formulation-specific kinetics |
| Recovery | measured bonded area and mode energies | separate etaG,I/II/III | independent matched fracture data |

Each exchange has canonical UUID case ID, schema version, evidence class, SI unit dictionary, formulation ID, source-file SHA256, right-handed orthonormal rotation and strictly increasing nonnegative time array. Numerical CSV/JSON only; no executable scripts or arbitrary shell payloads. Local path confinement, duplicate filenames, checksums, NaN rotation and overlapping calibration/validation identifiers are tested. The contract verifies syntax/integrity, not the truth of a supplied provenance assertion. A human scientific review remains necessary.

Coordinates: analytical x ahead of tip, y normal, z front. Axisymmetric FE X=radial,Y=axial,Z=hoop maps at phi=0 to analytical [X,0,Y]; stress order is permuted before comparison. Document every rotation and origin before spatial transfer. Traction/displacement should be interpolated within matching material regions without averaging across interfaces or the crack discontinuity. Store mapping weights, unprojected residuals and the geometry hash. Require nonnegative aperture, consistent normal orientation, and volume conservation before accepting an aperture field.

Use a common physical time grid with recorded interpolation and no unlabelled extrapolation. Preserve irreversible state and cumulative liquid/cure histories across restarts. Transfer uncertainty as calibrated joint samples/covariance with parameter IDs; do not present assumed OAT ranges as posterior uncertainty. Distributed file transport, atomic remote publication and authoritative cross-machine leases remain separate deployment work, not established by this local schema.

Execution: `engineering_05ae65d5-83d9-479b-ac56-a64f2f11a249`. Created UTC: 2026-11-06T14:45:54.400077+00:00. Software: Python 3.12; current MATLAB and solver versions recorded by actual runs. Inputs: Preserved analytical-v1 and formal connected_consistent; conditional SI verification fixtures. Actual run timestamps/versions are in the linked execution JSON.
