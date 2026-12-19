# Approved execution scope

Execution family: agent_execution_20261108_01. Date: 2026-11-08.
User requested a fresh run of local research agents, MATLAB, structural ANSYS and
Fluent. This authorizes the existing frozen homogeneous elastic verification
and a separately justified synthetic planar-slit verification, not target
material laws, chemistry or physical healing claims. No software upgrade.

Order: source-hash checks → seven local JSON-proposal roles → limited recorded
verification authorization → actual MATLAB geometry/elastic and slit references
→ three native structural meshes → comparison → separate Fluent slit meshes
→ numerical report/notification. Prefect is the sole execution scheduler.
One signed owner approval and one durable case ID identify an explicitly requested
replicate. Retries of that same request cannot start another solver.

Structural: unchanged architecture_f/v20261108_01/ELASTIC_PROOF_SPECIFICATION.md.
Fluent: Newtonian incompressible laminar 2D steady planar channel; h=10um,
L=1mm, rho=970kg/m3, mu=.004Pa*s, inlet total gauge pressure1Pa,
outlet static gauge pressure0Pa, no-slip walls, unit out-of-plane depth.
These are SYNTHETIC benchmark constants, not a calibrated common-temperature
DCPD grade. Re based on aperture is~5.05e-6; dynamic inlet head is negligible
at the declared1% error budget. No free surface, wetting, finite reservoir,
rupture neck, reaction, dynamic mesh or structural-to-fluid coupling is claimed.

Reference: u(y)=DeltaP*y*(h-y)/(2muL), Q_per_depth=h^3*DeltaP/(12muL),
mdot_per_depth=rho*Q_per_depth. MATLAB numerical quadrature independently
checks the integrated flow and wall-force balance. Meshes nx=120 and
ny=8/16/32; same geometry, material and solver settings. Predeclared gates:
mesh positive/closed and outward area vectors; solver-reported convergence;
mass imbalance<=1e-3 on every mesh; fine profile L2 and flow-rate error<=1%;
fine-middle flow change<=2%. Coarse/intermediate profile and flow errors<=5%.
No timestep study is applicable to a steady benchmark; target transient
VOF and time convergence remain blocked by the target handoff/evidence gate.

Face c0/c1 and area-normal convention is checked explicitly. This is a new,
versioned template, not a silent alteration of earlier failed meshes.
Official references:
https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/flu_udf/flu_udf_DataAccessMacros.html
https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/flu_ug/flu_ug_bcs_sec_bound_cond.html

Local analysis uses already-qualified qwen3:4b,4096context,keep_alive0,no tools.
No Codex request or Codex quota is needed for this job. This does not implement
automatic transfer of a standalone Codex chat/CLI session or prove cloud quota
exhaustion/recovery. The existing local OpenClaw routing remains unchanged.

## Version2 mesh correction

The first face-orientation hypothesis was rejected by the actual Fluent check.
The reviewed2D area vector is(dy,-dx), outward fromc0, with counterclockwise
owner-cell boundaries. Positive native cell volume and no left-handed/degenerate
mesh warnings are now mandatory BEFORE iterating. Failed template and raw outputs
are preserved. Physics, constants and acceptance tolerances are unchanged.
