# MATLAB source and result audit

## Records inspected

The 20-page `MATLAB_ONLY_REPORT/MATLAB_ENGINEERING_REPORT.pdf` is the equation-number authority. Its plain-text build source, `MATLAB_ONLY_REPORT/report.txt`, resolves PDF extraction issues in mathematical glyphs. The original and optimized presentation PDFs and PPTX packages each contain 15 slides. The 213-page `MATLAB_IMAGE_ATLAS/ti.pdf` and `MATLAB_IMAGE_ATLAS/MATLAB_IMAGE_LOCATIONS.csv` link the rendered atlas panels to local originals. The standalone crosswalk PDF was not found by recursive name search. The original `MATLAB_15_STAGE_PRESENTATION/source_mapping/Equation_Figure_Mapping.csv` and JSON, the optimized `MATLAB_PRESENTATION_OPTIMIZED/Equation_Figure_Mapping_Optimized.csv` and `Figure_Source_Manifest.json`, and subsequent `MATLAB_PRESENTATION_MATLAB_IMAGES/Original_Figure_Sources.json` cover its function. The figure-to-method relationship was checked against the source code and figure guide.

The accepted desktop run is `SHC-Research/results/matlab18/09745c7a-d259-4b67-aef0-2622db4f6605/`, completed 6 November 2026 in MATLAB R2026a Update 5. Its `state.json`, `phase18_report.json`, `phase_status.csv`, `source_hashes.json`, `verification/desktop_verification.json`, phase receipts and numerical files are the execution evidence. Phase 0 was setup, software phases 1–18 were executed, and the study retained the classification `NOT_ESTABLISHED` for scientific validation. The seminar's 15 research stages are editorial groupings, not the software phase numbers. The first four phases are conditional mathematical models. Later applications are conditional analyses or software fixtures. The desktop driver sets 20,000 Monte Carlo samples, with a four-level ladder ending at 20,000. The historical figure used for the 100,000-sample result predates that driver.

The accepted `phase_04/phase_results.mat` fields were used through their independent MATLAB readback, `MATLAB_ONLY_REPORT/SAVED_MAT_ARRAY_INDEX.csv`, and direct array export, `MATLAB_ONLY_REPORT/SAVED_SHELL_FIELDS.csv`. This audit used those recorded outputs and did not execute a new MATLAB solve.

## Source identity

The accepted snapshot is `source_snapshot/engineering_enhancement` within the run. Each listed hash prefix identifies the snapshot file and matches the corresponding current `SHC-Research/models/analytical-v1/engineering_enhancement` file. The matching path under `SHC-Research/imports/analytical-9e20085dd0f6/engineering_enhancement` is also an exact byte match except for `threeRegionModeKernels.m`.

| Implementation under engineering_enhancement | SHA-256 prefix | Role |
|---|---|---|
| corrected_model/config/ProjectConfig.m | 55301b1d761d | Nominal inputs, derived geometry/load and sampling settings |
| corrected_model/phase2/capsuleGeometry.m | e009c0ae907d | Exact concentric radii, core and shell volumes |
| corrected_model/phase4/elasticToBulkShear.m | 39725efe6568 | Converts E and ν into K and G |
| corrected_model/phase3/williamsCrackField.m | 929ecc112848 | Mode I stress, optional displacement, plane condition and tensors |
| corrected_model/phase3/principalStresses.m | 68d6ae4aa17b | Closed-form eigenvalues of the in-plane stress block plus σzz |
| corrected_model/phase4/solveThreeRegionHydrostatic.m | 3941f68089d9 | Four scaled coefficients for the isotropic loading |
| corrected_model/phase4/solveThreeRegionDeviatoric.m | 43f78a9fcd13 | Six- or eight-mode linear system |
| corrected_model/phase4/threeRegionModeKernels.m | 0bd6e8b62fea | Portable evaluated formulas. Imported symbolic version has hash prefix 5f46bd136bcc and uses `syms`. |
| corrected_model/utils/solveEquilibrated.m | cbb0107b9473 | Row and column scaling, backslash solve and residual |
| corrected_model/phase4/crackTipShellStress.m | be2517cca80e | Named loading fixtures, shell-field solve and sampled peak |
| framework/+shm/+mechanics/shellQuadrature.m | b4259ad670b9 | Product integration with physical volume weights |
| corrected_model/phase5/encounterProbability.m | 048b997b9b24 | Activated count per unit area and optional point-cloud check |
| corrected_model/phase5/weibullFailure.m | 8fa9b26cff30 | Point Weibull probability |
| corrected_model/phase5/weibullSizeEffect.m | 68011912105c | Uniform-volume rescaling |
| framework/+shm/+damage/volumetricWeibull.m | 6aeefa547f53 | Packaged volume-hazard routine with stable summation |
| matlab/volumetricWeibull.m | 4a4bbca9046a | Separate same-name implementation with direct powers and summation |
| framework/+shm/+damage/moriTanaka.m | 8eeae3e21879 | Isotropic spherical-inclusion effective elasticity |
| framework/+shm/+damage/anisotropicDamage.m | 6954e9350698 | Directional increase in Kelvin compliance |
| corrected_model/phase7/CapsulePopulation.m | 97f81ee51af0 | Correlated dimensions and spatial statistics |
| corrected_model/phase10/uncertaintyQuantification.m | 62382a799632 | LHS, Morris and Sobol analysis |
| corrected_model/phase10/designOptimization.m | 908a0b4de7a8 | Normalized constrained continuum search with an incumbent check |
| phase11_calibration/versions/v20261106_01/WEIBULL_PARAMETER_ESTIMATION.m | 9127b71d63b1 | Load-dependent likelihood and synthetic fixture |
| phases12_18/v20261106_01/ROMP_PARAMETER_ESTIMATION.m | 6103c5db29c5 | Two isothermal effective rates |
| framework/+shm/+cure/rompHistory.m | 89eb878dddb8 | Five-state cure integration across activation delay |
| phases12_18/v20261106_01/propagateParameterUncertainty.m | 421324e85199 | Eigendecomposition-based parameter draws |
| corrected_model/phase4/verifyThreeRegionLimits.m | 8d782454a1a1 | Goodier, homogeneous, shear-free, continuity and Legendre checks |

