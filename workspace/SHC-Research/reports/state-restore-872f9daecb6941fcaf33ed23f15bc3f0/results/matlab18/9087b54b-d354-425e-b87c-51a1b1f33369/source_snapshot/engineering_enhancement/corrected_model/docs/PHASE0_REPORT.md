# Phase 0 - Evidence, Configuration and Reproducibility

Generated 2026-11-06 13:38:15 UTC by the Self-Healing Microcapsule digital twin.

## Status

GREEN - Evidence base assembled, tier discipline enforced, units validated, run reproducible. Six parameters remain tier F and can only ever enter the model as sensitivity bands.

## Reproducibility metadata

MATLAB 2026a on PCWIN64. Seed 20260918, generator twister. Configuration CFG-2d66d5f63d424f45b694decef738e355270b475e217e05ab1d49063f82ff0af1. Monte Carlo N = 20000. Simulink present: false.

## Literature evidence database

| id | source | supplies | doesNotSupply |
|---|---|---|---|
| EV-A01 | White et al. 2001, Nature 409:794 | Autonomic healing concept, DCPD/Grubbs system, healing efficiency definition | NO shell mechanical properties, NO rupture criterion |
| EV-A02 | Brown, Sottos, White 2002/2004/2005 | Epoxy E = 3.40 GPa, K_Ic = 0.55 MPa*sqrt(m), TDCB protocol, UF capsule fabrication | NO shell modulus, NO shell strength, NO flow equation |
| EV-A03 | Rule, Sottos, White 2007 | Delivery relation and crack aperture 26 um at 5 mm used to calibrate w(x) = k*sqrt(x) | NO fluid viscosity, NO contact angle; PDF has systematic mu-to-m OCR corruption |
| EV-A04 | Jin et al. 2014 | Dual-capsule epoxy/amine system, thermally stable autonomic healing | Dual capsule diameter values conflict between pages; retained verbatim, unresolved |
| EV-B01 | Peng et al. 2020 | PMMA shell modulus 3.12 +/- 0.32 GPa by nanoindentation | NO shell tensile strength, NO Weibull modulus |
| EV-B05 | Peng et al. 2020 SEM cross-section | Shell thickness 2.38 um, single measurement | N = 1; DG-15 no standard deviation, no population statistics |
| EV-E03 | Peng et al. 2020 size distribution | Mean capsule outer diameter 40.28 um with standard deviation | Distribution SHAPE not reported; lognormal is an assumption (A-07) |
| EV-C01 | Zhou et al. 2024 | Epoxy matrix modulus range 3.35 - 4.2 GPa | Different epoxy formulation; used only as an uncertainty interval |
| EV-C02 | Alsheghri and Abu Al-Rub 2016 | Cohesive zone damage-healing model structure Dbar = D(1-h) | Does not simulate a microcapsule; no healing-agent flow |
| EV-C03 | Hanna and Elamin 2023; Agwai et al.; Rodriguez-Tembleque 2022; Lu et al. 2022 | XFEM, CZM, peridynamics and Rx-FEM comparison for crack propagation | ZERO of these simulate an actual microcapsule; ZERO model healing-agent flow |
| DG-01 | DATA GAP | NOT AVAILABLE - PMMA microcapsule shell tensile strength | Blocks any deterministic rupture prediction; sensitivity band only |
| DG-02 | DATA GAP | NOT AVAILABLE - shell Weibull modulus | Decisive unknown: rupture probability is flaw-controlled, so m dominates |
| DG-12 | DATA GAP | NOT AVAILABLE - DCPD surface tension, no primary source anywhere | Secondary compilations state estimated 30-35 mN/m without citation; quarantined |
| DG-13 | DATA GAP | NOT AVAILABLE - DCPD contact angle on cured epoxy | Static value must not be substituted for the advancing angle; hysteresis is 10-40 deg |
| DG-14 | DATA GAP | NOT AVAILABLE - pure DCPD viscosity | Published measurements are of binary mixtures; pure-component endpoints not retrieved |
| DG-15 | DATA GAP | NOT AVAILABLE - shell thickness population statistics | Single SEM measurement; thickness CV is a user-supplied sensitivity input |

## Parameter evidence table

