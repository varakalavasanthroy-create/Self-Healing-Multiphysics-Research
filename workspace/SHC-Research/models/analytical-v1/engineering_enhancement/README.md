# Engineering enhancement study: microcapsule self-healing composites

Prepared 30 October 2026. This package contains the engineering review, derivations, parameter audit, a staged ANSYS tutorial and standalone MATLAB examples requested in this chat. Production MATLAB files and original research files were not changed.

## Read in this order

1. [Capsule mechanics and rupture derivations](MECHANICS_DERIVATION.md): reconstructs the existing three-region elasticity problem, Williams/COD coupling, thick/thin-shell limits, fracture initiation, cohesive propagation, Weibull integration and the corrected population estimator.
2. [Release, flow, cure and recovery derivations](TRANSPORT_CURE_DERIVATION.md): Navier-Stokes/VOF, slit-flow reduction, exact verification solutions, finite supply, release openings, inertia, wetting, reaction and mechanical recovery.
3. [Literature-backed parameter review](LITERATURE_PARAMETER_REVIEW.md): measured versus provisional inputs, incompatible chemical systems, original-PDF checks and reproducibility issues in two cure datasets.
4. [ANSYS Mechanical and Fluent tutorial](ANSYS_SIMULATION_TUTORIAL.md): novice workflow, meshing, boundary conditions, fracture/VOF choices, solver settings, convergence and comparison checkpoints.
5. [Paper review matrix](PAPER_REVIEW_MATRIX.csv): all 39 supplied article extracts with material system, relevance and review depth. Fifteen received targeted extracted-text review; 24 received relevance screening. Selected original PDF pages were visually checked. This is not a claim that every equation in all original PDFs was re-derived.

## Findings that change the engineering interpretation

| Priority | Actual finding | Required treatment |
|---|---|---|
| 1 | `monteCarloHealingChain.m` already zeros release outside the encounter/rupture events, then multiplies its all-sample mean by `n*mean(D)` | For uniform centre sampling over thickness H, use `n*H*mean(Vreleased)` with all zeros retained. At the nominal D/H this differs by about 9.93. Recompute downstream results; do not multiply all historical outputs by that factor indiscriminately. |
| 2 | The APDL export lacks material-region assignment, applies blanket pressure/symmetry and does not write the promised CSV | Build a corrected independent case before calling it ready for validation. CSV existence alone is not evidence of agreement. |
| 3 | Shell failure statistics, opening geometry, wetting and target cure chemistry are uncalibrated | Keep sensitivity bands and explicit missing parameters. A paper from another chemical system cannot close these gaps. |
| 4 | Aperture and KI are independently prescribed | Use measured opening as a boundary condition, or derive it from the same load. Current square-root opening coefficient is about 5.96% above the plane-strain near-tip coefficient from the configured KI/E/nu. |
| 5 | Shell stressed volume uses a thin-shell approximation | Use exact geometry and, preferably, stress-weighted Weibull integration. The absolute thin-shell volume is 12.805% too large at current dimensions; volume ratios can partly cancel the error. |
| 6 | Filling fraction is not a mechanical recovery metric | Add chemical conversion, wetting/mixing/bonding and a calibrated cohesive recovery model. Keep fracture-energy and stress-intensity recovery ratios distinct. |
| 7 | Two candidate cure papers contain printed numerical/time-unit inconsistencies | Preserve the reported values and discrepancies, reproduce their traces or request clarification, and avoid invented repairs to pre-exponential factors. |

Other limitations include a fixed nominal capsule standoff in Monte Carlo, off-axis loading not captured by one axisymmetric scalar coefficient, core-pressure/cavitation assumptions, unmeasured population correlations, and numerical cache keys that can conceal changed stress-grid settings. Details and source locations are in the reports.

## Standalone MATLAB examples

