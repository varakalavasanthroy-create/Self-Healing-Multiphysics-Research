Execution: architecture_f_20261108_01. Generated: 2026-11-08T16:11:46.118241+00:00.

Software: MATLAB R2026a Update5; ANSYS2026R1; Python3.12.14 science /3.12.10 isolated coordinator. Exact versions, source hashes and input configurations are in LOCAL_COMPATIBILITY.json, COORDINATOR_REQUIREMENTS.lock.txt and each raw execution record. No experimental target calibration is claimed.

# Actual scientific comparison

Accepted case `d86b3792-d07e-4dfb-8d55-1c26e28f7706`. Prefect run `c055c01e-f951-4537-b264-e9c82036cf5a`. Raw source, deck, native RST, DPF tables, MATLAB outputs and source hashes are under `runs/d86b3792-d07e-4dfb-8d55-1c26e28f7706`. EXECUTED_SOURCE.zip freezes exact executed code even where later orchestration improvements occur.

Three authorized full texts were rechecked by content hash and exact-locator bundle before calculation. The literature provides mechanism/method/chemistry comparisons; it does not establish PMMA/DCPD target constants. The180um geometry is explicitly a synthetic verification case requested in the architecture correction, not falsely attributed to a paper.

- [MCDONALD2019: Tracking capsule activation and crack healing in a microcapsule-based self-healing polymer](https://doi.org/10.1038/s41598-019-54242-7). System: UF shell; EPON862/EPA resin/solvent core; EPON828/DETA matrix. Target applicability: DIFFERENT_SYSTEM; Mechanism and measurement-method comparator; not PMMA/DCPD calibration. License: CC BY 4.0
- [STAJCIC2025: Poly(Methyl Methacrylate)-Based Core-Shell Electrospun Fibers: Structural and Morphological Analysis](https://doi.org/10.3390/coatings15060727). System: PMMA shell containing Grubbs G1; DMF:DCPD 90:10 core; electrospun fibres. Target applicability: DIFFERENT_SYSTEM; PMMA/DCPD chemistry/morphology precedent; fibre/solvent/catalyst placement differ; no target capsule property transfer. License: CC BY 4.0
- [MADBOULY2025: Influence of Grubbs Catalyst Concentration on the Rheokinetics, Mechanical, and Thermomechanical Properties of Dicyclopentadiene-Based Networks](https://doi.org/10.1021/acsomega.5c09864). System: DCPD with second-generation Grubbs catalyst; bulk cure/rheometry. Target applicability: DIFFERENT_SYSTEM; Rheokinetics method comparator; no approved target formulation and no steady-flow viscosity equivalence. License: CC BY-NC-ND 4.0; retained unmodified

Usable extraction/reproduction examples: McDonald's CT-measured mean capsule diameter155um has reportedSD61um for a UF/resin-solvent system, not a target mean confidence interval. Stajcic's preparation90:10 DMF:DCPD gives DMF fraction90/(90+10)=.90 for fibres, not spherical capsules. Madbouly's operational crossover19.7min*60=1182s is specific to55degC,1rad/s and0.04wt% second-generation Grubbs; it is not the target gel time or approved formulation. Exact quote/section/figure locators are retained in the original accepted_evidence.json. All target transfers remain NOT_APPROVED.

## Derivation and numerical fixture

For a spherical outer capsule, Vf=(pi*D^3/6)/L^3, hence L=D*(pi/(6Vf))^(1/3). Ri=D/2-t. Vcore=4pi*Ri^3/3. Vshell=4pi*(Ro^3-Ri^3)/3, evaluated by a stable polynomial for thin walls. D180um,t1.8um,Vf.1 →L312.5638247206827um.

All three mesh regions intentionally share E3.4GPa,nu.35. The core is a fictitious solid ONLY in this homogeneous limit, never a physical liquid shear modulus. Affine boundary displacements u=(epsilon*x,-nu*epsilon*y,-nu*epsilon*z), epsilon1e-4, give uniform uniaxial stress340000Pa, reaction0.0332166891382N and total strain energy5.1911677e-10J. MATLAB uses the full tensor law; Python scalar balances and actual native solver outputs are independent checks. This is kinematic affine displacement, not heterogeneous periodic homogenization.

| Mesh | Nodes | Elements | Sphere-volume error | Stress relative error | Energy relative error | Passed |
|---|---|---|---|---|---|---|
| 0 | 4247 | 23808 | 1.872036% | 4.95e-14 | 2.33e-09 | True |
| 1 | 10393 | 58752 | 0.840173% | 8.29e-14 | 1.54e-09 | True |
| 2 | 21533 | 122880 | 0.474227% | 2e-13 | 1.35e-10 | True |


Six new MATLAB tests passed. Actual original MATLAB suites are separately recorded in MATLAB_REGRESSION_REPORT.json, rather than reusing historical53/53 or16/16 claims. The comparison passes its predeclared2e-6 relative elastic error budget and finest sphere-volume error<=.5%, with monotonically reduced geometric error. GCI/observed order is not identifiable for the exact affine patch; the three shell and angular refinements do not justify fabricating a scalar asymptotic order.

Native solver aspect-ratio warnings are retained. Thin-shell tetrahedra are not production-qualified for nonlinear fracture or local stress gradients merely because the homogeneous patch passes. Actual faceted volume fraction at the finest grid is0.09952577297 rather than exactly.1; the ideal analytic cell geometry is exact.

First attempt failed before ANSYS because MATLAB test names lacked the test prefix. The next native coarse solve succeeded but APDL array printing repeated rows; only its owned postprocessor tree was stopped. Raw RST/logs and the oversizedCSV remain preserved. Explicit recovery verified identical pre-SOLVE deck, mesh and material input, re-extracted that actual RST through in-processDPF without rerunning it, and solved the two remaining meshes. Completed MATLAB output was also reused by matching source/configuration hashes. These events are not hidden successful first attempts.

![Actual geometry](figures/actual_geometry.png)

![Actual mesh](figures/actual_mesh.png)

![Actual stress](figures/actual_stress.png)

![Actual mesh study](figures/mesh_study.png)

These are scientific renders of actual saved mesh/solver tables, not fabricated Workbench screenshots. This proof establishes numerical verification of the specified homogeneous limit. Heterogeneous PMMA/liquid-DCPD constitutive/interface calibration and RVE representativity remain UNVERIFIED. Crack-triggered rupture, CFD release, cure and healed fracture resistance remain BLOCKED.
