# Version history
The imported archive, active analytical-v1 equations and historical verification evidence are unchanged. This engineering package is a separate versioned layer.

1. Discovery inventory/registers and checksum baseline created before new calculation/solver code.
2. Existing generator copied byte-for-byte; first actual capsule solve exposed MAPDL %C header truncation. v2 segments headers only; equations, loading and mesh are unchanged.
3. v3 appends exterior rings while preserving the20b inner mesh, separating domain-size from local discretization effects. Independent positive-orientation and fixed-node/connectivity tests precede execution. Earlier solver outputs remain retained.
4. Explicit coordinate permutation and 3xN analytical displacement shape are used in the new comparer. Base-MATLAB cell conversion replaces an unavailable helper; original model code is untouched.
5. New SI/regime/ledger/slit verification utilities and transfer-contract checks added in this package. No new dependency was installed.
6. Actual pure/mixed/extent structural outputs and failed preparation/comparison logs retained. Current-source regression rerun after the final MATLAB comparer change.
7. Versioned dashboard copy adds current statuses while clearly marking the inherited1mm scenario panels as historical. The100mm formal fixture remains separately linked.

Initial discovery described thermal modelling too broadly as absent. Inspection confirms an existing optional lumped exotherm/heat-loss ODE and Arrhenius fixture. Spatial heat transfer, target thermal calibration and shrinkage remain unresolved; registers are corrected accordingly. No equation change was needed.

Execution: `engineering_05ae65d5-83d9-479b-ac56-a64f2f11a249`. Created UTC: 2026-11-06T14:45:54.400077+00:00. Software: Python 3.12; current MATLAB and solver versions recorded by actual runs. Inputs: Preserved analytical-v1 and formal connected_consistent; conditional SI verification fixtures. Actual run timestamps/versions are in the linked execution JSON.
