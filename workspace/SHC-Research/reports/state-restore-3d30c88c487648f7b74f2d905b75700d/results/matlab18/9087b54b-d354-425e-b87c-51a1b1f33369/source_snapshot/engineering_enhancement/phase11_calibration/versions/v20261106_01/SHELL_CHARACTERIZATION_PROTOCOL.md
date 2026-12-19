# PMMA shell and activation characterization plan

Identifier v20261106_01; 6 November 2026; analytical software MATLAB R2025a; target PMMA/DCPD/epoxy formulation OPEN. No instrument reading or acquisition is reported.

## Preparation and registration

Use actual matrix, shell and core lot records. Retain uncured/handled/epoxy-processed/stored groups and record their thermal/mechanical histories. Register each capsule ID, diameter, local thickness map, observable flaws and location before destructive loading where possible. Postmortem cross-sections must be linked to that same tested capsule. Record preparation-induced damage, section orientation and uncertainty; a single representative SEM thickness does not define the population distribution.

## Instruments and observables

| Technique | Role | Required qualification / limitation |
|---|---|---|
| Optical imaging and SEM cross-section/fractography | Diameter, paired thickness, surface defects and rupture/debond morphology | Calibrated length scale, resolution, sectioning/tilt corrections, segmentation repeatability; coating/vacuum/preparation can alter polymer/core |
| TEM | Optional unresolved shell layers/defects | Use only if SEM resolution is insufficient; preparation artifacts and core loss documented |
| AFM / profilometry | Local surface morphology or stiffness comparator | Tip/load/roughness calibration; local indentation is not global tensile rupture strength |
| Instrumented microcompression | Force-displacement and candidate shell modulus/contact inversion | Force/displacement/drift calibration, core pressure/contact and loading rate; no direct force-to-tensile-strength substitution |
| Embedded notched specimen with synchronized load and microscopy/DIC | Capsule/crack registration and competing activation events | Actual specimen geometry, crack position, temporal/length resolution and mode content; propagate-event classification uncertainty |
| Appropriate micromechanical tension/shear-sensitive geometry | Independent check on failure mechanism | Verify loading and inverse stress mapping; geometry selected to match claim rather than assuming compression transfers |
| FTIR, DSC, TGA | Shell/core chemistry, transitions and composition/stability comparators | Assign signals/baselines; these do not independently determine shell Weibull strength or adhesion |

Measure PMMA modulus and strength versus relevant rate and temperature, with actual core composition and processing history. Bulk PMMA sheet indentation is a comparator; thin-shell structure, confinement, defects and core plasticization may change the response. Residual stress and shell/core or shell/matrix adhesion remain OPEN until a suitable release/deformation or interface experiment and inverse interpretation are justified. Surface images alone do not quantify residual stress or adhesion energy.

## Repeatability and uncertainty

Use independent batches, repeat instrument checks and blinded/repeated image segmentation. Record each uncertainty component with its coverage convention: force, displacement, calibration drift, radius/thickness/section orientation, segmentation, load timing, crack position, temperature/rate and inverse-model assumptions. Propagate covariance from paired D/t and force reduction; nominal instrument resolution is not the complete uncertainty budget. Actual uncertainty values and specimen counts remain OPEN until instruments and pilot measurements exist.

Choose recording rate from the observed event duration and required bracket precision; do not invent a universal camera frame rate. Report exact versus interval event classification and maximum applied load for survivors. Use the existing sample/run/calibration/raw-hash contracts.

## Failure-mode observation

Use FAILURE_MODE_CLASSIFICATION.csv. Synchronize images with load/displacement and, where feasible, released-liquid registration. A force drop alone does not distinguish shell fracture from interface debonding. Shell rupture alone does not demonstrate hydraulic access. Track crack deflection/penetration and retained core separately. Compare the observed path to the current initiation approximation; request a resolved fracture/contact study only if the discrepancy requires it. ANSYS remains deferred.
