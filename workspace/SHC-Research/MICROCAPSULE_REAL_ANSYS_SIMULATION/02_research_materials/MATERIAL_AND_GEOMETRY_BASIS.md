# Capsule-release input basis

Execution family: MICROCAPSULE_REAL_ANSYS_SIMULATION; date2026-11-10. Software: Gmsh4.15.2/OCC, Fluent2026R1/PyFluent0.43.0. Configuration is stored per case in `07_fluent_meshes/*/geometry.json` and `08_fluent_cases/*/setup.json`.

This is an actual native solver calculation of a **parameterized, prescribed-open capsule**, not a calibrated target-material prediction. The intended research formulation is PMMA-shell/DCPD-core/epoxy, but the exact PMMA shell population, DCPD grade, catalyst and joint target fracture/wetting dataset remain unestablished. No alternate shell chemistry is silently adopted.

| Input | Value / unit | Evidence and restriction |
|---|---|---|
| Capsule outer diameter |180 micrometres|Current user-authorized geometry default; not a measured target population|
| Shell thickness |1.8 micrometres|Current user-authorized geometry default|
| Core radius |88.2 micrometres|Derived as D/2−t|
| Crack aperture |10 micrometres|User-permitted 2–10micrometre range; upper end selected for first mesh/CPU feasibility|
| Right crack length beyond outer shell |200 micrometres for CFD01|Demonstration geometry; not extracted crack opening displacement|
| Matrix section |440 x280 micrometres|CAD context; matrix is not filled with fluid|
| Second gas-access opening |20 micrometres wide, on left|Explicit prescribed second opening to replace departing liquid with gas. Not a predicted fracture event or intact impermeable shell|
| Liquid density |970 kg/m3|Existing explicitly assumed demonstration fluid; exact DCPD grade/temperature not established|
| Liquid viscosity |0.004 Pa s|Conditional fixture input; published grade-specific comparisons do not validate this target liquid|
| Surface tension |0.032 N/m|Assumed input; target measurement OPEN|
| Static wall contact angle |60 degrees|Assumed input; target epoxy/PMMA wetting measurements OPEN. Stored in SI as pi/3 radians|
| Gas |Fluent air defaults, read back in setup.json|Gas-only backflow at both pressure outlets; no liquid pressure inlet|
| Gravity |Disabled|Micrometre-scale capillary-dominated demonstration; dimensionless checks reported from actual speed and dimensions|
| Cure / healed-region law |Unset|No approved catalyst and target calibrated recovery properties|

Core volume for a full sphere is (4/3)pi(88.2e-6)^3 m3. A2D disk has area pi Ri^2. We use a fixed reporting depth d=4Ri/3=117.6micrometres so ideal disk area times depth equals sphere core volume. The actual initial discrete liquid inventory is integrated from the native finite-volume field and reported independently, including its geometry error. This does not reproduce a sphere's3D curvature, flow resistance or gas entry.

The circular core and the connected neck/crack/gas-access void are the **only** Fluent fluid region. STEP/BREP/XAO files preserve separate MATRIX_EPOXY, CAPSULE_SHELL and FLUID_CAVITY section surfaces. The outer ring is visible geometry and a wall boundary; it is not a solved deformable shell. Openings exist at initialization. All CFD times begin after that prescribed topology is available.

Existing local evidence retained:

* `research/literature/v20261109_master_01/paper_manifest_v3.csv`: recovered publication inventory, not proof of39 full original PDFs reviewed.
* `research/advanced_multiphysics/v20261109_01/SCIENTIFIC_GAPS_AND_METHODS.md`: source-page applicability audit. McDonald2019 (10.1038/s41598-019-54242-7) uses UF/epoxy-solvent capsules; Wang2019 (10.3390/app9194098) uses UF/DCPD; neither calibrates PMMA/DCPD shell rupture.
* Existing Peng2020 extraction concerns PMMA/n-octadecane, not DCPD; adopted elastic constants do not supply capsule Weibull failure parameters.
* `microcapsule_geometry_library/`: preserved G01–G12 CAD, paths and meshes; no CAD opening is treated as computed rupture.

Mechanical crack-triggered shell failure remains BLOCKED by missing compatible shell failure statistics, matrix fracture and interface laws. Existing fixed-crack and intact-shell elasticity results remain preserved and cannot be relabelled as damage evolution. The present user instruction explicitly authorizes this independently labelled prescribed-opening alternative. It does not turn assumed fluid properties into measured data or close the earlier capillary refinement failure.
