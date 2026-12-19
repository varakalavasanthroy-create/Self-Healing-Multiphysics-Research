# Structural-to-fluid handoff gate

Execution capsule_healing_20261109_01; 2026-11-09. Software versions: software_resource_audit.json. Input configuration: ../input_manifest.json. Status: PROPOSED / BLOCKED, not an executed coupled analysis.

The preserved intact axisymmetric elastic result is useful for a conditional stress cross-check. It provides no rupture opening, crack path or propagated fracture surface. The negative core-pressure closure additionally requires absolute-pressure and cavitation evidence before interpreting a real liquid-filled capsule. Do not pass these fields off as a fracture event.

Required handoff fields: immutable case ID; native solver version; source/input/result SHA256; material formulation ID and evidence class; coordinate origin/axis/dimensionality; geometry length units in metres; crack-wall geometry; aperture distribution and its extraction method; shell opening geometry; actual load/time and load history; cavity volume; liquid inventory; initial absolute liquid/gas pressures; vent/gas replacement mechanism; wall wetting parameters and uncertainty; mapping/interpolation method; upstream validation status and human approval identity. Preserve source mesh and mapped mesh separately. Check topology, positive volume, no unintended leaks, conservation and reference frames before transient initialization.

Where a documented pre-ruptured geometry substitutes for absent fracture physics, set `rupture_origin=ASSUMED_PRE_RUPTURED`, `structural_rupture_validated=false`, and `coupling=NONE`. A later real geometry transfer is ONE_WAY until actual data exchange and consistency checks prove otherwise. Do not include an invented rupture time.

An initial finite core inventory must be distinct from pressure boundaries: no liquid-reservoir inlet may remain in the capsule demonstration. Air entering a vent is a boundary condition, not healing liquid creation. Count losses through every boundary. A closed full incompressible rigid capsule cannot empty without gas entry, compliance or phase change. Specify one, with evidence or an explicit benchmark assumption.

A 2D circular cavity represents an extruded cylinder. An inventory-equivalent depth can be d=V_sphere/A_circle=4Ri/3, if used consistently; it does not reproduce a sphere's curvature or resistance. Use the same depth across grid refinements, record discretized core-volume error, and never normalize each mesh to hide geometry error. A real spherical capsule requires a separately checked 3D domain.

The independent capillary benchmark must first meet its prospective analytical, mass, mesh and time gates. Current pilot field exports alone do not authorize a scientifically accepted finite-release result. Filling is not polymerization, bonded area or strength recovery.
