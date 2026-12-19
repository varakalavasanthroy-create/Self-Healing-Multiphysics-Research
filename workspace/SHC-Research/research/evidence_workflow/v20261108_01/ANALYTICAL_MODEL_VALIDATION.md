Execution: `evidence_workflow_20261108_01`. Date: 2026-11-08 (Asia/Calcutta). Runtime: Python3.12; MATLAB/ANSYS exact versions in actual run records. Input configuration: source-verified papers, conditional intact-capsule working points, private existing Prefect/n8n/Ollama.

# Analytical baseline and like-for-like numerical comparison

Accepted case: `efff5620-6ca7-4e6a-899a-8c7d7d7391d8`. Prefect flow run: `87baf29c-ac90-4d7a-bc12-c1d8bca8b566`. Raw evidence: runs/<case>/analytical, mesh_0, mesh_1, mesh_2 and comparison. Exact executed new-layer source is preserved in ACCEPTED_EXECUTED_SOURCE.zip; its manifest matches the run's input hashes. Subsequent database guards did not change any mathematical equation.

The MATLAB baseline reused the existing threeRegionCapsule/ProjectConfig architecture. It checked zero-load response, tensor/displacement linearity, finite fields, volume additivity, interface traction/displacement and liquid volume closure, invalid query region and zero wall thickness. Interactive development used the existing MATLAB MCP check_matlab_code tool; only informational stale-suppression messages remained. Unattended numerical execution used real MATLAB batch under Prefect.

Three real MAPDL2026R1 native batch solves and PyDPF in-process extraction were completed. They are intact, bonded, axisymmetric single-inclusion elastic cells, not explicit cracks, multicapsule periodic RVEs, damage/fracture, Fluent or laboratory tests. The finite domain is40Ro; current mesh sweep does not establish a fresh domain-size convergence sweep (historical80Ro comparison remains separate).

| Observable | Finest-mesh analytical disagreement | Predeclared limit |
|---|---:|---:|
| Displacement relative L2 at matched queries |0.00257168%|1%|
| Shell tensor relative RMS at matched centroids |0.00979434%|2%|
| Static core gauge pressure |0.00161688%|0.5%|

Middle-to-fine changes: pressure0.00483323%; discrete stressRMS0.00325246%; discrete displacementRMS0.0269538%, all below2%. These are unweighted discrete metrics on changing query sets, not volume-integrated global norms or a proven asymptotic error estimate. No Richardson order is asserted. Peak nodal stress is not used as a rupture threshold.

Independent Python verification derived a scaled3x3 hydrostatic radial-elastic system from displacement/traction/core-volume compatibility and reproduced MATLAB core pressure with1.27e-16 relative disagreement. It independently recomputed FE/analytical field errors and mesh metrics; report: verification/reports/<case>_independent_v1.json. Five limiting-case radial checks passed. All355 original baseline files remained unchanged.

## Material and physical limitations

All numerical working points remain ASSUMED conditional verification inputs, including the historical geometry pairing and core bulk modulus. Literature facts are context/measurement-method evidence, not silently adopted target inputs. No measured target uncertainty distribution exists, so no posterior, calibrated Monte Carlo interval or confidence interval is fabricated. Existing sensitivity/UQ utilities remain available behind their evidence gates; their historical OAT elasticities are not Sobol indices.

The core gauge pressure is −7.31732775MPa. Without initial absolute pressure and a justified cavitation/tensile-liquid law, physical attainability is unestablished. The mathematical solution's agreement cannot validate the liquid state. This is a material physical limitation even though all numerical gates passed.

Numerical classification: VERIFIED NUMERICALLY and CONSISTENT WITH ANALYTICAL MODEL. Physical classification: INSUFFICIENT EVIDENCE. Crack-triggered activation, shell failure statistics, debonding/penetration competition, released-fluid geometry, kinetics and fracture recovery are not established.

The first attempt `eb648c1e-d557-4303-881c-09fc144ed53a` failed in the new MATLAB wrapper's table-constructor naming, before any ANSYS solve. It remains preserved. The wrapper was corrected; no existing equation was tuned.
