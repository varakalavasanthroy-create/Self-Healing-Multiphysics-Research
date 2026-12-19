# Mesh/domain/quadrature study

Execution stage5_20261116_05;2026-11-16. Python3.12.14; NumPy2.5.4; native MAPDL2026R1 Build26.1 Academic Research. Inputs: criteria.json, per-export manifest.json, native decks and source SHA256. All reported fracture results are numerical, not experimental.

|Mode family|G reference N/m|Independent J mean N/m|Max reference error %|Domain spread %|Fine/middle change %|
|---|---:|---:|---:|---:|---:|
|I|45.8090332|45.899523|0.205957|0.011342|0.23592|
|II|45.8090332|45.8814614|0.170134|0.00899495|0.183715|
|III|70.4754357|70.5889573|0.190573|0.0082025|0.158472|
|I_II_III|162.093502|162.369942|0.192917|0.00237928|0.187509|

540 independent integrals were evaluated over twelve Stage4 native conditions: four loading families x three meshes x three physical q domains x sampled interior front hats x three Gaussian orders. See full INDEPENDENT_DOMAIN_J_RESULTS.csv and180 order4 comparisons in J_CONTOUR_AND_FRONT_DISTRIBUTIONS.csv. The central domain is not forced equal to native contour3/4/5; their comparison checks the same path-independent quantity, not membership identity.

Reference errors decrease from coarse to fine for all independent-J families. Finest-middle changes are small and accompanied by reference agreement, domain stability and separate quadrature tests; no asymptotic convergence rate is inferred. Maximum fine4-vs3 Gaussian change=1.0982267983905558e-08. Endpoints are excluded; each reported value is a front-hat average. Prescribed analytical displacement BCs mean reference and FE boundary construction are linked.

The additional plane-strain energy branch uses uniform radial spacing,40um depth,UZ constrained at every node and fixed outer displacements. It adds81 independent domain evaluations across three base meshes; its changed geometry/BCs are separately labelled and not merged into the Stage4 table. Energy-based agreement is reported separately.
