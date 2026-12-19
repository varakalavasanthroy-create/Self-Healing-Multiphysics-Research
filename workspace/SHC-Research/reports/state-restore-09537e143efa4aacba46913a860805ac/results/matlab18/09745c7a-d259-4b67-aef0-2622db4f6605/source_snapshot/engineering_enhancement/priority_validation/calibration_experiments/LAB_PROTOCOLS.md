# Laboratory sequence and evidence gates

This is a proposed work instruction for an equipped laboratory and its responsible lead. Instrument procedures, chemical handling, thermal stability and fixture capability must be established before acquisition. Numeric chemistry levels, temperatures, dimensions, rates and acceptance tolerances remain unset where the formulation/apparatus is unknown. Record those decisions in the signed acceptance plan.

## G0 — Confirm and select the actual formulation first

**Prerequisites:** inventory the actual epoxy, PMMA, DCPD candidate lots and candidate metathesis catalyst lots; obtain supplier datasheets/CoAs. Each candidate has a distinct formulation ID. Candidate screening is pilot work and stays separate from FINALIZED target imports and parameter fits.

1. Reconcile label, supplier, lot, grade and certificate. Record matrix/hardener identity and cure history; PMMA molecular weight/dispersity if available, synthesis, residual solvent and shell process. Document extracted core composition separately from DCPD stereoisomer fractions.
2. Determine DCPD identity, endo/exo ratio and feedstock purity using assigned quantitative NMR or calibrated GC with reference material/response factors, blank, replicate preparation, recovery and detection limits. Normalize endo+exo within DCPD; separately measure DCPD mass fraction of the extracted core. Identify solvent, relevant water/impurities and inhibitor; use a validated assay or lot certificate plus justified verification. Unidentified impurity is not zero.
3. Confirm exact catalyst identity/lot from supplier documentation and suitable identity spectroscopy/assay. Use “generation not applicable” outside that naming system. Measure total loading with an explicit matrix/core/whole-composite basis and weighing/dilution trace. Store original basis and SI conversion. Total Ru alone does not establish active catalyst concentration.
4. Compare fresh catalyst with material exposed to actual matrix cure/storage in a chemistry-specific functional ROMP assay. Include fresh-reference and no-catalyst controls; distinguish inaccessible/undissolved catalyst from chemical deactivation. Report active fraction/concentration with measured phase-volume basis, uncertainty and assay definition.
5. Map catalyst location with section/capsule registration and suitable chemical/elemental mapping, then phase-specific extraction/functional activity, recovery controls and detection limits. Trace fresh → post-matrix-cure → post-storage → accessible after rupture in catalyst_location_trace.csv. A map of total element signal is not proof of crack-site activity.
6. Quantify containment/leakage and compatibility under manufacture/cure/storage conditions. Compare core composition before encapsulation and after extraction; measure extraction recovery. Examine PMMA condition and matrix-cure interference. Confirm mobility in the intended healing environment.
7. Screen documented candidates for active survival, containment, release-to-gel window and bonded-interface formation under intended contact/temperature histories. The laboratory selects candidate identities/loadings/isomers; this pack selects none. A bulk exotherm without accessible catalyst or interface bonding fails the healing premise.

**Go:** F01–F09 raw evidence reviewed; formulation/processing/location/activity fixed; intended environment recorded; lead signs selection rationale and FINALIZED record. **No-go:** identity, composition, loading basis, activity or location unresolved, or leakage/incompatibility prevents use. Revise the candidate; do not borrow target kinetics.

## Allocate the study before fitting

Randomize specimen order within day/instrument/manufacturing blocks, blind image/failure classification and preserve acquisition IDs. Assign independent production batches to pilot, calibration and held-out groups before acquisition. Keep paired virgin/damaged/healed measurements within one role. Do not split frames, neighbouring points or repeated scans on one specimen across roles.

The proposed rupture pilot uses **three independently manufactured batches and six capsules per loading method per batch**, with two loading families (36 destructive tests). This is a feasibility/variance budget, not an adequate-sample guarantee for Weibull shape. Measure each capsule's geometry; use measured covariates rather than favourable post-hoc bins. If destructive sectioning prevents geometry on the same capsule, document and propagate that limitation.

