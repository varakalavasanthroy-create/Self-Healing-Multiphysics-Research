# Defensible work completed
The existing architecture and governing equations remain preserved. Current-source portable regression passed 86/86; seven new MATLAB utility tests passed. Independent Python checks passed 23/23. Current MATLAB is 26.1.0.3346908 (R2026a) Update 5, not the historical R2025a installation. Two original optimizer tests remain excluded because the required toolbox functions are absent.

New isolated calculations: explicit-SI Re/Ca/We/Bo screening; a reference-volume release/delivery/retention/reaction ledger; a constant-slit viscous-front solution with finite-supply bound. They have input checks, reproducible fixtures and independent arithmetic checks. The ledger partitions unreleased, lost before delivery, lost after delivery, retained-unreacted and reacted reference volume. It does not infer bonded area or fracture recovery. If density/shrinkage changes, convert to a conserved mass/mole basis before using this volume ledger.

Actual MAPDL solves provide 9 capsule and 15 cracked-matrix outputs. Capsule pressure is also checked by an independently assembled nondimensional boundary system. Structural numerical metrics, limitations and comparison definitions are in ANSYS_STRUCTURAL_VALIDATION_REPORT.md. The new paper's rounded ANOVA arithmetic is independently reproduced without fitting target material properties.

No target parameter was invented; no catalyst was selected; no new calibration or physical validation was performed. The earlier workflow's18 software phases are preserved and are not relabelled as18 completed research acceptance gates.

Execution: `engineering_05ae65d5-83d9-479b-ac56-a64f2f11a249`. Created UTC: 2026-11-06T14:45:54.400077+00:00. Software: Python 3.12; current MATLAB and solver versions recorded by actual runs. Inputs: Preserved analytical-v1 and formal connected_consistent; conditional SI verification fixtures. Actual run timestamps/versions are in the linked execution JSON.
