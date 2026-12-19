# Experiments required for target-system validation

Prepared 30 October 2026. **No target-system measurements were generated or supplied by this package.** All experiments below are external work. Header-only data files under `../ansys/measurement_templates/` provide import contracts and intentionally contain no illustrative measurement rows. Prediction/parameter fitting must stop at the corresponding missing-data gate rather than reporting assumed values as validated.

## 1. Formulation and traceability before testing

Assign a formulation ID to epoxy batch/cure/aging, PMMA molecular weight/synthesis/shell condition, DCPD supplier/isomer ratio/purity/inhibitor/physical state, catalyst identity/generation/concentration/particle size/distribution and environmental exposure. Record manufacture, storage, test temperature, humidity, rate and waiting time. Confirm the intended DCPD/metathesis branch rather than mixing it with an epoxy/amine hardener formulation. Characterize leakage and catalyst survival through matrix cure before designing an autonomous-healing claim.

Use paired diameter/thickness measurements on individual capsules and independent batches. Report number density and actual outer/core volume fractions; do not mix mass percent with volume percent. Use blinded specimen IDs and random test order. Determine sample sizes from a pilot variance/precision or power calculation; an arbitrary count of three is not a demonstrated adequate failure-distribution sample size. Reserve batches/specimens for held-out prediction before fitting.

## 2. Calibration and independent validation sequence

| Gate | Measurements | Calibration output | Independent validation observable |
|---|---|---|---|
| M0: constituent properties | Matrix and PMMA elastic/rate/temperature response; paired capsule radii/thickness; DCPD density/bulk/phase state | Material constitutive laws, joint geometry uncertainty | Separate batches and deformation rates, held-out capsule compliance |
| M1: shell and interface failure | Single-capsule microcompression plus a tension/shear-sensitive loading method; microscope/DIC force-displacement and failure location; shell/matrix debond tests | Shell versus interface strengths/energies; tension/shear/brittle criteria; Weibull m, sigma0, reference volume | Held-out rupture probability, initiation position/orientation, debond versus shell-fracture classification |
| M2: release and accessible geometry | In situ optical/confocal/CT imaging at known signed K/mode partition; 3D surface topography, contact/sliding, hole shape, residual liquid | Release law, neck geometry, roughness/contact aperture connectivity | Released mass/time and connected wetting area at a different mode ratio/standoff |
| M3: nonreacting flow | Viscosity/density/tension versus T; advancing/receding angle on actual fractured epoxy; front and reservoir imaging, pressure/gas state | Wetting/rheology/neck resistance and accessible volume | Constant and variable aperture, finite supply, vented/trapped gas front and mass ledger |
| M4: ROMP and thermal response | Dynamic/isothermal DSC, conversion spectroscopy, rheometry/gel, catalyst activity/dissolution, reaction heat and thermal properties | Identifiable chemistry-specific kinetic/rheology/gel law | Held-out T/catalyst histories, independent conversion and viscosity; reaction after gel separately |
| M5: healed interface | Mode-specific virgin/damaged/healed fracture tests, bonded-area mapping and fractography | Separate GIc,h, GIIc,h, GIIIc,h and cohesive law with contact/friction | Held-out cure time, mixity, capsule population and specimen geometries |

Compression alone cannot identify a universal PMMA shell tensile/shear rupture distribution. Fit measured failure statistics using the actual loading stress field and stated reference volume; compare competing criteria with likelihood/held-out error. Quantify shell defects and uncertainty rather than making a deterministic strength into a Weibull scale. Measure liquid initial absolute pressure/cavitation response if tensile-volume loading is relevant; linear negative gauge pressure is otherwise an unverified extrapolation.

## 3. Separate mode-resolved fracture recovery

Use the same formulation and controlled loading history for virgin, damaged/reassembled-unhealed, healed, no-agent, no-catalyst and externally supplied-agent positive controls. A damaged specimen may retain friction/interlock or cohesive ligaments: measure that baseline. Crack-surface registry and normal contact load during healing must be recorded. Separate the effect of adding capsules on virgin toughness from the effect of healing after damage.

**Mode I:** Select a bulk-epoxy fracture geometry with verified compliance/K or J calibration and adequate constraint, or a bonded-interface DCB geometry when the claimed object is an interface. Determine crack length/front and load-displacement history, initiation/propagation convention, modulus and energy release. Re-test after a prescribed healing history, measuring renewed crack path. A laminate DCB method cannot be transferred to bulk epoxy without checking its assumptions.

