# Architecture discovery and calculation audit
The immutable archive, active versioned model, desktop adapters and research packages are separate layers of the existing project. This audit does not rebuild them.

| Layer | Location relative to project | Role |
|---|---|---|
| Immutable uploaded archive | imports/analytical-9e20085dd0f6 | 1,218 safely staged files; original ZIP hash retained in reports/analytical-import |
| Active source | models/analytical-v1/engineering_enhancement | corrected_model plus framework/+shm; preserved numerical kernel simplification |
| Entry points | matlab/runImportedVerification.m; matlab/runDesktop18Phases.m; framework/runEnhancementStudy.m | Desktop portable verification, 18-phase software execution, analytical study |
| Physical integration | connected_assessment/runConnectedAssessment.m | Four access/closure scenarios; chemistry and recovery conditional |
| Formal fixture | imports/.../formal_verification/runs/run_c9e315ec-c470-4c95-b927-1bf1101fa23e/connected_consistent | Frozen a=100 mm fixture and finite-grid screen |
| Evidence preparation | research/phase11/v20261106_desktop_02 | 73-parameter register, failure/measurement protocols and censored estimator |
| Local orchestration | shc/, workflows/, scripts/, config/ | Durable cases, fixed solver adapters, resource gates, local Prefect; remote laptop not connected |
| Existing dashboard | connected_assessment/dashboard.html | Offline scenario controls and charts; preserve original and version updated status display |

Every staged and active MATLAB file/function/class declaration is indexed in MATLAB_FUNCTION_CLASS_INVENTORY.csv. STATIC_DEPENDENCY_CANDIDATES.csv is a lexical cross-reference, not a claim of complete dynamic MATLAB dispatch resolution. PROJECT_FILE_INVENTORY.csv records bytes and SHA256. Generated results/tests and duplicated original implementations are retained, not selected silently as canonical code.

Canonical calculations are the full signed tensor framework and its corrected_model dependencies. Legacy peak-only rupture/optimization and the old inference roadmap are not interchangeable with the volume-integrated formal fixture. The 18-phase run is a software execution record, not 18 phases of experimental calibration. Two Optimization Toolbox tests were excluded on this desktop and must remain disclosed.

## Input/output and dependency map
```mermaid
flowchart TD
 P[Provenance / units / formulation] --> F[LEFM matrix loading and aperture]
 P --> S[Concentric shell stress and liquid closure]
 F --> S
 S --> W[Volume Weibull hazard]
 W --> A[Activation / access gate: OPEN]
 A --> T[Finite supply / slit transport]
 F --> T
 P --> T
 T --> C[Conditional ROMP and viscosity]
 C --> B[Bonded area / mode fracture recovery: OPEN]
 S --> FE[ANSYS intact capsule verification]
 F --> K[ANSYS capsule-free crack verification]
 FE --> G[Actual crack/capsule/rupture geometry gate]
 K --> G
 G --> CFD[Fluent finite-reservoir release]
 CFD --> B
 B --> O[Calibrated optimization gate: CLOSED]
```

No evolving crack, calibrated cohesive interface, measured rupture opening, spatial thermal/shrinkage or durability model has been established. These are missing physical closures, not failed algebra. Baseline hashes are checked before and after new work. Initial source discovery is complete before new solver or model code is introduced.

Execution: `engineering_05ae65d5-83d9-479b-ac56-a64f2f11a249`. UTC: 2026-11-06T14:45:54.400077+00:00. Software: Python 3.12; current MATLAB and solver versions recorded by actual runs. Inputs: Preserved analytical-v1 and formal connected_consistent; conditional SI verification fixtures.