After the pilot, choose counts from the prediction:

- Mean/ratio: pilot within-/between-batch variance and a declared CI half-width or meaningful effect/power target. The independent-normal approximation n ≈ (z·s/half-width)^2 is an initial budget only; pairing, batch effects and small samples change it.
- Failure probability/quantile: simulate the planned stress design with pilot scatter, censoring and random effects; fit the candidate likelihood and choose counts for predeclared interval width and coverage. Event-poor datasets can need more tests despite a large total count.
- Hold out entire batches. Withheld rates, temperatures, mixities and geometries test transfer only inside the declared environment. Repeat independent preparations, not only scans.

Freeze observable definitions, exclusions, censoring, split, fit objective, tolerances and extension rules in acceptance_plan.template.json. Current null thresholds/counts prevent fit readiness. Pilot observations may inform design but are not untouched validation.

## G1 — Paired geometry and rupture distribution

**Prerequisites:** G0 for target calibration; calibrated force/displacement/image/time/temperature; independently characterized matrix/shell rate response and contact fixture.

1. Measure outer/inner radius and shell thickness on each capsule using calibrated 3D imaging or a justified correlation if sectioning is destructive. Preserve segmentation, ellipticity/defects and shared-boundary covariance. Record liquid/gas occupancy and initial absolute pressure or flag its unverified assumption.
2. Record synchronized force–displacement–video in single-capsule compression, including preload/fixture compliance. Add an embedded-capsule tension/shear-sensitive loading family suitable for the material. Record rate, temperature, orientation, interface, contact/friction and unloading. Compression alone cannot identify universal tensile/shear strength.
3. Blindly classify shell rupture, interface/matrix debond, ambiguous/mixed event and no event, with initiation position/rupture geometry. Debond is a competing mechanism, not a shell failure. Retain exclusions with reasons.
4. Convert load to local shell tensor stress using measured geometry, constituent response, contact/friction and pressure. Independently verify conversion against elastic compliance and resolved deformations; propagate uncertainty. Force divided by an arbitrary area is insufficient. This pack requires the conversion record and runs no solver.
5. Compare physically justified tensile-principal-stress/energy and shear/interface criteria using likelihood and held-out event location/outcome. A weakest-link candidate needs a declared stressed shell domain/reference volume V0:

   H = integral_shell [max(sigma_eff(x),0)/sigma0]^m dV/V0; S = exp(-H).

   Effective stress/domain are assumptions needing discrimination. Mean compression force, modulus and deterministic strength are not sigma0.
6. Exact failures use event density; right censor at last survived load with S(bound); left censor with 1−S(bound); interval censor with S(lower)−S(upper). Preserve force bounds and uncertainty. Model competing rupture/debond outcomes where supported. A force-limit no-event is censored.

**Calibration:** joint geometry/covariance, constitutive response, stress conversion, failure law and parameter intervals with batch effects. **Held-out metrics:** event-load quantile error with censor-aware scores, probability calibration/log score or Brier score, interval coverage and rupture/debond/position classification. Bootstrap independent batches or use hierarchical inference; report finite-event/criterion/V0 sensitivity.

**Go:** geometry/stress conversion and mechanisms resolved; precision and held-out tolerances met. **No-go:** contact/model error dominates or event count cannot identify shape/scale; acquire discriminating tests.

## G2 — Rupture opening, release, wetting and finite volume

**Prerequisites:** image length/time/intensity-to-volume, balance/density and pressure calibration; measured wetting/rheology; G1 neck evidence. First separate transport from reaction with no catalyst and documented fluid/surface properties; never assume a surrogate is identical.

