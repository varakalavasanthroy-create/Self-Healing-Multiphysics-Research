Execution evidence_workflow_20261108_01; 2026-11-08 (Asia/Calcutta). Runtime versions: SOFTWARE_VERSIONS.json; MATLAB26.1.0.3346908/R2026aUpdate5; ANSYS2026R1. Inputs: accepted_evidence.json and fixed uncalibrated intact-capsule working points.

# Cited scientific comparison

The evidence-first initial benchmark answers a limited question: does the preserved concentric intact-capsule elasticity/volume-closure model agree with an equivalent finite-domain elastic discretization? It does within the declared numerical tolerances. It does not establish physical capsule activation or healing.

[McDonald etal.(2019)](https://doi.org/10.1038/s41598-019-54242-7) demonstrates an activation-observation strategy in UF/resin-solvent capsules, with geometry located in Methods/Materials (BioCpassage22, offset19762). [Stajcic etal.(2025)](https://doi.org/10.3390/coatings15060727), PDFp3§2.1, documents PMMA-shell fibres and a diluted DMF/DCPD core, not spherical neat-DCPD capsules. [Madbouly etal.(2025)](https://doi.org/10.1021/acsomega.5c09864), XMLfig1, reports formulation-specific rheokinetic crossover. These support mechanism/measurement comparisons; none calibrates the target shell/interface/fluid/catalyst system. Original source files, exact excerpts and provenance are in sources/accepted_evidence.json.

Geometry equations Ri=Ro-t and spherical core/shell volumes are independently derived, not recovered from a source whose equations were lost. The existing intact elasticity kernel is exercised with historical uncalibrated values. No target property/catalyst is silently adopted.

## Actual numerical evidence

Case `efff5620-6ca7-4e6a-899a-8c7d7d7391d8` ran MATLAB first and then three sequential structural meshes. Finest matched-query displacement error0.00257168%, shell tensor error0.00979434% and pressure error0.00161688%. Middle/fine pressure, stressRMS and displacementRMS changes are0.00483323%,0.00325246% and0.0269538%. Python independently derived the hydrostatic pressure and recomputed norm reductions. These discrete RMS indicators are not volume-weighted global error bounds or an asymptotic order estimate.

![Actual ANSYS axisymmetric mesh](figures/actual_ansys_mesh.png)

The plotted mesh is generated from actual solver input nodes/elements. It shows a quarter-section axisymmetric elastic fixture and a capsule-region zoom; it is not a3D fracture or rupture result.

![Analytical versus FE convergence](figures/analytical_ansys_convergence.png)

The pressure is −7.317MPa gauge. Its physical admissibility needs absolute-pressure/cavitation characterization; numerical agreement does not supply that evidence. No explicit crack, rupture criterion, cohesive interface law, Fluent release, ROMP cure or healed fracture experiment ran in this acceptance test.

Classification: VERIFIED NUMERICALLY; CONSISTENT WITH ANALYTICAL MODEL; physical validation INSUFFICIENT EVIDENCE. Uncertainties remain conditional and unquantified where measurements are absent. The next physical experiment must observe crack/capsule activation and competing debonding/penetration, with paired shell geometry/strength data; downstream CFD and healing recovery remain separately gated.