| name | value | unit | tier | usable | status | uncertainty | source |
|---|---|---|---|---|---|---|---|
| matrixE | 3.4e+09 | Pa | A | true | ACTIVE | +/- 0.1 GPa | Brown 2004 Table I, EPON 828/DETA |
| matrixNu | 0.35 | - | E | false | ACTIVE | 0.33 - 0.37 | Adopted modelling assumption for cured epoxy |
| matrixKIc | 550000 | Pa*sqrt(m) | A | true | ACTIVE | +/- 0.04e6 | Brown 2004 TDCB virgin fracture toughness |
| matrixRho | 1150 | kg/m^3 | D | false | ACTIVE | 1100 - 1200 | Generic cured epoxy literature range |
| shellE | 3.12e+09 | Pa | B | true | ACTIVE | +/- 0.32 GPa | Peng 2020 EV-B01 PMMA microcapsule shell nanoindentation |
| shellNu | 0.37 | - | E | false | ACTIVE | 0.33 - 0.40 | Adopted for PMMA, DG-08 unmeasured |
| capsuleDiameter | 4.028e-05 | m | B | true | ACTIVE | sd in EV-E03 | Peng 2020 EV-E03 mean outer diameter |
| shellThickness | 2.38e-06 | m | B | true | ACTIVE | DG-15 N=1, sd unknown | Peng 2020 EV-B05 SEM cross-section, single measurement |
| coreBulkModulus | 1.5e+09 | Pa | D | false | ACTIVE | 1.0 - 2.2 GPa | Organic liquid bulk modulus range, DCPD not measured |
| crackApertureScale | 0.000367695 | m^0.5 | C | true | ACTIVE | geometry-dependent | Derived from Rule 2007 aperture 26 um at 5 mm, w = k*sqrt(x) |
| shellSigma0 | NOT AVAILABLE | Pa | F | false | SENSITIVITY | [40, 400] MPa | DG-01 NO SOURCE: PMMA microcapsule shell strength unmeasured |
| shellWeibullM | NOT AVAILABLE | - | F | false | SENSITIVITY | [1.5, 8.0] | DG-02 NO SOURCE: shell flaw-population modulus unmeasured |
| fluidViscosity | NOT AVAILABLE | Pa*s | F | false | SENSITIVITY | [3, 15] mPa*s | DG-14 Touazi 2018/2020 measure BINARY MIXTURES, not pure DCPD |
| fluidSurfaceTension | NOT AVAILABLE | N/m | F | false | SENSITIVITY | [30, 35] mN/m | DG-12 NO PRIMARY SOURCE; secondary compilation says estimated, uncited |
| fluidContactAngle | NOT AVAILABLE | deg | F | false | SENSITIVITY | [10, 30] deg | DG-13 NO PRIMARY SOURCE for DCPD on cured epoxy |
| correlationDt | NOT AVAILABLE | - | F | false | SENSITIVITY | [0.0, 0.9] | USER INPUT sensitivity variable, never calibrated |
| gelTime | 4931 | s | D | false | ACTIVE | chemistry-dependent | Grubbs-ROMP DCPD gel time, analogous system |
| numberDensity | 1e+12 | 1/m^3 | E | false | ACTIVE | design variable | Design variable swept in Phase 10, not a measurement |

## Supervisor idea register