Desktop driver helpers under `SHC-Research/matlab/phase18/` include `shcConditionalGrid.m` and `shcHeldOutMetrics.m`. The former is the accepted discrete screen. The latter checks held-out roles, duplicate calibration batch IDs, units and finite values. The driver did not run the continuous constrained optimizer.

## Geometry, crack field and shell assembly

- Engineering report §§4–5, Eqs. (1)–(8). Configured diameter 40.28 μm and thickness 2.38 μm give outer radius 20.14 μm, inner radius 17.76 μm and `h/b = 0.11817279`. The configured moduli are epoxy matrix E=3.40 GPa and ν=0.35, PMMA shell E=3.12 GPa and ν=0.37, and volumetric core K=1.50 GPa. These are project inputs. The monodisperse volume fraction is nπD³/6. For variable diameters use nπE[D³]/6. In linear elasticity K=E/[3(1−2ν)], G=E/[2(1+ν)], λ=K−2G/3.
- The leading Williams mode is r to the power −1/2 in stress. Denote crack-tip polar distance and angle by R and ϑ to distinguish them from the capsule-centred r and θ. At K_I=0.4213 MPa√m and R=201.4 μm, p=11.8432744 MPa. The plane-strain stress evaluation gives σzz=ν(σxx+σyy), and the plane-stress option gives σzz=0. At ϑ=0 and ν=0.35, σ̄=0.90p and the axisymmetric deviator amplitude is −0.20p about the crack-front z axis. This incident field is applied locally. Small strain, linear elasticity and suitable distances beyond the fracture process zone and inside the specimen-scale asymptotic domain are required.
- Engineering report §6, Eqs. (9)–(13). In spherical isotropic equilibrium the radial displacement equation is u″+2u′/r−2u/r²=0. Thus u=Ar+B/r², εrr=A−2B/r³ and εθθ=εφφ=A+B/r³. Hooke's law yields σrr=3KA−4GB/r³ and σθθ=σφφ=3KA+2GB/r³. The core carries uniform pressure p_c, with u=−p_cr/(3K_c) and σrr(a)=−p_c under tension-positive stress. Radial displacement and traction match at a and b. The model's negative p_c in the two tensile fixtures does not establish liquid tension admissibility or cavitation resistance.
- Engineering report §7, Eqs. (14)–(16). Axisymmetric n=2 displacement modes use P=P₂(cosθ) and (u_r,u_θ)=r^k(P,c_kP′). The identity P″+cotθP′=−6P gives div u=r^(k−1)(k+2−6c_k)P and H=λ(k+2−6c_k)P. The Navier radial amplitude equation is G[k(k+1)−8+12c]+(λ+G)(k−1)(k+2−6c)=0. The polar amplitude equation is G[2+c(k(k+1)−6)]+(λ+G)(k+2−6c)=0. Nontrivial mode amplitudes occur at k=1,3,−2,−4. The respective c_k are 1/2, (7−4ν)/(12ν), (2ν−1)/(4ν−5) and −1/3. The k=3 normalization is singular at ν=0 and formula use is for the specified positive-ν materials. At poles use cotθP′=−3cos²θ directly.
- The shear-free model uses four shell modes and two decaying matrix modes. At a the two deviatoric traction components vanish. At b radial/tangential displacement and normal/shear traction match. The elastic-core variant adds two regular core modes and imposes four continuity equations at a. The core can carry n=0 pressure even when n=2 traction is zero. The matrix far growing mode is prescribed. Two-sided equilibration and normalization by b preserve the solution and improve conditioning.
- Product quadrature transforms v=r³ and μ=cosθ so dV=dv dμ dφ/3, uses Gauss–Legendre in v,μ and azimuth midpoint nodes, and assigns weights w_i^G w_j^G (b³−a³)/6 × 2π/n_φ. The weights sum to the exact shell volume. Boundary sampling of maxima is a separate calculation.

