# Shell rupture — BLOCKED
Execution remaining_stages_validation_v20261116_02,16Nov2026. Native ANSYS2026R1 is previously executed for elasticity; this workstream adds no fracture solve.

Existing source: research/advanced_multiphysics/v20261109_01/mechanical and matlab_after/checks.json. Nine pure-mode and four mixed-mode fixed-crack solves contain NO CAPSULE. Three intact bonded axisymmetric shell solves predict elasticity only. Their40.28um capsule differs from the180um CFD demonstration; gauge core pressure about-7.317MPa has an open cavitation/absolute-pressure gate.

Candidate method selection must distinguish matrix crack growth, shell cracking and interface debonding. Calibrated cohesive/contact-debonding laws can represent specified interfaces; a failure threshold alone does not create a validated physical shell opening. XFEM/SMART applicability must be confirmed for the installed formulation before adoption. No unsupported law is selected merely to obtain rupture. Mixed-mode CINT success is not crack-propagation capability evidence.

Required: target shell elastic/rate response and rupture statistics or fracture law; matrix fracture resistance/strength; normal/shear interface strengths and energies; geometry distributions and loads. Source comparison records are in08_validation_and_uncertainty. All target values remain unset. No rupture load, damage movie or physical release surface is invented.

After calibration approval: validate a single-interface traction/separation energy benchmark, then mesh/process-zone resolution, then ModeI crack/capsule interaction. Save actual load increments, reactions, damage variables and predicted opening topology. Only then admit a structural-to-fluid transfer.