| id | idea | source | phase | implementation | status |
|---|---|---|---|---|---|
| PR-01 | Six-tier evidence classification A-F; every parameter carries a tier; absent values flagged, never invented | Research discipline record | P0 | parameterEvidenceTable, parseEvidenceTier, validateEvidenceTable | IMPLEMENTED |
| PR-02 | Absolute chemistry separation: DCPD and TETA properties are never averaged or merged | Research discipline record | P1 | fluidPropertyStatus keeps separate DCPD and TETA records | IMPLEMENTED |
| PR-03 | Material-system boundary enforcement: UF-shell/DCPD/Grubbs data must not merge with PMMA-shell/TETA data | Research discipline record | P1 | Each property record carries its own system field and source | IMPLEMENTED |
| PR-04 | Anti-hallucination: unresolved discrepancies retained verbatim, no authoritative value assigned | Research discipline record | P0 | Tier-F parameters carry NaN plus an admissible interval | IMPLEMENTED |
| PR-05 | Structured sequential phases with explicit go/no-go gates between them | Research discipline record | P9 | runAllPhases dependency checks, goGate, finalGoGate | IMPLEMENTED |
| PR-06 | Code versus documentation separation: documentation claims must be verified against actual source | V2.0 forensic audit | P9 | legacyPhysicsScanner scans source, not documentation | IMPLEMENTED |
| PR-07 | Primary brittle rupture criterion is MAXIMUM PRINCIPAL TENSILE STRESS, not von Mises | Phase 5 decision | P5 | principalStressFailure; von Mises reported as diagnostic only | IMPLEMENTED |
| PR-08 | Exact three-region elasticity: no chi interpolation, no G_eff, no cavity/far-field blending | Phase 4 correction | P4 | solveThreeRegionDeviatoric and solveThreeRegionHydrostatic solve the exact field | IMPLEMENTED |
| PR-09 | Distributed lubrication resistance integral(dx/w^3); w(L)^2 as whole resistance is obsolete | Phase 6 correction | P6 | TransportModel marches in L with the exact distributed resistance | IMPLEMENTED |
| PR-10 | Corrected plane-strain crack-tip deviator Szz = -0.200p at nu = 0.35; Szz = -0.100p is obsolete | Phase 3 correction | P3 | crackTipStressState with sigma_zz = 2*nu*p; regression test asserts -0.200p | IMPLEMENTED |
| PR-11 | Transport EXTENT is reservoir-limited and RATE is capillary-driven/viscous-resisted; gelation-limited is obsolete | Phase 6 correction | P6 | dimensionlessGroups reports Da << 1 and the reservoir cutoff fires | IMPLEMENTED |
| PR-12 | Weibull size effect on sigma0 with sigma0(V) = sigma0_ref*(Vref/V)^(1/m) | Phase 5 decision | P5 | weibullSizeEffect | IMPLEMENTED |
| PR-13 | Capsule diameter and shell thickness are NOT independent; correlation is explicit and user-supplied | Phase 7 decision | P7 | CapsulePopulation with corrLevel, never called calibrated | IMPLEMENTED |
| PR-14 | ANSYS is an INDEPENDENT numerical model; MATLAB stresses must never be imported and displayed as ANSYS results | Phase 9 decision | P9 | ansysInterface exports geometry/material/load only, imports results only | IMPLEMENTED |
| PR-15 | Computational status and experimental status are reported separately; a simulation is never called an experiment | Phase 9 decision | P9 | finalGoGate returns separate computational and experimental verdicts | IMPLEMENTED |
| PR-16 | Analytical model development was initially on hold pending literature closure, then released to proceed | Module 03 closure | P0 | Phased MATLAB workflow is active; the hold is superseded | RESOLVED - CONFLICT |
| PR-17 | V2.0 central traction module carried a 3x amplitude error from vacuous cancelling arithmetic | V2.0 forensic audit | P5 | outerSurfaceTraction rebuilt from the three-region field; regression asserts the amplitude | REPAIRED |
| PR-18 | V2.0 safety-check module was fully implemented but never called | V2.0 forensic audit | P0 | validateConfig and the guards are invoked from ProjectConfig and every phase entry | REPAIRED |
| PR-19 | V2.0 Monte Carlo bypassed the validated encounter and transport modules, reusing one proxy scalar for three distinct stages | V2.0 forensic audit | P7 | monteCarloHealingChain calls encounterProbability, ruptureProbability and TransportModel directly | REPAIRED |
| PR-20 | Patent strategy: RL+FEA simulation-driven optimisation method, and a dispersion manufacturing process | Project charter | P10 | Phase 10 design framework produces the optimisation record; RL is out of scope until data exist | DEFERRED |
| PR-21 | Machine learning must not be performed before sufficient data exist | Prompt section 32 | P10 | designOptimization uses grid/fmincon/gamultiobj only; no surrogate is fitted to synthetic data | IMPLEMENTED |
| PR-22 | Distinguish VERIFICATION, CALIBRATION, VALIDATION and PREDICTION; never conflate them | Prompt section 55 | P9 | goGate labels every comparison with its category | IMPLEMENTED |

## Assumption register

