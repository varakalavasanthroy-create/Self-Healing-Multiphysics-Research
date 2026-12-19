# Controlled G01 capsule contact plan

Stage 6C5 · Prepared · execution blocked

Enter Stage 6D only after a contact methodology is qualified for cracked-body use and explicitly approved. Retain the material and geometric facts of the G01 registry. Open the historical native meshes and both crack faces read-only, verify the 180 µm diameter and 1.8 µm shell thickness for this configuration, and preserve the approximately 6.000078 µm ligament from the native evidence. Use the historical 1.5 GPa core bulk parameter as the common conditional model only where the corresponding core coupling is implemented. Keep 2 GPa historical variants separately identified. Check the structural representation of volumetric core loading and its support; bulk modulus alone does not justify core shear stiffness.

| Case ID | Controlled loading target | Required reviewed evidence |
| --- | --- | --- |
| G01_C01_M1 | Opening | Gap and contact state through the ramp, deformed ligament and resolved normal jump |
| G01_C01_M2 | In-plane sliding | Normal reaction and gap during sliding, nonpenetration, spatial frictionless traction, local sliding jump |
| G01_C01_M3 | Antiplane tearing | 3D local crack-front frame, normal constraint and out-of-plane tangential jump along the front |
| G01_C01_M4 | Controlled mixed loading | Explicit three-component load amplitudes and measured local response, with contact status and active footprint |

1. Pin the input mesh, material records, boundary/load files and measurable acceptance quantities before preparing a case. Pair the crack surfaces with separate contact and target IDs. Verify element orientation, initial gap, local frame and the continuous intact ligament. Keep shared nodes where predicted kinematics require them. Include support work for all prescribed displacements.
2. Develop stable, nonredundant essential constraints with enough independent normal trace equations to resolve pressure. Confirm reaction allocation on free and prescribed equations. State the assumptions behind frictionless idealization, and preserve native warnings and any penalty fallback. Limit the first test to one admitted representative geometry and loading path using the shared local solver lock.
3. Export unsmoothed native pressure, normal gap, traction components, status and projected contact positions where available. Independently match deformed surfaces and total forces, verify local Jacobians, complementarity and work. Measure the normal separation and two signed tangential jumps in the local basis. Keep the mapped XZ or local-plane support limits explicit. Report closed sliding without a hydraulic opening. Check material and contact force scaling under mesh change.
4. Qualify a crack-driving measure with independently computed contact-aware virtual crack extension or a verified face-traction-inclusive formulation. Under prescribed loading, retain support work, active-set changes and contact constraints in the change of potential energy with crack area. Under traction loading include the external work of the prescribed loads. Check signs against separate traction-free and closed homogeneous references. Review contour support or the admissible energy domain before comparing modes. The Stage 5 traction-free domain method and homogeneous SIF relations do not authorize calculations with active contact or capsule inclusions in the domain.
5. Once numerical admissibility is recorded, assess local mode mixity from the verified solution. Permanent crack growth, shell rupture, hydraulic geometry and Fluent admission require additional damage, material and topology evidence in later stages.

Approval applies to the replacement verification methodology separately from any G01 model execution. A G01 production workflow is not enabled by this plan. Required inputs are the qualified B2/B5 results, written approval of the revised gate, a bounded Stage 6D test plan and actual contact-fracture evidence before any downstream fracture admission.

[Current admission proposal](REVISED_CONTACT_ADMISSION_PROPOSAL.json) · [Historical 240-case registry](CORRECTED_240_CASE_REGISTRY.csv) · [ANSYS 2026 R1 Fracture Analysis Guide](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/pdf/Ansys_Mechanical_APDL_Fracture_Analysis_Guide.pdf)
