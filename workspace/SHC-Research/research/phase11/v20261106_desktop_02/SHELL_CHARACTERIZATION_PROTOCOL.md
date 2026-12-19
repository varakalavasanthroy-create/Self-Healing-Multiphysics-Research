Execution: `phase11_2fa4ec99-73e1-40cb-a4de-e9fc44bfa2e2`. Prepared: 2026-11-06T13:50:40.489328+00:00. MATLAB actual: 26.1.0.3346908 (R2026a) Update 5; historical baseline: 25.1.0.2973910 (R2025a) Update 1. Python: standard library. Input configuration: Frozen formal connected_consistent; OPEN PMMA/DCPD/epoxy target; synthetic inference/planning fixtures only.

# WP11.1 target PMMA shell characterization protocol

## Specimen preparation and traceability

First lock epoxy resin/hardener/cure, PMMA synthesis/composition/process, DCPD lot/grade/composition/inhibitor, storage and actual mixing/cure history. Maintain unprocessed, handled, epoxy-processed and stored groups. These are planned groups, not completed specimens. Use independent capsule production batches. Register each capsule ID and paired diameter/thickness/flaw map; associate destructive sections/fractography with its load trace. Document selection bias, rejected capsules and loss during preparation.

For microscopy, calibrate scale/magnification, tilt and section orientation. Record coating/vacuum/sectioning/core-loss artifacts. Thickness from a single convenient micrograph is not a distribution or automatically paired with an earlier diameter group. Use repeat/blinded segmentation and retain raw images and masks. Determine required resolution from the smallest defect/thickness feature relevant to the tested hypothesis; no universal pixel size is prescribed.

## Instrument-to-observable map

| Instrument | Observable | Qualification and limitation |
|---|---|---|
| Optical microscopy/SEM | Paired dimensions, morphology, flaws and postfracture cause | Calibrate scale and segmentation; account for orientation, coating and preparation damage. |
| TEM where necessary | Features unresolved by SEM | Use only when the claim needs it; thin-section damage and lost core are documented. |
| AFM/profilometry | Surface shape/roughness and local mechanical comparator | Tip shape, compliance, adhesion and contact area matter; local indentation does not directly establish capsule tensile rupture. |
| FTIR | Shell/core chemical identity and changes | Assign background/bands against actual lots; do not infer mechanical Weibull parameters from spectra. |
| DSC | Transitions/thermal history and compatible chemistry evidence | Qualified mass, temperature and baseline; distinct from strength. |
| TGA | Composition/stability comparator | Qualified mass/temperature and interpretation of overlapping losses; not a failure law. |
| Single-capsule compression | Force-displacement, contact deformation and failure bracket | Force/displacement/frame compliance, drift, contact/friction, fluid pressure and leakage must be qualified. |
| Qualified micromechanical tensile/interface geometry | Mechanism-sensitive failure/adhesion evidence | Establish stress field, geometry and observed failure mode before treating a reduced value as tensile strength or fracture energy. |

## Elastic modulus, Poisson ratio, yield and fracture

Use small-deformation loading/unloading for an elastic/contact model within its verified range. Test whether E,nu,thickness/contact/core pressure can be separated using the available observables. Inspect the weighted sensitivity/Jacobian rank; if not identifiable, measure geometry/nu independently or retain explicit transfer uncertainty. Do not independently fit every unknown from one curve.

Separate permanent deformation/yield, buckling/contact instability and actual shell discontinuity. Define any proof-stress/yield criterion before reduction rather than imposing a generic bulk criterion. Record fracture location and load bracket; do not substitute a bulk PMMA yield value for capsule failure statistics. Compare a matched bulk PMMA witness only as a material/process comparator, not an equivalence assumption.

Measure loading-rate and temperature dependence over the intended use domain after pilot range checks. Preserve actual rates and capsule temperature, not just actuator settings. Residual stress needs an independently justified release/deformation observable and inverse model. Surface images alone do not quantify it. Shell/matrix adhesion and liquid-core/shell interaction need distinct operational definitions; an inviscid liquid boundary is not automatically a solid cohesive interface with a measurable Gc.

## Repeatability, uncertainty and pilot

Retain uncertainty components for force, displacement, compliance, drift, timing, radius, local thickness, section orientation, segmentation, temperature, rate and stress-model discrepancy. Keep coverage factors/distributions and covariance, especially paired D/t and common calibration error. Instrument resolution is not the entire uncertainty budget. For a reduction y=f(x), first-order propagation is u_c²(y)=J Sigma_x J^T plus a separately justified model-discrepancy contribution. Use nonlinear propagation when the local approximation fails.

Use independent batches, repeat calibration checks and repeat/blinded reductions. Determine specimen counts after a pilot characterizes variation, censoring, competing outcomes and instrument capability. Replicate frames are not replicate capsules. No instrument availability or numerical uncertainty has been supplied, so these remain OPEN.