## Encounter, rupture and material response

Engineering report §8, Eqs. (17)–(21). An edge-free planar capture slab has volume 2R_a A for crack-plane area A. With centre intensity n, the expected count is 2nR_aA. A Poisson process yields P_enc=1−exp(−2nR_aA). `encounterProbability` returns the expected count per area, 2nR_a. Its explicit-point estimate counts |z_i−z_plane|≤R_a, then divides by the plane area. A spatial hard-core population changes event correlations, so the Poisson probability is not a general consequence of the areal expectation.

The weakest-link hazard is the integral of (max(σ₁,0)/σ₀)^m over the loaded shell volume, divided by V_ref. Independent survival factors give exp(−H), from which P_r=−expm1(−H). For truly uniform tensile stress in V_loaded, the equivalent scale is σ₀(V_ref/V_loaded)^(1/m). Applying it in addition to the explicit volume weights would count the size correction twice. Report context must distinguish geometric encounter, conditional rupture, delivery, curing and fracture recovery. No deterministic threshold is supplied by the base configuration. Atlas p. 9 is a point-law result at selected m, attributed to `generateAllFigures.m` calling `weibullFailure`. It is neither the shell volume integral nor a censored fit.

`moriTanaka` uses spherical-isotropic inclusion concentration factors A_K=(K_m+4G_m/3)/(K_i+4G_m/3) and A_G=(G_m+β)/(G_i+β), with β=G_m(9K_m+8G_m)/[6(K_m+2G_m)]. It gives mean-field K_eff and G_eff and computes E_eff=9K_effG_eff/(3K_eff+G_eff). Coated capsules need independently justified effective inclusion moduli. `anisotropicDamage` adds Σ(α_j/E)v_jv_jᵀ to the undamaged Kelvin compliance. v_j represents the normalized material-direction dyad with √2 shear scaling. This candidate is energy-positive for nonnegative additions and has no calibrated damage evolution.

## Population, design, inference and cure records

- The archived `08_uncertainty_sensitivity_reliability/p7_monteCarloConvergence.csv` gives, at 100,000 samples, 4.02035972787444×10⁻⁵ m mean diameter, 6.20474021623418×10⁻⁸ m nominal 95% half width, and correlation 0.588842335411694. The report rounds to 40.2036 μm, 0.06205 μm and 0.589. The four-point log–log slope is −0.463939418, reported as −0.464. The decrease concerns error in a mean and does not shrink the capsule distribution.
- The archived `p10_sobol.csv` gives total-order m=0.861987491351976 and σ₀=0.597415443928409. `p10_morris.csv` ranks σ₀ (μ*=0.0444312544) above m (0.0330737043). Elementary-effect magnitudes and variance-based effects including interactions are different estimands. The desktop uses 128 LHS draws, 4 Morris trajectories and 128 Sobol base samples in Phase 10.
- `MATLAB_ONLY_REPORT/CHECKED_RESULTS.json` reconciles archived design CSVs with desktop Phase 17 `conditional_candidates.csv`, `conditional_pareto.csv` and `phase_summary.json`. Archive best grid is 76.3636 μm, 6 μm, 2×10¹¹ m⁻³ and J=−0.0007198022. The archived refinement worsens J to −0.0005384913. Sixteen of 21 historical trade-off points exceed the later 20% envelope. Desktop best eligible row is 60 μm, 7.2 μm and 10¹¹ m⁻³, J=−0.0006293867, C≈5.33988×10⁻⁶ as a fraction, and φ≈0.01130973. It is one of a 27-point grid, with six nondominated eligible designs. Eq. (23)'s 5% penalty is distinct from the 20% model envelope.
- Desktop `phase_11/synthetic_fit_oracle.json` stores 240 exact synthetic failures, σ₀=119.99550240478593 MPa and m=4.0123238340273755 at V_ref=10⁻¹⁵ m³. The display precision requested in the seminar is 119.9955024 MPa and 4.012323834. The objective is maximum likelihood using proportional stress with load, independent capsules and a specified censoring mechanism. For exact, right and interval observations the likelihood factors are H′e^(−H), e^(−H_L), and e^(−H_L)−e^(−H_U). Right and interval branches have separate software tests. The fitted synthetic sample contains zero censored observations, and confidence intervals are not computed.
- The thermal/kinetic `rompHistory` uses `ode15s` and activation-delay segmentation. Desktop Phase 13 fits the simpler constant-activity and isothermal form generated at a=0.001 and b=0.0005 s⁻¹, with fits 0.000999999999942964 and 0.0005000000001646994 s⁻¹. The plotted states are conversion and network progress. Mechanical recovery remains a separate measured endpoint. Phase 18 reports 40 held-out times sampled from the same synthetic generating law at times distinct from Phase 13. Its `phase_summary.json` gives dimensionless RMSE=1.4160734711988321×10⁻¹¹, MAE=1.2959445322424656×10⁻¹¹ and MARE=2.213577488956003×10⁻¹¹. Rounded displays preserve the requested values 1.41607×10⁻¹¹, 1.29594×10⁻¹¹ and 2.21358×10⁻¹¹. No independent target batches were present.

