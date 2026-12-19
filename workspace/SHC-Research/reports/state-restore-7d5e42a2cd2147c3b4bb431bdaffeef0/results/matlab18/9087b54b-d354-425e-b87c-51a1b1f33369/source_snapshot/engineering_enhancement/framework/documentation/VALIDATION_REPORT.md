# Verification, validation and remaining gates

Prepared 30 October 2026. **Software and the declared mathematical limits were executed; target-material calibration and experimental validation were not.** The formulation remains OPEN by the user's explicit confirmation. The current output package is a conditional research framework, not a calibrated prediction of a manufactured material.

## Level A — mathematical and implementation verification

The final enhancement suite executed **51 tests with 51 passed, zero failed and zero incomplete**. It includes baseline corrections, normalized feasible design, integrated pure-mode access checks, signed LEFM and tensor-capsule mechanics, three-dimensional Weibull quadrature, elastic/damage limits, static finite-supply transport, ROMP/network integration, post-gel cure, adiabatic heat identity, area/recovery/cohesive energy and open-formulation metadata.

The copied original regression suite separately executed **29/29 passed**. Its frozen unchanged elasticity benchmarks remain 16.8009 MPa crack-tip shell peak and 5.5829 MPa remote-loading peak under their stated idealizations. Its successful Simulink comparison was explicitly the decoupled numerical benchmark: RMSE about 1.5381e-8, maximum relative error 4.0696e-8. These are not a comparison with experiments.

The three additional actual physical-release Simulink fixtures used synthetic strength thresholds: intact shell, rupture, and double density. All **46 criteria passed**. They check no pre-latch release/front advance, irreversibility, post-event fluid supply, volume accounting, target-volume quadrature, population scaling and unchanged single-capsule outputs. The generated model still has start-up regularization and a fixed available reservoir rather than measured neck dynamics. A later source change moved raw result saving earlier for failure retention only; it did not change numerical equations/checks. General transient convergence is not certified by terminal values.

The seven case families I, II, III, I–II, I–III, II–III and I–II–III were executed at equal original-plane G, with signed K components retained. Mode-I sampled peak agrees with the original 16.8009 MPa reference after including shell boundary points. Volume hazard uses physical volume weights separately from peak-location sampling. Smooth pure shear and II–III supply no normal aperture and therefore no connected slit flow; no positive gap was invented to produce a healing result.

## Level B — numerical verification actually available

The piecewise-linear taper study used 21,41,81,161,321 nodes. Finest arrival-time relative error against the independent exact tapered-slot/inlet formula is approximately 1.44e-6. ODE tolerances were refined separately. Finite-volume bookkeeping is supplemented by independent inlet-flux time quadrature; the recorded seven-case relative flux errors are around 1.3e-5–2.4e-5 in flowing cases.

A fresh **PDE Toolbox** three-region cross-check used shell-element-size/thickness ratios .50,.30,.18,.10 at domain radius40b. The finest comparison is:

| Observable | Analytical | PDE | Relative difference |
|---|---:|---:|---:|
| Peak shell principal stress | 16.8009 MPa | 16.7209 MPa | 0.476% |
| Interface C0 | 8.3718 MPa | 8.3459 MPa | 0.310% |
| Interface C2 | 0.49602 MPa | 0.49185 MPa | 0.842% |

The measured peak location differs by about 3.29 degrees and the radial position by about 0.31%. Domain radii 20b, 40b and 80b were checked at the same .10h shell size; exact values are in the results index. This independently verifies the idealized axisymmetric linear BVP; it is neither ANSYS nor actual crack–capsule fracture validation. It does not verify 3D crack-front propagation/contact.

The old PDE postprocessor fitted C0/C2 over b<=r<=1.12b, then compared those band-averaged values with analytical interface values. Those are different observables. The corrected copy samples exactly r=b, reconstructs radial traction and fits spherical-angle-weighted Legendre coefficients. Original/finer pre-correction studies are preserved. Extra fine .06h/.04h runs emitted distorted-element warnings; their smaller peak discrepancy is not promoted as a clean quality-converged result. The reported final four-level comparison had no such warning in the execution record. Component errors are not uniformly monotonic, so no blanket Richardson-order claim is made.

## Conditional sensitivity, sampling and optimization

The 20-input central OAT study uses a declared 5% step and separate responses for stress, failure ratio/hazard, ideal monodisperse supply, arrival/deadline filling, conversion/network state and mode-specific energy recovery. It is local and conditional. In the selected assumed case, Weibull modulus/scale and elastic contrast strongly affect hazard; viscosity, tension, neck radius, temperature and reaction state affect time-limited flow. These are not universal rankings. Zero sensitivity of a saturated reservoir extent does not imply an irrelevant flow property.

