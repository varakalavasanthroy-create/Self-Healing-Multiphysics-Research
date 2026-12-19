Execution: `phase11_2fa4ec99-73e1-40cb-a4de-e9fc44bfa2e2`. Prepared: 2026-11-06T13:50:40.489328+00:00. MATLAB actual: 26.1.0.3346908 (R2026a) Update 5; historical baseline: 25.1.0.2973910 (R2025a) Update 1. Python: standard library. Input configuration: Frozen formal connected_consistent; OPEN PMMA/DCPD/epoxy target; synthetic inference/planning fixtures only.

# Phase11 experimental parameter identification

Preparation scope: construct the observation/inference plan for actual epoxy / PMMA-shell / DCPD-core material, retaining the verified intact-shell, LEFM, nonuniform hazard, transport and candidate reaction/recovery equations. The five critical unknowns below are not resolved by the previous software demonstrations. PARAMETER_IDENTIFICATION_MATRIX.csv has73 entries; PARAMETER_REGISTER.csv is its new versioned register, not an overwrite of the historical register.

## A. PMMA capsule-shell failure statistics

Known: the intact elastic solver and nonuniform volume hazard are mathematically verified. The archived Peng PMMA/n-octadecane study provides a shell-elasticity/microcompression comparator. Its reported scatter/representative geometry do not define a target PMMA/DCPD joint population. Its FE yield input is not a shell tensile-failure distribution.

Current calculation: given a verified tensile stress map, sigma0,m and fixed V0, integrate hazard and calculate conditional failure probability/load quantiles. Missing are actual paired geometry/flaw data, load-to-stress mapping, cause-labelled rupture/survival events, loading-rate/temperature effects and independent batch scatter.

Analytical work: validate interface solutions, physical-volume weights, proportional-load scaling and reference convention. Laboratory work: registered target capsules before/after real epoxy processing; qualified microcompression/contact evidence plus a failure-mechanism-sensitive test. Inverse work: infer E only after geometry/contact/compliance/nu are constrained; fit sigma0,m at declared V0 only with a suitable stress mapping and justified censoring. A compression peak load is not itself tensile strength. Gate: uncertainty and independent batch predictions meet predeclared pilot-supported criteria.

## B. Activation during epoxy crack propagation

Known: formal applied remote stress is about0.751651MPa, matrix initiation about0.981268MPa, and the formal50% capsule quantile about5.91223MPa. The latter exceeds initiation and cannot be claimed attainable under a fixed crack. Initial matrix failure, growing-crack interaction, shell rupture, debond, deflection and penetration are different events.

Current calculation: an intact concentric capsule in locally uniform loading, plus ideal encounter/access scenarios. It does not solve a changing crack path or postrupture opening. Missing are synchronized crack/capsule path histories, cause-specific shell/interface outcomes, release/connectivity and detection limits.

Analytical work: conditional hazard and specimen-map admissibility checks. Laboratory work: matched precracked epoxy specimens with registered capsule geometry/positions and synchronized load, crack opening, capsule and liquid observations. Inverse work: estimate conditional activation/access only after cause/path selection and detection are represented. Gate: reproducible cause classification and independent path/access validation. A force drop or disappearing capsule image alone is insufficient.

## C. DCPD wetting and actual liquid delivery

Known: static-slit finite-supply equations and negative connected-path controls are verified. Shell's reference is tied to a named commercial grade and stated temperature; it is not the target liquid. Missing are target composition/phase, viscosity/tension/advancing-receding angles, neck geometry, gas entry/compliance and liquid retention/loss.

Current calculation: conditional transport through an explicitly supplied open gap. Analytically, resistance and mass/volume relations can be checked without claiming real access. Laboratory work: lot-identified fluid property measurements, fractured epoxy/PMMA surface characterization and synchronized release/front/retention observations. Witness flat-surface wetting is a comparator to actual fracture roughness, not a replacement. Inverse work: fit resistance/access only with independently constrained fluid/geometry inputs. Gate: traceable nonoverlapping balances and delivery data. Supply opportunity, expected release, connected delivery, filling, bonded area and recovered fracture resistance remain separate.

## D. Actual ROMP and rheological evolution

Known: mathematical activation/conversion/network and viscosity fixtures are verified. Target catalyst identity/generation/loading/location/activity is unapproved and unknown. No illustrative gel time is a measurement.

Current calculation: a parametric mechanism; a restricted effective-rate fit can identify kp*ca and kx*ca in an explicit isothermal constant-activity subcase. It cannot separately identify intrinsic rates and active concentration from conversion alone. Laboratory work: approved formulation, DSC/FTIR conversion and temperature baselines plus independently observed rheology/network/gel history, separated calibration and held-out batches. Inverse work: rank/identifiability and covariance review before fitting richer rate models. Gate: target formulation/activity evidence, matched conversion/rheology and independent histories. Do not select a catalyst merely to close this gate.

## E. Mode-specific fracture recovery

Known: eta_G,i=Gc_healed,i/Gc_virgin,i and candidate area/cohesive closures are defined; actual critical energies are absent. Applied G is not critical Gc. Filling is not bonded area or healing.

Laboratory work: matched virgin, damaged and healed groups with actual geometry, precracks, rate, temperature, healing/cure time, mode partition and friction/contact controls. Qualify ModeI opening, ModeII shear and ModeIII anti-plane/torsional data reductions for this actual epoxy specimen; do not transplant laminate-interface standards/values into bulk epoxy without justification. Inverse work: separate area, adhesion and mature-energy contributions rather than fitting an unidentifiable product from one recovery number. Gate: independent mode-specific observations and uncertainty; no generic combined recovery fraction.

## Parameter/evidence discipline

Every entry records provisional value, SI unit, published context, target applicability, source/locator, method, instrument, uncertainty, priority, module and validation requirement. PUBLISHED means a source-system comparator; its target_parameter_status stays OPEN. No MEASURED target row has been created. Missing numerical uncertainties stay OPEN. V0 is a declared normalization convention, not an independently fitted material parameter.

Identification sources: directly measured properties; narrowly justified literature comparators; derived quantities from verified equations; and inverse parameters with independently constrained inputs. Each method requires matching formulation, temperature, loading and process history. The matrix retains source-page uncertainties instead of inventing page numbers or universal ranges.