## Verification and figure attribution

The near-tip principal peak is 16.8008718218197 MPa at capsule θ=0° relative to the crack-front axis. The opposite pole is symmetry-equivalent. The separate 3 MPa uniaxial remote y-axis fixture yields 5.58288914233143 MPa at θ=90° relative to the tensile axis. Its imposed mean is 1 MPa and its axial deviator amplitude is +2 MPa. Both sampled radii are 0.881827209533267b in the 41×721 field grid. The two analytical results use different loading states. The observed inner-radius peak under both fixtures is not a universal extremum law.

Goodier cavity limiting relative differences in C₀ and C₂ are 3.154427501×10⁻⁸ and 3.759916881×10⁻⁹, below 10⁻⁶. Setting core and shell properties to the matrix values recovers the homogeneous case with differences 0 and 1.965931344×10⁻¹⁶, below 10⁻¹⁰. Softening the core's elastic shear modulus gives the liquid limit with a relative C₂ difference of 9.231805722×10⁻⁸, below 10⁻⁵. Maximum continuity and Legendre reconstruction residuals are 5.957841447×10⁻¹⁶ and 2.100443907×10⁻¹⁶, each below 10⁻¹². The remote deviatoric system condition number changes from 44334557417.1342 to 27.2365636261509. All four frozen comparisons (two stress maxima and two traction coefficients) pass 5×10⁻⁴. The largest relative frozen deviation is 5.680604597×10⁻⁵. Separate extremum sampling from 91 to 1441 angles and 6 to 81 radii does not establish a convergence order when a symmetry point is sampled at every level.

Six verification suites passed 51 framework, 16 independently written mechanics, 6 Weibull, 11 Phases 12–18, 2 portable-kernel and 6 orchestration checks, totalling 92. Two optional optimizer tests were excluded because Optimization/Global Optimization toolbox functions were unavailable. Desktop Simulink and MATLAB PDE comparisons were unexecuted because the respective toolboxes were unavailable. No independent matched ANSYS/Fluent result or physical calibration is established by these receipts.

| Seminar section | Engineering-report equations | Verified figure interpretation |
|---|---|---|
| Geometry and Mode I | (1)–(8), engineering-report pp. 5–6 | Atlas p. 2 is configured geometry and opening. P. 3 is the angular incident Williams tensor normalized by p. P. 203 is a geometric cutaway. |
| Three-region elasticity | (9)–(16), pp. 7–8 | Atlas p. 6 shows the outer surface traction reconstruction. P. 7 shows sampled shell stress components versus normalized radius. |
| Rupture and response | (17)–(21), p. 9 | Atlas p. 9 shows the archived point-law figure. P. 11 illustrates areal encounter count. Homogenization is theoretical and has no corresponding plotted dataset in the seminar. |
| Population and sensitivity | population relations and (22), pp. 10–11 | Atlas pp. 133 and 135 are existing colour report figures from archived MATLAB CSVs. |
| Design and inference | (23)–(27), pp. 12–14 | Atlas p. 129 combines the historical trade-off and later desktop candidates on different panel scales. Inference is supported by the fixture record and parameter table. |
| Cure and prediction | (28)–(32), pp. 15–16 | Atlas p. 139 reproduces fitted synthetic states and held-out self-consistency from recorded MATLAB outputs. |
| Verification | limit and residual tests, pp. 17–18 | Atlas p. 137 was rendered by the earlier engineering report from original Phase 4 MATLAB arrays and uses separate MPa scales. P. 131 plots recorded frozen benchmark differences. |