1. Trigger rupture in a registered capsule/crack region. Synchronize load, high-speed frames, pressure and slower front imaging. Select exposure/frame rate from a pilot that resolves onset/neck opening. Report temporal detection limit and interval-censored rupture times between frames.
2. Image neck radius/shape/length, residual reservoir, geometric gap, roughness dilation, contact patches and connected wetting area. Record signed mode partition, standoff and sliding. Separate geometric gap and effective hydraulic aperture. Calibrate 3D volume/out-of-plane information; projected area alone is insufficient.
3. Run proposed gap-low/gap-high × vented/sealed cells with a finite reservoir, then smooth closed II/III negative controls and rough/measured-open/mixed-opening cases. Measure gas occupancy/pressure; a rigid full reservoir cannot supply volume without replacement gas/compliance. Include known-gap positive controls. Pilot sets the actual gap/neck/temperature levels.
4. Measure advancing/receding angle on actual fractured epoxy with the chosen liquid and relevant surface age; track dynamic hysteresis. Independently measure density, tension and viscosity over temperature/age. Calibrate neck resistance separately so contact angle does not compensate for missing geometry.
5. At synchronized times measure initial liquid, reservoir, neck, crack, external inlet, collected outlet and separately uncollected external loss. Do not count collected outlet twice:

   r_m = m_initial + m_in − m_reservoir − m_neck − m_crack − m_out − m_external_loss.

   Preserve density/segmentation/balance uncertainty, evaporation/leakage blanks, lag and covariance. Independently close volume using measured phase densities and distinguish thermal expansion/polymerization shrinkage from missing mass. A zero front with blocked connectivity is valid.
6. After nonreacting geometry/wetting/release is identified, repeat selected cells with the active formulation and measure local flow arrest/gel. Track temperature and catalyst access; a stopped front alone does not prove gel.

**Calibration:** measured neck/reservoir/pressure response, connectivity, wetting/rheology and release law, identified separately. **Held-out:** released mass/front/connected-area histories, neck shape, conservation residual versus covariance-aware expanded uncertainty and interval coverage under withheld gap/vent/mixity histories. Use signed tolerances, not a universal mass percentage.

**Go:** budgets close within reviewed error; access controls agree; independent geometry/wetting identify parameters. **No-go:** unobserved loss, sealed-reservoir gas ambiguity or unknown connectivity; improve instrumentation before coupling cure.

## G3 — Induction, ROMP, gel and post-gel calibration

**Prerequisites:** G0; activity/contact/dissolution evidence; DSC heat/temperature/time and rheometer torque/gap/temperature calibration; core mass and thermal-stability envelope.

1. Acquire blanks/baselines and residual heat with traceable mass, pan/atmosphere and contact origin. Use at least three pilot-selected ramp rates and independent low/mid/high isothermal holds; reserve an intermediate T and changed temperature history for held-out tests. Measure sample thermal lag/exotherm; setpoint alone is insufficient.
2. Resolve induction, dissolution/activation and deactivation with timed contact/activity assays and spectroscopy. Compare pre-dissolved/homogeneous diagnostic controls with actual heterogeneous crack contact; do not transfer homogeneous induction directly.
3. Integrate baseline-corrected DSC with a chemistry-specific total-heat definition and residual scans; quantify reaction missed during insertion. Independently assign NMR/FTIR/Raman observables separating ring opening and network/crosslink changes, including response calibration/overlap uncertainty. Keep heat_conversion, romp_conversion and network_conversion distinct. If a state is unresolved, document that limitation rather than supply an invented number.
4. Measure viscosity versus T/conversion before gel in a validated shear/frequency range. Establish linear viscoelastic range, slip/evaporation controls and time resolution. Use independent preparations if sweeps are slow relative to cure. Measure G′/G″ at multiple frequencies; test an appropriate critical-gel signature (frequency-independent tan(delta), common power-law scaling) where accessible. Single-frequency G′=G″ is an operational crossover, not universal gelation.
5. Continue heat/spectroscopy/thermal measurements after the declared gel time. Do not clamp conversion at gel or interpret post-gel oscillatory response as Newtonian viscosity. Establish whether the intended ambient history produces a load-bearing network; heat conversion alone is not adhesion.
6. Fit nested kinetic structures jointly to heat, spectroscopy, activity and rheology. Separate T dependence, induction and contact/transport effects. Use scaled sensitivities/Jacobian rank, profile likelihood or posterior correlation, leave-one-T/batch-out checks and residual structure. One DSC ramp cannot identify every Arrhenius/autocatalytic/gel coefficient.

