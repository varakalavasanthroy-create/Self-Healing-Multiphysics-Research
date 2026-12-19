# Mechanical rupture and structural-to-fluid status

Execution family: MICROCAPSULE_REAL_ANSYS_SIMULATION; date2026-11-10. Installed/native-tested solver: ANSYS2026R1. New fluid geometry defaults: outer diameter180um, shell1.8um, core radius88.2um; units and files in `06_fluent_geometry/CFD01`. Input evidence status: PARAMETERIZED_DEMONSTRATION, not target calibration.

The current Fluid CAD contains a pre-existing right opening and an additional left gas-access opening. It is a **prescribed post-rupture geometry**, not a computed mechanical failure result. The matrix and shell CAD section surfaces are distinct from the fluid cavity and are available as STEP/BREP/XAO. These are fixed walls in Fluent. No stress, deformation, crack-growth or damage field is assigned by the visualization.

| Requested state | Actual status |
|---|---|
| S0 intact matrix and capsule | Existing G01–G12 CAD preserved; new CFD geometry is already open, not an S0 solver state |
| S1 load and matrix deformation | No new matching180um mechanical solve executed |
| S2 crack–capsule interaction | No new matching calibrated crack-interaction solve |
| S3 damage initiation | BLOCKED: compatible shell and interface failure laws unavailable |
| S4 shell rupture | NOT COMPUTED; openings prescribed |
| S5 computed fluid-accessible aperture | NOT AVAILABLE;10um CFD crack aperture and openings are prescribed geometry inputs |

The preserved prior MAPDL cases in `research/advanced_multiphysics/v20261109_01/mechanical` verify fixed-crack KI/KII/KIII and intact-cell elasticity only. The cracked cases contain no capsule; the intact capsule has a different40.28um diameter and a negative-pressure/cavitation applicability gate. Neither is a valid computed upstream rupture source for this180um CFD demonstration. No fake mechanical animation or combined fracture-to-flow video is generated from those cases.

To execute a scientifically defensible target rupture model, obtain compatible matrix fracture resistance, shell failure statistics or fracture-energy/strain calibration, and shell–matrix interface strength/energy with loading rate and temperature. PMMA/n-octadecane elastic fits do not supply PMMA/DCPD rupture calibration. UF/DCPD papers cannot silently supply a PMMA shell law. Bulk yield stress is not a calibrated capsule rupture distribution.

Future staged transfer must retain immutable structural run/input/result IDs, source hashes, geometry units, crack-local frame, actual load/time, deformed wall surfaces, extracted aperture, opening topology, liquid inventory, mapping error and scientific acceptance status. Validate connected fluid volume and non-overlap before meshing. Set coupling=ONE_WAY only after an actual transfer. Conventional FSI does not by itself demonstrate topology-changing rupture. No ModeIII propagation or SMART support is inferred from successful fixed-crack CINT extraction.

The user explicitly allows a separately labelled prescribed-opening flow case when calibrated rupture is unavailable. That is the current executable scope. Curing and recovery remain outside this flow calculation.
