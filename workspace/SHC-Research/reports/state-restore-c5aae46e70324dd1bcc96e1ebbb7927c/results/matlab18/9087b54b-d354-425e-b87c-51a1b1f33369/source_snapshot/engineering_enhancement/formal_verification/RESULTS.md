# Formal verification and finite-grid design screen

Run: `run_c9e315ec-c470-4c95-b927-1bf1101fa23e`. MATLAB 25.1.0.2973910 (R2025a) Update 1. Target calibration OPEN.

Framework tests: 53/53; independent mechanics: 16/16; connected access groups: 4; independent scalar/history/dimension/design assertions: 1350 passed.

## Consistent specimen fixture

Formal connected result folder: `connected_consistent`. Assumed half-crack 100 mm, Y=1, area=10 mm2. Remote stress 0.751651 MPa; force 7.51651 N. Applied KI and local shell fields are unchanged. The formal Pf=50% matrix-stress quantile is 5.91223 MPa, above matrix initiation at 0.981268 MPa; it remains an inadmissible fixed-crack extrapolation.

The earlier 1 mm half-crack illustration is preserved but cannot represent the same specimen as the 5 mm transport domain. The current formal fixture keeps the endpoint within 5% of half-crack length. This changes the illustrative force mapping; it does not establish experimental specimen geometry.

## Design-screen result

Evaluated 27 feasible candidates across 12 geometries. Pareto candidates: 5. Maximum finest-versus-middle hazard refinement difference: 0.00376888% (acceptance 0.5%).

| Parameter | Largest supply at sigma0=400 MPa endpoint |
|---|---:|
| Diameter | 50 um |
| Thickness | 4 um |
| Number density | 1e+12 /m3 |
| Capsule volume fraction | 6.54498% |
| Nominal Pf | 0.000429207 |
| Nominal volume-capacity ratio | 4.13623e-05 |
| Strong-shell endpoint capacity ratio | 3.35106e-07 |

The ratio compares ideal expected available liquid volume per crack area with mean gap. It is a supply-opportunity metric, not area coverage or recovered toughness. Unknown access/release in [0,1] makes the unconditional lower supply bound zero.

This is a finite-grid optimum at fixed m=4 and assigned strength endpoints, not a global or experimentally calibrated optimum. Processing survival, matrix integrity, wetting/neck evolution and chemistry constraints are not characterized; the candidate is not a manufacturing recommendation.

## Local sensitivity

Separate 20-input OAT with +/-5% perturbations. Largest absolute local elasticities of assumed rupture probability:

| Input | Local Pf elasticity |
|---|---:|
| weibullM | -6.67865 |
| sigma0 | -4.0484 |
| shellE | 2.64221 |
| radius | 2.36855 |
| KI | 2.34871 |
| distance | -2.0091 |

These are local assumed-input derivatives, not posterior uncertainty, Sobol indices or universal rankings. Synthetic cure and assigned bonded fraction remain separately labelled in the raw sensitivity report.

## Audit conclusions

1. Mathematical/implementation verification passed within the stated tests and assumptions. No experimental validation is inferred.
2. Existing peak-based optimizer and new volume-hazard fixed-position screen solve different approximation/design problems. Use the new screen for the declared volumetric-hazard comparison.
3. Every currently reported connected history sample and every design-row scalar consistency relation were checked where an independent closed form exists. Tensor-field mathematics is covered separately by the independent mechanics suite.
4. Target shell Weibull statistics, retained hydraulic access, ROMP activity/kinetics and mode-dependent adhesion/fracture remain calibration gaps. No new catalyst formulation is assumed.
5. ANSYS remains deferred. Crack-path/neck/contact or spatial FSI may require resolved numerical models; target healing claims require matching experimental evidence.

See VERIFICATION_PLAN.md, raw test records, independent_scalar_checks.json and finite_grid_pareto.csv.
