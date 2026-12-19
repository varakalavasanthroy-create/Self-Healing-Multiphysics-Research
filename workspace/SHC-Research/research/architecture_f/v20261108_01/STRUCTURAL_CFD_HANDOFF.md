Execution: architecture_f_20261108_01. Generated: 2026-11-08T16:11:46.118241+00:00.

Software: MATLAB R2026a Update5; ANSYS2026R1; Python3.12.14 science /3.12.10 isolated coordinator. Exact versions, source hashes and input configurations are in LOCAL_COMPATIBILITY.json, COORDINATOR_REQUIREMENTS.lock.txt and each raw execution record. No experimental target calibration is claimed.

# One-way handoff contract and separate Fluent readiness

Status: BLOCKED for target rupture-driven flow. The new homogeneous patch contains no crack, rupture opening, release neck or realistic core-fluid law. It cannot supply a target CFD rupture geometry.

Required transfer: source case UUID; solver and input hashes; approved physics-spec hash; mesh/topology hash; SI unit map; right-handed coordinate basis and origin; crack-face IDs and signed normal orientation; unloaded/deformed coordinates; time in seconds; aperture field and face correspondence; uncertainty; conservative volume calculation; rupture opening and connected component ID; finite released/retained supply and initial absolute liquid/gas pressures. A nonpositive/disconnected gap must not be silently converted to an open flow channel. Interpolation needs a declared mapping and error/conservation budget; no nearest-node guess presented as validated transfer.

Separate prescribed-slit benchmark: incompressible Newtonian laminar flow with explicit physical or synthetic parameters, no infinite reservoir substituted for a finite capsule. Steady pressure-driven planar slit analytical Q=w*h^3*DeltaP/(12*mu*l) is distinct from capillary moving-front/VOF. Capillary pressure2gamma*cos(theta)/h assumes stated geometry/contact angle; wettability and temperature must be traceable. Chemistry and dynamic mesh stay disabled unless a specific justified question/data requires them.

Existing `research/validation_images/v20261106_01` contains earlier actual Fluent slit cases and native images. They are preserved and were not rerun here. At least one inspected32-cell execution has unequal inlet/outlet flux and status SOLVED_REQUIRES_NUMERICAL_COMPARISON; it cannot be used as an accepted transient capsule-release benchmark. A prior velocity contour or model launch does not satisfy mass conservation. Mixing Shell94 viscosity20degC with reference density25degC is a mathematical comparator, not an identified common-temperature target fluid.

Acceptance before coupling: compatible structural deformed/crack/rupture output; independently verified geometry mapping; finite initial volume; vent/air conditions; target wetting data; benchmark residual and conservation balances; mesh refinement at fixed sufficiently small timestep; time refinement at fixed sufficiently fine mesh; front/filled-volume comparisons at common times. Proposed future thresholds are recorded before execution, never selected to make the current result pass. No new Fluent solver job was submitted from the local graph.