| File | Purpose |
|---|---|
| [simulateCapillaryCure.m](matlab/simulateCapillaryCure.m) | Isothermal finite-reservoir slit filling with positive inlet resistance and cure-dependent viscosity; constant or square-root gap |
| [cureHistory.m](matlab/cureHistory.m) | Homogeneous conversion history, continuing after flow gelation |
| [healingEnergyClosure.m](matlab/healingEnergyClosure.m) | Explicit, uncalibrated area/energy recovery hypothesis and etaG/etaK distinction |
| [volumetricWeibull.m](matlab/volumetricWeibull.m) | Nonuniform tensile stress-volume hazard without double size scaling |
| [populationArealDelivery.m](matlab/populationArealDelivery.m) | Joint population normalization with nonencountered/nonruptured zero samples retained |
| [capillaryCureDemo.m](matlab/capillaryCureDemo.m) | Illustrative no-cure and artificial fast-cure examples |
| [testEnhancements.m](matlab/testEnhancements.m) | Independent analytical and limiting-case verification |

In MATLAB, from this `engineering_enhancement` directory:

```matlab
addpath(fullfile(pwd,'matlab'));
results = runtests(fullfile(pwd,'matlab','testEnhancements.m'));
assert(all([results.Passed]));
demo = capillaryCureDemo();
```

Actual verification: **11 tests passed, zero failed, zero incomplete** in MATLAB R2025a Update 1. See [verification details](MATLAB_VERIFICATION.md). Neither an ANSYS run nor an experimental validation is claimed.

### Input conventions for the coupled flow example

All values must be supplied explicitly. No measured target-system cure constants are silently inserted.

| Input | Unit / meaning |
|---|---|
| `shape` | `'constant'` or `'taper'` |
| `x0`, `xEnd`, `width` | m; inlet coordinate, domain end and out-of-plane width B |
| `aperture` | m; full gap for constant shape |
| `apertureScale` | m^(1/2); k for taper `w=k*sqrt(x)` |
| `availableVolume` | m³; initially connected available liquid after separately specified losses |
| `mu0` | Pa s; viscosity at the initial conversion and supplied isothermal temperature |
| `gamma`, `thetaDeg` | N/m and degrees; declared surface tension and apparent advancing contact angle |
| `inletResistanceGeometry` | m^-3; hydraulic inlet resistance divided by current viscosity; must be positive in this formulation |
| `supplyPressureGauge` | Pa; supply pressure relative to vented gas |
| `temperatureK`, `timeEnd` | K and s |
| `kinetics.A1,A2` | s^-1 |
| `kinetics.E1,E2` | J/mol |
| `kinetics.m,n` | dimensionless reaction orders |
| `kinetics.alpha0,alphaGel` | dimensionless initial and flow-gel conversion |
| `kinetics.viscosityExponent` | dimensionless fitted viscosity-growth exponent |

For a sufficiently developed cylindrical rupture neck, a candidate geometric resistance is `8*neckLength/(pi*holeRadius^4)`. A short hole may need entrance resistance or resolved flow instead. Its radius/history must be measured or extracted from a verified rupture simulation. The demo's hole and fast-cure coefficients are deliberately illustrative.

The coupled flow routine stops when its connected liquid is spent, the finite domain is filled, gel occurs, or the requested time is reached. It assumes one homogeneous liquid, fixed walls, vented gas, constant angle/tension and isothermal cure. It does not solve mixing, dynamic wetting, NS inertia, gas compression, shrinkage, an evolving shell opening or full FSI. Use the tutorial's separate benchmark cases before adding those effects.

## Proposed implementation sequence

1. Correct and independently verify joint population normalization, exact geometry, source units and APDL case semantics.
2. Preserve the existing exact three-region elastic solver; add load-consistent COD and a documented domain of validity.
3. Calibrate the actual shell failure distribution and competing interface fracture mechanisms.
4. Verify vented, nonreacting fluid flow in constant and tapered slots, including finite liquid supply.
5. Choose DCPD/catalyst or an epoxy/amine chemistry and fit its kinetics/rheology from compatible data.
6. Compare measured healed fracture response with a cohesive recovery model. Then repeat uncertainty and optimization studies using feasible designs and corrected outputs.

This sequence produces progressively stronger evidence without replacing unknown measurements by assumed constants. The reports specify which equations are derivations, which are constitutive hypotheses, and which numerical criteria are proposed engineering acceptance targets.