| id | assumption | phase | justification | impact | tested |
|---|---|---|---|---|---|
| A-01 | Capsule is a perfect concentric sphere with a uniform shell | P2 | SEM images show near-spherical capsules; eccentricity unmeasured (DG-15) | Eccentricity concentrates shell stress; a thin spot lowers rupture load | Sensitivity to shell thickness swept in Phase 10 design maps |
| A-02 | Core behaves as an inviscid liquid carrying hydrostatic pressure only | P4 | Healing agent is a low-viscosity liquid at the loading rate of interest | A liquid core cannot carry deviatoric traction, softening the shell response | verifyThreeRegionLimits compares liquid-core and elastic-core solutions |
| A-03 | Matrix is linear elastic and isotropic up to capsule rupture | P3 | Epoxy is brittle; the crack-tip plastic zone is small relative to D | Plasticity would blunt the tip and lower the traction reaching the capsule | finiteFieldValidity reports the ratio of plastic zone size to capsule radius |
| A-04 | Mode-I loading only; mixed-mode crack-capsule interaction is out of scope | P3 | TDCB and the intended validation experiment are Mode-I | Mode II/III would add shear traction on the capsule surface | Declared limitation; not tested in this version |
| A-05 | Crack aperture follows the LEFM square-root profile w(x) = k*sqrt(x) | P2 | Standard LEFM crack opening displacement, calibrated to Rule 2007 at x = 5 mm | Sets the distributed lubrication resistance and hence transport time | Grid convergence against the closed-form transport solution |
| A-06 | Out-of-plane slot depth for transport equals the capsule diameter | P6 | The released reservoir wets a band of order D across the crack face | Depth scales released volume linearly and therefore fill length | Swept explicitly in the transport sensitivity sweep |
| A-07 | Capsule diameter follows a lognormal distribution | P7 | EV-E03 reports mean and standard deviation only; no shape was measured | Distribution shape changes the 99.9th percentile by more than 30 percent | Distribution-shape sensitivity compares normal, lognormal and gamma |
| A-08 | Capsule centres form a hard-core point process with exclusion 1.5*D | P7 | Physical capsules cannot interpenetrate; dispersion is not perfectly random | Clustering changes nearest-neighbour statistics and hence coverage | Pair correlation and nearest-neighbour statistics computed and compared to Poisson |
| A-09 | Release fraction rises with crack aperture as 1 - exp(-3*w/(D/2)) | P5 | Rupture is not instantaneous complete evacuation; opening is progressive | Directly scales the reservoir available to transport | Release fraction swept; the shape constant is a declared sensitivity parameter |
| A-10 | Healing coverage is a volume-filling upper bound | P8 | Cure conversion kinetics are BLOCKED for lack of evidence | True healed fraction is at most the filled fraction, usually less | Reported with label CONDITIONAL - UPPER BOUND, never as healing efficiency |
| A-11 | Nominal working values for tier-F fluid properties are band centres | P6 | A deterministic run needs a working point; the band is what carries meaning | Any single transport number is a working point, not a prediction | Every transport result is accompanied by its sensitivity band |
| A-12 | Crack front start position x0 is a boundary condition, not a result | P6 | Where the released fluid first enters the crack is set by the encounter geometry | x0 sets the distributed resistance and dominates the transport time scale | Declared and swept; never reported as a model prediction |

## Uncertainty register

| name | lower | upper | unit | distribution | tier | note |
|---|---|---|---|---|---|---|
| shellSigma0 | 4e+07 | 4e+08 | Pa | loguniform | F | DG-01 unmeasured |
| shellWeibullM | 1.5 | 8 | - | uniform | F | DG-02 unmeasured |
| shellThickness | 1.5e-06 | 5e-06 | m | uniform | B | DG-15 single SEM measurement |
| capsuleDiameter | 2e-05 | 8e-05 | m | uniform | B | EV-E03 population spread |
| shellE | 2.8e+09 | 3.44e+09 | Pa | uniform | B | Peng 2020 +/- 0.32 GPa |
| matrixE | 3.3e+09 | 4.2e+09 | Pa | uniform | A | Brown 2004 and Zhou 2024 spread |
| crackApertureScale | 0.00026 | 0.00048 | m^0.5 | uniform | C | aperture calibration spread |
| fluidViscosity | 0.003 | 0.015 | Pa*s | loguniform | F | DG-14 unmeasured |
| fluidSurfaceTension | 0.03 | 0.035 | N/m | uniform | F | DG-12 unmeasured |
| fluidContactAngleDeg | 10 | 30 | deg | uniform | F | DG-13 unmeasured |
| correlationDt | 0 | 0.9 | - | uniform | F | user-supplied sensitivity input |
| numberDensity | 2e+11 | 4e+12 | 1/m^3 | loguniform | E | design variable |

## Unit system audit

| quantity | value | unit | plausible | note |
|---|---|---|---|---|
| modulus | 3.4e+09 | Pa | true | within declared physical range |
| modulus | 3.12e+09 | Pa | true | within declared physical range |
| modulus | 1.5e+09 | Pa | true | within declared physical range |
| toughness | 550000 | Pa*sqrt(m) | true | within declared physical range |
| length | 4.028e-05 | m | true | within declared physical range |
| length | 2.38e-06 | m | true | within declared physical range |
| length | 0.000201 | m | true | within declared physical range |
| length | 0.0004 | m | true | within declared physical range |
| viscosity | 0.008 | Pa*s | true | within declared physical range |
| surfacetension | 0.032 | N/m | true | within declared physical range |
| angle | 25 | deg | true | within declared physical range |
| density | 980 | kg/m^3 | true | within declared physical range |
| density | 1150 | kg/m^3 | true | within declared physical range |
| time | 4931 | s | true | within declared physical range |
| stress | 3e+06 | Pa | true | within declared physical range |
| volume | 2.34648e-14 | m^3 | true | within declared physical range |
| numberdensity | 1e+12 | 1/m^3 | true | within declared physical range |