**Calibration:** identifiable formulation-specific reaction law, induction/activity/deactivation, heat/thermal response, pre-gel viscosity and declared gel/post-gel relation with uncertainty. Report identifiable combinations or a reduced model when separate rates are unidentifiable.

**Held-out:** full conversion histories, induction/gel-time error, pre-gel viscosity and prediction intervals, residual heat and independent post-gel conversion under withheld thermal/contact histories and batches.

**Go:** independent observables support structure and precision; held-out histories meet tolerances. **No-go:** lag, activity/dissolution or spectral-state confounding remains.

## G4–G5 — Bonding and separate I/II/III/mixed recovery

**Prerequisites:** G0–G3; explicit bulk/interfacial claim; suitable specimen/fixture, crack-front measurement and load/torque calibration; independently reviewed 3D partition/compliance method. Both ANSYS validation tracks remain deferred.

1. Use seven loading families: I, II, III, I–II, I–III, II–III and I–II–III. Establish virgin mechanics/front response first. Bulk epoxy, bonded-interface DCB and laminate delamination are distinct claims; check assumptions before transferring data reduction.
2. Proposed groups per family: capsule-free virgin matrix; target capsule-containing virgin; damaged/reassembled-unhealed; healed target; healed no-agent; healed no-catalyst; externally supplied selected-agent positive control. Pair virgin→damaged→healed on a specimen only with documented crack extension/path/remaining ligament; use matched specimens when retesting changes the claimed region. Keep pairs within one role/batch.
3. **I:** suitable bulk/interface opening specimen, compliance/energy versus crack length, front/constraint/path. **II:** shear-dominated fixture, sliding, contact force, gap/roughness; matched normal-load reassembled/no-reactant controls quantify debris/interlock/friction. **III:** torsion/anti-plane candidate with torque/rotation and full-front partition; inspect twist/facets, parasitic I/II, unintended cracks and distributed damage. Torsion alone does not prove III.
4. Record signed KI/KII/KIII and GI/GII/GIII along the front at initiation/growth, dimensions, modulus/Poisson ratio, loads/torque, fixture compliance, crack length and fields. Predeclare parasitic-mode limits from uncertainty and interaction-law sensitivity. If failed, report measured mixed loading. No universal purity threshold is supplied.
5. During healing record registry, gap/contact force, T/time, liquid access, active-catalyst availability and bonded-area continuity. Register the same region before rupture/release/gel/retest; map adhesive/cohesive path. Wetted area does not establish bonded area.
6. Report GIc,h, GIIc,h and GIIIc,h separately for accepted pure families; mixed tests report Gc,mixed at measured signed mixity. Separate initiation and propagation. For j=I/II/III report eta_G,j=Gjc,h/Gjc,v, Gjc,damaged, absolute change and optionally (G_h−G_d)/(G_v−G_d) with explicit baseline and paired covariance. Investigate ratios above one/path changes; do not cap or copy I recovery to shear.
7. Fit three independent pure-mode/interface laws before the interaction surface. Choose pairwise/ternary cells to discriminate that surface; reserve interior mixities, cure histories and separate geometry/batch for prediction. Separate friction/contact from chemical cohesive work.

**Calibration:** independent pure-mode/cohesive relations versus cure/bonded state and a supported mixed law with intervals. **Held-out:** initiation/growth energy, force/torque-displacement, front/path, bonded area and recovery ratios under withheld mixity/time/geometry.

**Go:** mode partition and friction/damage controls accepted, bond continuity demonstrated and held-out precision/coverage met. **No-go:** III cannot be isolated, friction dominates, path invalidates pairing or bonding is absent. Report actual mixity/absolute energies and leave unavailable pure-mode parameters OPEN.

## Release evidence

Preserve immutable raw files/hashes, certificates, preprocessing versions, unit conversions, censor bounds, exclusions and uncertainty/covariance. Review imports and scientific gates separately. A schema pass, synthetic test, calibration fit or solver agreement does not establish independent validation. Unlock held-out data only after model/parameters and decision rules freeze; retain failures and model revisions as a new validation cycle.