**Mode II:** Use a specimen/fixture whose 3D FE partition is demonstrably II dominated in the process region; ENF is an established interlaminar precedent, not automatic bulk-epoxy proof. Measure crack sliding, normal gap/contact force, roughness and friction. Determine the part of load/energy carried by friction or debris with damaged/no-reactant controls; do not count it all as new chemical bonding. [Ghazali et al. primary Mode II capsule study](https://www.sciencedirect.com/science/article/pii/S0266353816303189).

**Mode III:** Design a torsion/anti-plane specimen for the actual bulk or interfacial material. Before a healing test, establish signed KI/KII/KIII along its entire front with a converged 3D model, instrument torque/rotation and displacement, and observe front twisting, faceting, unintended opening and distributed damage. Evaluate crack-length/front-length dependence and fixture compliance. ECT/ERCT offer laminate design precedents but require adaptation; a torsion label does not prove pure III. [NASA ECT investigation](https://ntrs.nasa.gov/archive/nasa/casi.ntrs.nasa.gov/20040166149.pdf), [Gong et al. ERCT design](https://www.sciencedirect.com/science/article/pii/S0013794423002412).

**Mixed families:** Measure at least I-II, I-III, II-III and I-II-III in addition to the pure families, with a mixity grid selected to identify the chosen cohesive interaction law. Store signed K and `GI,GII,GIII`, plus actual load/torque history and front position. Report `f_j=G_j/G` alongside shear signs. If pure III cannot be isolated, report the measured mixity and fit its corresponding surface; do not relabel it GIIIc.

For each mode define the metric explicitly:

`eta_G,j = Gjc,healed / Gjc,virgin`.

Also report `Gjc,damaged`, the absolute energy difference and, when useful, `(Ghealed-Gdamaged)/(Gvirgin-Gdamaged)` with its declared baseline. Do not silently cap ratios above one; capsule toughening, path change and uncertainty must be investigated. Toughness ratios equal `sqrt(eta_G)` only when the relevant elastic factor is unchanged. Pure-mode critical energies are three independent observables, **not** one Mode I value copied into shear modes. Mixed critical values and initiation/growth conditions must be recorded separately.

## 4. Geometry, transport and chemistry controls

Observe the same crack region before rupture, after release, at gel and at mechanical retest. Map geometric normal gap and distinguish it from effective hydraulic aperture and connected flow. Smooth closed pure II/III is a required negative control. Positive liquid access can result from measured roughness dilation, an initial gap, mixed opening, capsule cavity or pressure, but each must be documented.

Calibrate reservoir volume and neck geometry independently of front position. A full rigid reservoir needs gas replacement or compliance; compare sealed and vented cases with initial gas pressure. Integrate liquid remaining in capsule, neck, crack and external loss; include uncertainty from imaging and density. Avoid tuning contact angle to compensate for unknown geometry or sidewall resistance.

For chemistry, use the exact target isomer/catalyst branch and distinguish induction, dissolution/activation, polymerization, crosslinking, gel and post-gel reaction. DSC heat conversion alone is not a direct measure of adhesion or load-bearing bond density. [2025 DCPD/G1 primary study](https://doi.org/10.1021/acsapm.5c00740). Measure bonded-area continuity and interfacial fracture before asserting that a fully filled or fully reacted region is mechanically recovered.

## 5. Uncertainty, identifiability and acceptance

Predeclare observables, fitting/held-out split and acceptance tolerances relative to measured uncertainty and intended prediction. Propagate geometry, loading/mode partition, wetting, catalyst and fracture-energy uncertainty. Use repeated batches to distinguish specimen scatter from parameter uncertainty; report confidence/prediction intervals, censoring and excluded specimens with reasons. Fit correlated diameter/thickness distributions jointly. Assess whether kinetics, wetting and release parameters can be identified separately rather than fitting a single front curve with all of them.

Primary sensitivity candidates are shell thickness/defects/strength law; capsule concentration/encounter geometry; mode amplitudes and standoff; actual connected aperture; neck radius; viscosity/contact angle; active catalyst/temperature/gel time; and independently measured bonded area/interface energy. A sensitivity ranking from assumed ranges is a scenario result and must retain those ranges, not a measured universal ranking.

The evidence ladder is mathematical verification -> numerical verification -> calibration -> independent experimental validation. Solver agreement does not move an experiment gate. Present status: **M0–M5 target-system measurements required; predictive validation externally blocked by missing measurements.**
