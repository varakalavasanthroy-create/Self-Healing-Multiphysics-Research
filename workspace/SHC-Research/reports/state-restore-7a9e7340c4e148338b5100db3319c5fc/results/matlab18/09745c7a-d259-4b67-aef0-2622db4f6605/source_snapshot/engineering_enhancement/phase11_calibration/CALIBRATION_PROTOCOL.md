# Parameter identification and independent validation protocol

The existing mathematical model is retained. This document defines inference and evidence handling; it does not report measurements, fit values or target validation.

## WP1 — PMMA mechanics and failure statistics

Measure diameter/thickness/defect maps on the same capsules used in loading. Record actual matrix cure/storage, temperature, loading rate, core condition and capsule position. Treat microcompression as an inverse contact problem: peak force is not tensile strength. Verify the force-to-local-stress conversion before fitting failure statistics.

Keep V0 fixed to the declared nominal reference convention. For capsule j with load F, calculate its own nonuniform hazard Hj(F;sigma0,m), using actual geometry and volume quadrature. Fit positive sigma0 and m with explicit event/censor contributions: exact rupture contributes Hj'(F) exp(-Hj(F)); right censor contributes exp(-Hj(Fmax)); interval rupture contributes exp(-Hj(Flo))-exp(-Hj(Fhi)). These likelihoods require the specified load path and monotone cumulative failure model. Loading reversals/time damage require a separately justified model.

Do not independently fit V0 and sigma0: their scale is confounded in the existing law. Include batch variation only if supported by independent batches. Report parameter covariance/profile likelihood and uncertainty in stress conversion. Debonding is a competing event, not automatically noninformative shell censoring. Use cause-specific/competing-risk analysis or a justified conditional dataset; record the excluded claim if the chosen law cannot represent the data.

Processing survival is a separate measured constraint. A capsule that ruptures readily under a crack load may fail during mixing/cure. Do not obtain processing survival from a capsule volume cap.

## WP2 — Activation and crack/capsule interaction

Observe the incident crack, shell and interface together. Classify intact encounter, shell rupture, debond, deflection, through-capsule propagation and a connected core-to-crack path. Record uncertainty and a blinded classification protocol. The current intact local-tensor solution supplies an initiation candidate; it does not propagate the crack or create a release hole.

Distinguish global matrix stress, local incident crack stress and shell principal stress. The current failure-quantile extrapolation above matrix KIc cannot be calibrated by treating the crack as stationary at that load. First determine whether actual advancing cracks activate capsules, then evaluate the local approximation against that observation. A resolved fracture/contact calculation may become necessary, but ANSYS remains deferred.

## WP3 — Release, wetting and finite supply

Start with nonreacting liquid of the actual selected formulation/phase. Independently measure viscosity, wetting, full gap, neck and gas/vent condition; avoid fitting all of these from one front trace. A front history often identifies only a combined hydraulic mobility. Check released plus retained liquid and losses against initial core volume using an independent ledger.

Fit a neck/access relationship only if the observed opening is resolved and the assumed resistance law describes it. If short-hole entrance, changing gap, trapped gas or fluid-structure response dominates, record model discrepancy instead of absorbing it into an artificial viscosity. A measured grade-specific viscosity does not establish reactive chemorheology.

Do not count the rupture probability twice. Expected core-breach opportunity and conditional-on-connected-rupture filling are different observables. Report encounter, rupture, access, retained volume and wetted area separately wherever observed.

## WP4 — ROMP and rheology

Select formulation first. Record endo/exo fraction within DCPD separately from total feedstock purity; record catalyst total loading separately from surviving accessible activity and phase basis. Retain concentration and time units explicitly.

Fit multiple conversion and temperature histories with independent activity information. In the simplest current first-order case, conversion identifies kp*ca, not kp and ca separately. Network evolution, activation delay and deactivation can also trade off. Evaluate sensitivity-Jacobian rank, parameter correlations and profile likelihood; report identifiable combinations if individual constants remain unresolved.

Use independent heat/spectroscopic conversion, network-sensitive information and multifrequency rheology. A single gel time cannot identify the full ROMP and viscosity model. Do not force heat conversion equal to load-bearing network state. Confirm gel definition and fit the pregel viscosity domain; continue reaction observations after gel. If observed mechanisms violate the candidate law, report lack of fit and propose a separately versioned model-form review.

The isothermal analytic fixtures are software checks. Literature from another catalyst, grade, concentration or thermal history is a prior/comparator with a transfer caveat, not a target calibration trace.

## WP5 — Mode-dependent recovery

Obtain separate virgin/healed energies in I, II and III, with measured mode partition and paired/matched conditions. Include damaged/reassembled, no-agent, no-catalyst and suitable positive controls to quantify friction, closure and chemical bonding. Torsion alone does not demonstrate pure III; report actual mixity when a clean mode cannot be established.

Identify wetted/bonded area separately from energy increments and adhesion efficiency. A single endpoint identifies a product of these terms, not all parameters individually. Use independently measured area/cure states and multiple histories to constrain that product. Fit pure modes first, then test mixed histories that were withheld. Do not substitute Mode-I values for unmeasured II/III values.

Report etaG=Gc,healed/Gc,virgin using critical fracture energy, not the applied subcritical G. When reporting toughness recovery, use the corresponding elastic-modulus ratio; etaK is not generally equal to etaG.

## Uncertainty, acceptance and held-out independence

Use the existing acquisition schemas and acceptance-plan template. Preserve raw hashes, SI conversions, instrument calibration/uncertainty, geometry/load covariance, censoring, exclusions and the experimental unit. Frames within one test are repeated observations, not independent capsules. Freeze pilot/calibration/held-out roles at manufacturing-batch level, keeping paired states together.

Derive sample sizes and acceptance limits from pilot variability and intended predictive precision. No universal count or numerical threshold is entered here. Freeze these choices before fitting/evaluating held-out data. Fit calibration observations only; keep held-out identities and outcomes locked until preprocessing, model version, parameters, uncertainty method and tolerances are fixed.

Evaluate probability/quantile accuracy for rupture; mass/front/time and volume closure for transport; full conversion/viscosity/gel histories for cure; and mode-specific energies, area and recovery for mechanics. Include prediction intervals and batch variation. Report failed targets and exclusions. Do not repeatedly tune against the same held-out observations and continue calling them independent validation.

## Model and release decisions

Store each fitted candidate with model/source hashes, formulation ID, raw-data/assignment hashes, fitted quantities and units, covariance/profile intervals, identifiability status, fit residuals and applicability bounds. A candidate is CALIBRATED only for supported outputs and conditions. Other stages remain OPEN.

Keep import success, mathematical verification, calibration, scientific review and held-out validation as separate statuses. Preserve the 53+16 tests. A future calibrated behavior change needs meaningful added tests; no new calibration-physics test is fabricated before real parameters/data exist. A laboratory reviewer must review the evidence; this preparatory package does not sign those gates.