The corrected population estimator was studied over sample/seed ladders through **one million capsules for each of three seeds**. Final relative sampling SE was about 4.0–4.15%, below the preselected 10% target. Event confidence intervals and volume SE are conditional on the assumed IID mixture. Strength uncertainty is still drawn as a per-capsule mixture sensitivity; this is not a nested posterior distribution of common calibrated material parameters. A separate hard gel-deadline sweep uses common random numbers and is not a fitted ROMP law.

The executed small design study contains 80 feasible grid points, normalized constrained refinement and 9 feasible returned Pareto rows (8 distinct designs). Every returned volume fraction is below the declared 0.20 envelope. The better grid incumbent was retained when refinement did not improve it. Raw solver/GA diagnostics are preserved in the MAT artifact. The envelope and manufacturing flags are research assumptions, not measured mechanical-integrity criteria. This finite search is not a proof of a global optimum or a recommended physical formulation.

## Commercial solvers and Level C

Eight representative MAPDL inputs were generated: one pressure-only intact capsule and seven actual 3D capsule-free crack families. Python checks passed positive mesh geometry, material tags, cavity pressure-volume work and independent signed crack-face displacement identities. Pressure-volume quadrature relative error was 1.81e-8; face-jump absolute error was at most 8.47e-22 m. These check the generator, **not the MAPDL parser or solver**.

The inspected standard installation contained only ANSYS Shared Files; registry/PATH checks found no Mechanical/Fluent solver. No solver was executed. Full mesh/domain/front studies can be generated from the supplied script, but are not completed analyses. The 3D cases are capsule-free benchmarks; actual embedded capsule fracture/contact/cohesive reopening is a later checked structural case. The Fluent file is an explicit setup/verification specification, not a fabricated `.cas`/`.dat` result.

No target PMMA/DCPD/epoxy capsule-failure dataset, selected catalyst formulation, measured crack-access/release curve, ROMP/rheology fit or mode-dependent healed-fracture dataset was supplied. **Level C remains NOT EXECUTED.** Literature values from n-octadecane/PMMA, epoxy/amine or other capsule systems remain source-specific provisional evidence.

## Failed attempts retained and corrected

1. Initial baseline tests:12/15 passed; MATLAB rejected cell-of-string validation lists, and the zero-supply ledger integrated a singular zero-length interval. The corrected setter and exact zero-supply branch subsequently passed15/15.
2. Initial original suite:27/29 passed, with a Monte Carlo scalar matrix-division shape error and Simulink not executed because a copied `.slx` had not been built. Elementwise division and build-before-file-use fixed these; the retry passed29/29.
3. The expanded suite passed49/49 before the dense peak study exposed rotation round-off at a pure-shear zero-stress point: skew8.39e-11Pa against a nearly zero final tensor norm1.50e-8Pa. Symmetric rotation contributions are now checked/projected before cancellation; a dedicated regression passes. The study failure and its passing test record remain preserved separately.
4. Independent review found missing early-return flow fields, vector-shape expansion and a misleading failure-stage report. These were corrected, with relevant regression coverage and retained failure/error semantics. Open-formulation metadata received an additional test, giving the final51.
5. First figure exports inherited dark axes with poor light-background text contrast. Export styling was corrected explicitly; the final PNGs were visually inspected. This affected presentation only.

## Remaining research gates

- Select/measure DCPD grade, composition, catalyst identity/activity/loading/location, physical state and initial absolute pressure/cavitation behavior.
- Measure actual PMMA shell failure distributions and competing interface/shell fracture properties.
- Establish contact/roughness/dilation and a connected hydraulic aperture; measure rupture-neck/release history and wetting.
- Fit formulation-specific ROMP, viscosity, gelation, network/thermal properties with independent withheld histories. Resolve spatial catalyst dissolution/advection where required.
- Measure bonded area, adhesion, opening/sliding/tearing strengths and GIc/GIIc/GIIIc under matching virgin/damaged/healed protocols.
- Execute and converge the supplied commercial-solver benchmarks, then explicit crack/capsule interaction and healed reopening cases. General nonproportional damage, branching, moving-wall transport and FSI remain beyond the present reduced executable model.

The machine-readable phase matrix therefore distinguishes **implemented/verified software**, **uncalibrated hypotheses**, **workflow prepared**, and **unexecuted external/experimental work**. It does not label every scientific phase complete merely because a report or code file exists.
