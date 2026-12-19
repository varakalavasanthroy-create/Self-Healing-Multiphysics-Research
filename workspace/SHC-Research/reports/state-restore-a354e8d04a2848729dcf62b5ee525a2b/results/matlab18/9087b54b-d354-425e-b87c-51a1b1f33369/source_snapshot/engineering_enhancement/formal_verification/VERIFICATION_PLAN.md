# Formal verification and conditional design-screen protocol

Protocol recorded 6 November 2026 before interpreting design results. Objective: a reproducible analytical model that can be calibrated; target experimental validation is a later evidence gate. This phase freezes model form rather than adding governing equations.

## Acceptance and scope

1. Rerun all existing 53 framework and 16 independently authored mechanics tests. Accept only no failed/incomplete tests. Archive actual TestResult objects and JSON/CSV records. The independent suite uses displacement differentiation, circular J integration, hydrostatic elimination, physical volume integration and invariant checks rather than copied expected expressions.
2. Rerun the four connected access scenarios. Require finite volume conservation, correct intact/closed zero-flow controls, scale-correct Weibull inversion, exact first-order chemistry and bounded candidate bonded-area recovery.
3. Recompute scalar results in an independent Python implementation: load/force, applied/critical G, shell geometry, Pf, formal load quantile, capillary neck flux, exact tapered-slit resistance integral, first-order conversion, network history, gel event, and candidate recovery. Frozen tolerances are in `independent_checks.py`; arrival uses 1e-4 relative, area/recovery 5e-5 and chemistry 1e-6 with explicit small-value absolute tolerances. Never relax tolerances to obtain a pass.
4. Check mass/length/time/amount/temperature exponents for implemented formula groups. A dimensional pass is necessary but does not identify a constitutive law or prove unit correctness of a paper's printed constant.
5. Three quadrature levels [2,6,12], [4,10,20], [6,14,28] per design geometry. Require finest-versus-middle relative volume-hazard difference below 0.5%. This is a refinement indicator, not a rigorous error bound. Surface peak sampling remains explicitly sampled; no proof of global maximum is claimed.
6. Recompute every candidate's volume fraction, expected supply, strength endpoints, capacity and Pareto membership independently. This is exhaustive over the declared grid, not a continuous-global optimization claim.

“Every numerical calculation” is scoped to the active connected assessment, new design rows and the existing test-suite contracts. It is not a claim to certify every calculation in every historic archive or every paper. The full tensor solver has separate independently constructed MATLAB checks; the Python audit does not present a scalar recomputation as independent tensor verification.

## Design definition and fixed inputs

- D: 30, 40.28, 50, 60 um. t: 1, 2.38, 4 um. n: 2e11, 1e12, 2e12 per m3. Nominal geometry is explicitly included.
- Feasible geometry requires positive inner radius and capsule volume fraction <=0.10. Bounds are declared screening envelopes, not measured manufacturing feasibility or structural-integrity limits.
- Hold matrix E/nu/KIc, applied KI=0.4213 MPa sqrt(m), physical capsule position r=201.4 um, crack profile and Weibull reference volume fixed. Applying the same strength-volume reference is essential when diameter changes.
- Formal specimen fixture: a=100 mm, Y=1, gross area=10 mm2; the 5 mm transport endpoint is 5% of half-crack length. The former a=1 mm load illustration cannot be interpreted as the same physical specimen as a 5 mm behind-tip domain. At ell/a=.05, the exact infinite-central-crack aperture differs from the leading LEFM expression by about 1.26%; this model-form approximation is separate from quadrature error. Neither a gross-area conversion nor Y=1 specifies a validated finite specimen.
- Weibull m=4. Evaluate sigma0=40/120/400 MPa as assumed strength scenarios. Published PMMA yield stress is not substituted for these fracture statistics.
- Compute expected available volume per crack area in an ideal core-breach band: n*(2Ri)*Vcore*Pf. This combines encounter geometry and hazard once. It is not measured delivery or a solved stochastic crack path.
- Pareto objectives: maximize supply at the sigma0=400 MPa endpoint; minimize capsule volume fraction. Report nominal and endpoint responses separately. This is an envelope-conditional endpoint objective, not robustness over every unmeasured parameter.
- Actual usable supply equals this opportunity times an access/release factor in [0,1]. Because access is not characterized, its unconditional lower bound is zero. No robust-positive-healing claim is allowed.
- Do not optimize catalyst formulation or material recovery coefficients while those inputs are OPEN. No ANSYS execution.

## Findings to retain in the audit

The legacy `designObjective.m` computes a peak-stress Weibull approximation using a size-adjusted strength. That is consistent with a uniformly stressed shell approximation, not the volume-integrated nonuniform hazard. The legacy design configuration also has `crackTipDistance = capsuleDistanceOverD * diameter`: holding that ratio fixed moves the capsule while changing its diameter. The new screen deliberately fixes the physical position and integrates the field. These approaches optimize different objectives; their optima must not be presented interchangeably.

The legacy objective's volume penalty and cap do not prove processing survival or matrix strength. Neither the new 10% envelope nor a Pareto rank certifies those properties. A thin-shell boundary optimum calls for a measured processing-survival constraint before selecting a manufacturing design.

## Literature and calibration gate

Use the current [parameter register](../connected_assessment/PARAMETER_REGISTER.csv), [source audit](../connected_assessment/SCIENTIFIC_AUDIT.md), [full paper applicability matrix](../PAPER_REVIEW_MATRIX.csv) and [independent mechanics audit](../priority_validation/audit/INDEPENDENT_MECHANICS_AUDIT.md). Peng's uploaded PMMA/n-octadecane extraction was directly rechecked; it supports provisional elasticity/geometry, not DCPD-loaded shell failure statistics. The web recheck confirmed Shell's reference viscosity at its stated temperature. Publisher/PMC access restrictions prevented a new full-text re-review of some chemistry articles; earlier evidence is retained with its original scope. No new target material constant is adopted in this phase.

## External calculations that remain necessary

| Question | Analytical calculation now | Evidence needed for target prediction |
|---|---|---|
| I/II/III fields and energy partition | Yes under small-strain LEFM | Specimen load/geometry, rate and material properties |
| Local capsule stress and hazard | Yes for intact concentric linear interfaces | Target strength/reference-volume statistics and interface integrity |
| Crack path, shell rupture versus debond, opening neck | Not established by initiation criteria | Resolved fracture/contact modelling (ANSYS or another suitable solver) plus rupture observations |
| Filling of a prescribed connected gap | Yes with finite supply and declared venting | Actual aperture/contact, wetting, retained liquid and neck |
| Spatial reaction, evolving contact, fluid-structure interaction | Not solved by static homogeneous slit model | Resolved transport/FSI if these effects materially control observations |
| ROMP and gelation | Parametric prediction and exact mathematical fixtures | Selected grade/catalyst, activity, DSC/FTIR, rheometry and held-out temperature histories |
| Mode I/II/III recovery | Candidate area/cohesive-energy closures | Target virgin/healed mode-specific fracture and adhesion versus cure |
| Design recommendation | Conditional finite-grid candidates | Processing survival, matrix-property penalties and verified access/chemistry constraints |

ANSYS is a possible numerical tool, not an experimental truth source and not the only solver that can resolve these problems. It remains deferred by the user. No new experiment, target calibration or independent human review is claimed.
