"""Assemble versioned Phase11 reports from actual records; never invent observations."""
import csv
import datetime
import hashlib
import json
import math
from pathlib import Path

PACKAGE=Path(__file__).resolve().parent
ROOT=PACKAGE.parents[2]
BASE=ROOT/'imports/analytical-9e20085dd0f6/engineering_enhancement'


def main():
    meta=json.loads((PACKAGE/'RUN_CONTEXT.json').read_text())
    output=max((PACKAGE/'executions').glob('exec_*'),key=lambda p:p.stat().st_mtime)
    record=json.loads((output/'execution.json').read_text())
    independent=json.loads((output/'independent_phase11_checks.json').read_text())
    assert record['status']=='SOFTWARE_CHECKS_PASSED_PREPARATION_ONLY' and independent['status']=='PASSED'
    stamp=(f"Execution: `{meta['execution_id']}`. Prepared: {meta['created_utc']}. "
           f"MATLAB actual: {record['matlabVersion']}; historical baseline: {meta['historical_matlab']}. "
           f"Python: standard library. Input configuration: {meta['input_configuration']}.\n\n")

    def write(name,text):
        (PACKAGE/name).write_text(stamp+text.strip()+'\n',encoding='utf-8')

    def table(name,rows):
        augmented=[dict(**row,execution_id=meta['execution_id'],created_utc=meta['created_utc'],
                        software_version=record['matlabVersion'],input_configuration=meta['input_configuration']) for row in rows]
        with (PACKAGE/name).open('w',newline='',encoding='utf-8') as stream:
            w=csv.DictWriter(stream,fieldnames=list(augmented[0]));w.writeheader();w.writerows(augmented)

    priorities=[
        dict(unknown='A',question='PMMA target shell failure statistics',priority='CRITICAL',
             known='Intact elasticity and conditional volume hazard verified; n-octadecane/PMMA comparator only',
             missing='Paired target geometry, cause-classified failure/censor data, stress-map qualification, batch/rate/temperature uncertainty',
             experiment='Registered PMMA/DCPD capsule geometry, microcompression/contact qualification and mechanism-sensitive failure tests',
             inverse='sigma0 and m at fixed V0 after stress mapping is qualified; E only with identifiable contact/geometry inputs',
             acceptance='Adequate pilot-supported precision and independent-batch prediction; no bulk-yield substitution'),
        dict(unknown='B',question='Activation by propagating epoxy cracks',priority='CRITICAL',
             known='Formal fixed-crack median rupture extrapolation exceeds matrix initiation',
             missing='Crack/capsule path, rupture/debond cause, neck and liquid connectivity histories',
             experiment='Matched precracked epoxy specimens with synchronized load/crack/capsule/liquid imaging; 3D subset if surface view is ambiguous',
             inverse='Conditional activation/access only after observation and path selection are modeled; not direct from fixed-crack Pf',
             acceptance='Resolved event classification and independent crack-path/activation comparison'),
        dict(unknown='C',question='Actual DCPD wetting and delivery',priority='CRITICAL',
             known='Finite-supply static-slit equations verified; one grade-specific viscosity comparator',
             missing='Actual grade, phase, viscosity/tension/dynamic wetting, neck/vent/retention and nonoverlapping mass balance',
             experiment='Lot-identified liquid, qualified rheometry/tensiometry/goniometry and imaged crack-filling/retention experiments',
             inverse='Transport resistance/access only with independently constrained properties and geometry',
             acceptance='Matched time/front and mass data; supply opportunity is not filling or bonded area'),
        dict(unknown='D',question='Actual ROMP kinetics and rheology',priority='CRITICAL',
             known='Mathematical ROMP/network fixtures verified; no target catalyst selected',
             missing='Approved grade/catalyst/activity/location plus independent conversion/network/viscosity and temperature histories',
             experiment='Approved formulation; DSC/FTIR and rheology with documented baselines, induction origin and independent thermal histories',
             inverse='Identify only supported rate/activity combinations; assess Jacobian rank before intrinsic-rate claims',
             acceptance='Measured conversion/network/gel/rheology with held-out batches; no fixture gel time adopted'),
        dict(unknown='E',question='Mode I II III fracture recovery',priority='CRITICAL',
             known='Separate critical-energy ratio definitions and candidate area/cohesive closures',
             missing='Matched virgin/damaged/healed critical energies, friction/mode purity, area/adhesion and cure-dependent stiffness',
             experiment='Qualified mode-specific fracture geometries, precracks and matched environmental/loading/healing histories',
             inverse='Recovery/adhesion closure only when area and critical-energy data separate parameter products',
             acceptance='Independent mode-by-mode held-out comparisons; no unsupported overall recovery number'),
    ]
    table('CALIBRATION_PRIORITY_MATRIX.csv',priorities)
    sources=[
        dict(id='PENG2020',title='Microcompression Method for Determining the Size-Dependent Elastic Properties of PMMA Microcapsules Containing n-Octadecane',
             publication='Peng et al.; Langmuir 36 (2020), 5176-5185',doi='10.1021/acs.langmuir.0c00399',
             locator='Archived extraction p5181/Fig5 modulus; p5180/Fig3c geometry; p5182 FE constitutive inputs',
             material='PMMA shell / n-octadecane core; not DCPD',access='Publisher 403; primary uploaded extraction reviewed, no fresh PDF certification',
             use='Elastic/contact method comparator; no transfer of target strength statistics',url='https://pubs.acs.org/doi/10.1021/acs.langmuir.0c00399'),
        dict(id='SHELL94',title='Dicyclopentadiene 94% Cargo Handling Sheet',publication='Shell; revision7; 12 May2023',doi='NOT_APPLICABLE_MANUFACTURER',
             locator='Printed p2 physical-properties table; locally rendered and visually inspected',material='Named 94% commercial reference grade',
             access='Fresh primary PDF saved with hash',use='Grade/temperature-specific comparator, not target formulation',
             url='https://www.shell.com/content/dam/shell/assets/en/business-functions/product/chemical/documents/v1/chs-dicyclopentadiene-94-pct-rev-7.pdf'),
        dict(id='MCDONALD2019',title='Tracking capsule activation and crack healing in a microcapsule-based self-healing polymer',
             publication='McDonald et al.; Scientific Reports9 (2019),17773',doi='10.1038/s41598-019-54242-7',
             locator='Archived F17 text figures/results; fresh PubMed abstract, PMID31780720; full-text page review blocked',
             material='UF capsules with epoxy/solvent in epoxy, not PMMA/DCPD',access='Fresh primary-article abstract and archived extraction; PMC/browser challenge',
             use='Time-resolved 3D observation strategy; no activation-distance threshold transferred',url='https://pubmed.ncbi.nlm.nih.gov/31780720/'),
        dict(id='KELLER2006',title='Mechanical properties of microcapsules used in a self-healing polymer',
             publication='Keller and Sottos; Experimental Mechanics46 (2006),725-733',doi='10.1007/s11340-006-9659-3',
             locator='Primary-author institution abstract; archived F30 extraction; full-PDF location not freshly checked',
             material='Poly(urea-formaldehyde) shell, different shell chemistry',access='Institutional author publication record and archived extraction',
             use='Single-capsule compression methodology and material-transfer warning',url='https://experts.illinois.edu/en/publications/mechanical-properties-of-microcapsules-used-in-a-self-healing-pol/'),
        dict(id='MAULDIN2007',title='Self-healing kinetics and the stereoisomers of dicyclopentadiene',
             publication='Mauldin et al.; J R Soc Interface4 (2007),389-393',doi='10.1098/rsif.2006.0200',
             locator='Fresh full-text sections2.1-2.5; figures2-5; printed figure-page mapping not checked',
             material='UF/DCPD in Epon828/DETA with protected catalyst; not target PMMA formulation',access='Fresh primary full text',
             use='Composition/activity/dissolution and recovery-definition context; no catalyst or constants selected',url='https://pmc.ncbi.nlm.nih.gov/articles/PMC2359848/'),
    ]
    table('SOURCE_REVIEW.csv',sources)
    papers=list(csv.DictReader((BASE/'PAPER_REVIEW_MATRIX.csv').open(encoding='utf-8-sig')))
    for row in papers:
        row['current_review_scope']='Historical applicability screening retained; not fresh complete-PDF re-review'
        if row['F_ID'] in ('F17','F26','F30'):
            row['current_review_scope']='Targeted current scope review; see SOURCE_REVIEW.csv for access/locator limits'
    table('PAPER_APPLICABILITY_REVIEW.csv',papers)
    failures=list(csv.DictReader((PACKAGE/'FAILURE_MODE_CLASSIFICATION.csv').open(encoding='utf-8-sig')))
    for row in failures:
        row.pop('execution_id',None);row.pop('created_utc',None);row.pop('software_version',None);row.pop('input_configuration',None)
    if not any(r['class_id']=='Y0' for r in failures):
        failures.append(dict(class_id='Y0',event='Shell yield buckling or contact collapse',minimum_evidence='Unloading/reloading and geometry evidence distinguish permanent deformation or instability from fracture',measurement_record='Load displacement contact geometry and postmortem shell integrity',interpretation='Not automatically a tensile rupture event or an independent shell-survival censor'))
    table('FAILURE_MODE_CLASSIFICATION.csv',failures)

    write('PROJECT_INSPECTION.md',r'''
# Existing project inspection and baseline reconciliation

The original ZIP hash is `9e20085dd0f66244d8d9723be20bee3aefc86f1f59badbcbbe4ab70fb82a5913`. Its preserved import contains 1,218 retained files and 207 MATLAB files. Inventory covers every retained file; semantic inspection concentrates on active equations, configuration, connected calculation, formal checks and inference. This is not certification of every historical calculation or every paper.

The original archive has governance/literature/audit/architecture folders, MATLAB implementation and computational evidence, solver preparation, uncertainty/design handovers, an agent package, analysis, engineering_enhancement, images, presentations and research extracts. See PROJECT_FILE_INVENTORY.csv and MATLAB_FUNCTION_INVENTORY.csv for exact paths and hashes.

Read/reconciled inputs are the formal VERIFICATION_PLAN.md; connected_assessment/SCIENTIFIC_AUDIT.md and PARAMETER_REGISTER.csv; PAPER_REVIEW_MATRIX.csv; priority_validation/audit/INDEPENDENT_MECHANICS_AUDIT.md; actual connected source; intact mechanics/hazard and inference interfaces; and formal raw test/scalar/design records. The protected manifest covers 1,418 pre-existing import/working-MATLAB/driver files.

The named run_c9e315ec-c470-4c95-b927-1bf1101fa23e exists. Archived R2025a records show framework53/53 and independent16/16 with no failed/incomplete cases, four connected groups, 1,350 scalar/history/dimension/design checks, 27 feasible designs across12 geometries, five Pareto rows, and relative hazard-refinement difference3.768883192e-5 (0.003768883192%). Target calibration remains OPEN. These are authentic saved records, not newly executed R2025a tests.

Use connected_consistent at a=0.1m, Y=1 and gross area=1e-5m2. The older connected dashboard/register contains an a=0.001m illustrative fixture; it remains intact and is not the formal specimen. The new register explicitly identifies the 0.1m formal fixture. Neither area nor Y alone defines an actual qualified fracture specimen: width/thickness, crack geometry, compliance and plane condition must be supplied.

The formal endpoint is D=50um, t=4um, n=1e12/m3, phi=0.06544984695, Pf_nominal=0.0004292072010, nominal capacity=4.136230144e-5 and strong-shell endpoint capacity=3.351059793e-7. The new desktop's earlier 18-phase demonstration used a different finite grid and model assumptions; it does not replace this formal baseline.

No original PDFs were in the transferred ZIP. There are 39-paper indexes and extracted text with laptop paths. The paper matrix retains original review-depth limitations. One manufacturer PDF was retrieved and rendered during this phase; blocked publisher requests are recorded. No uploaded dataset of target capsule failure, actual liquid wetting, ROMP or matched fracture recovery was found.

Desktop runtime is R2026a Update5 with base MATLAB. The original R2025a source is preserved. Fresh regressions use the explicitly separate desktop portable working copy:51 framework checks pass and two original optimizer checks are excluded for absent toolboxes, plus16 independent mechanics,6 prior inference,11 prior phase-tool and2 kernel checks. A portable pass is not represented as a new complete53/53 R2025a run.

ANSYS remains deferred. No FEA, CFD, catalyst selection, material acquisition or laboratory experiment was performed.
''')
    write('EXPERIMENTAL_PARAMETER_IDENTIFICATION.md',r'''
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
''')
    write('SHELL_CHARACTERIZATION_PROTOCOL.md',r'''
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
''')
    write('WEIBULL_CALIBRATION_PROTOCOL.md',r'''
# WP11.2 rupture likelihood, reference convention and inference

The estimator is a byte-identical copy of the already verified Phase11 function. Governing shell/hazard equations, ROMP fixtures and historical tests are not edited. Inputs have one row per independent capsule: identity, event class, exact/bracket/max-survival loads [N], reference load [N], reviewed pre-failure principal tensile stress samples [Pa] and physical quadrature weights [m³].

For a justified proportional elastic stress map, with fixed V0:

H_j(F)=sum_q (w_jq/V0) [s_jq F/(sigma0 F_ref,j)]^m,
S_j(F)=exp(-H_j(F)), H'_j(F)=m H_j(F)/F.

The log-likelihood contributions are:

- Exact rupture at F>0: log(m)+log(H_j(F))-log(F)-H_j(F).
- Survived to maximum force Fmax: -H_j(Fmax).
- Rupture bracket (Flo,Fhi]: log(exp(-H_j(Flo))-exp(-H_j(Fhi))).

The implemented interval branch uses stable expm1/log-domain evaluation, not subtraction of nearly equal probabilities. H is dimensionless because w/V0 and s/sigma0 are dimensionless. H' and the exact-event density have units N^-1; compare likelihoods using consistent force units. Right/interval probabilities are dimensionless.

Use interval observations when timing/imaging brackets failure. Do not convert a bracket to a spurious exact measurement. Surviving capsules require confirmed intact observation and a recorded maximum load; disappearance/undetected rupture/force-drop ambiguity cannot automatically become independent censoring. Debond, shell yield/contact collapse and crack deflection may be competing events. A reviewed observation/competing-risk model is required before pooling them into a shell likelihood.

## Fixed V0 and size dependence

The formal nominal reference is V0=1.0754141501457557e-14m³. It is a declared convention. Fit sigma0,m at that reference; do not fit V0 as a third strength parameter. If V0 changes to c*V0, the equivalent sigma0 becomes sigma0*c^(-1/m). A new MATLAB regression checks this invariance. Integrating physical shell volume already supplies the size effect: an additional size multiplier would double-count it.

Record each capsule's paired geometry/stress map. Test geometric similarity/load-path assumptions before treating stress as proportional to force. Contact, fluid confinement/cavitation, yield, rate effects and evolving damage can invalidate that mapping. A concentric capsule loaded by a uniform incident tensor is not the same boundary-value problem as a capsule compressed between plates. Qualify a suitable contact/stress reduction; no new FEA is run here.

## Fitting, uncertainty and alternatives

The existing estimator uses positive log parameters, nonuniform log-sum-exp hazard and deterministic multiple starts. Its m window[0.05,200] and scale guards are numerical boundaries, not measured PMMA ranges. Nonconvergence is an error. At least two observed failures permit a trial two-parameter fit, but do not establish statistical adequacy. All-censored input cannot identify a finite unrestricted scale/shape law; the new test rejects such fitting.

Before inference, review formulation/raw-file hashes, instrument reduction, stress mapping, cause classification, batch dependence and calibration versus held-out assignment. Inspect likelihood profiles/curvature and sensitivity, boundary fits and parameter correlation; do not infer confidence intervals solely from optimizer convergence. Use batch-aware bootstrap/profile procedures and geometry/stress measurement-error propagation justified by the pilot. Prespecify success/failure diagnostics.

Assess the two-parameter weakest-link hypothesis using censored likelihood, fracture locations, size/thickness/loading-rate dependence and independent-batch prediction. A uniform peak-stress whole-volume approximation differs from integrated nonuniform hazard; compare observables and actual stress maps. Consider lognormal or another failure distribution only when data and mechanisms justify it; use the same event/censor likelihood and held-out criteria. Extra parameters require identifiable information, not merely a lower training error. No alternative distribution is selected in this package.

The reported sigma0 is a characteristic distribution parameter at V0, not bulk yield stress or a deterministic strength. Separate processing survival and crack-activation tests remain necessary.

See CAPSULE_COUNT_PLANNING.md for the explicit idealized confidence/power illustration and the pilot-driven real design protocol. No target count or target fit is produced.
''')
    write('CAPSULE_COUNT_PLANNING.md',r'''
# Statistical capsule-count planning without a universal N

The executable `phase11PlanningStudy.m` supplies an asymptotic diagnostic for an ideal independent, identical uniform-stress Weibull sample with every failure observed exactly. It is not the sample-size model for actual nonuniform capsule stress, mixed censoring, competing events or batches. m=4 and a two-group20% scale contrast are declared planning fixtures, not measured effects.

Let eta=log(sigma0/1Pa), kappa=log(m), z=(sigma/sigma0)^m. Under the ideal complete-data Weibull law, z~Exp(1). Scores are s_eta=m(z-1), s_kappa=1+(1-z)log(z). Taking expected score products gives per-observation information:

I = [[m², m*(gamma_E-1)], [m*(gamma_E-1), pi²/6+(1-gamma_E)²]],

where gamma_E is Euler's constant. Approximate covariance is I^-1/N. Thus Var(log(m_hat))≈6/(pi²N). Positive log-coordinate interval width is exp(z_0.975*SE)-1; it is not an exact small-sample confidence guarantee. Independent Python integrates score outer products against the transformed exponential density and checks all three information entries and all table rows.

For two independent groups of equal N, under the same ideal m and asymptotic variance v_eta, the declared log-scale contrast has delta=log(1.2)/sqrt(2*v_eta). The normal two-sided power illustration is 1-Phi(z_0.975-delta)+Phi(-z_0.975-delta). The output table spans20,40,80,160,320 complete failures per group. It selects no N. Censoring or batch losses must not be handled by casually dividing this N by an assumed event fraction.

For the actual experiment:

1. Run a qualified pilot across independent PMMA/DCPD batches and relevant diameter/thickness, thermal/rate/process conditions. Preserve all causes, survivors and imaging brackets.
2. Prespecify target quantiles/probability differences, precision/coverage, intended effect, failure/identifiability tolerance and eligible validity domain. These choices remain null in PILOT_DESIGN.template.json.
3. Simulate candidate numbers of batches and capsules using pilot-supported geometry/stress uncertainty, batch dependence, censoring, competing events and acquisition resolution. Refit the intended likelihood for every replicate and report failed fits.
4. Estimate bias, interval coverage/width and power with Monte Carlo uncertainty; use batch-aware resampling/hierarchical modelling as justified. A bootstrap of camera frames is invalid.
5. Select a feasible design only when preregistered criteria hold across plausible pilot scenarios. Confirm against independent batches before a target strength law is accepted.

No pilot was supplied, so target count, parameter confidence intervals and experimental power are OPEN. The generated table is an analysis of assumptions, not an instruction to test a universal number of capsules.
''')
    write('CRACK_PROPAGATION_ACTIVATION_PROTOCOL.md',r'''
# WP11.3 crack propagation and capsule activation

The formal median capsule quantile exceeds matrix crack initiation. A fixed crack therefore cannot simply remain fixed while increasing load to that quantile. This is an admissibility failure of that extrapolation, not proof that a growing crack can never rupture a capsule. Crack advance changes distance, orientation, loading, contact and competing paths.

Select and document an actual qualified precracked epoxy specimen, including thickness, width, notch/precrack, crack length, compliance and mode content. Y=1 and gross-area conversion alone are not a specimen qualification. Match unmodified matrix, capsule-containing matrix and relevant process/history controls. Record actual local capsule geometry and position before loading.

Synchronize force/displacement, crack-tip position/opening and capsule/liquid observations. Choose field of view, spatial resolution and temporal/load bracket from pilot event scales and the40um-class nominal working geometry, not from a literature150um activation distance. Surface microscopy/DIC may not resolve subsurface shell/debond events; use a registered3D/tomography subset or classify them unresolved. Retain raw images and segmentation thresholds/detection limits.

For each encounter, track matrix initiation/propagation, shell integrity, shell rupture, interface opening, deflection/penetration and subsequent connected release separately. A force drop, a capsule near the crack or a dark image region does not uniquely identify shell fracture. Use FAILURE_MODE_CLASSIFICATION.csv with blinded repeated classification and disagreements retained. Confirm neck/connection, released and retained liquid rather than assuming the entire core is delivered.

Reduce load-to-stress only inside the validated pre-failure mapping domain. A changing crack invalidates a fixed geometry transfer unless independently justified. Estimate conditional activation/access with actual path histories, competing-risk and detection assumptions. Shell rupture does not alone establish liquid access, and nondetection does not alone establish zero release.

No new spatial FEA is recommended merely for presentation. A verified fracture/contact calculation may become justified if qualified observations show a specific path/contact/neck discrepancy that the intact local model cannot explain. ANSYS remains deferred. Current deliverable is an observation protocol and admissibility analysis, not a coupled propagation result.
''')
    write('EXPERIMENTAL_MEASUREMENT_ROADMAP.md',r'''
# Measurement roadmap and Phase11 acceptance

1. Lock material identity and process records; establish instrument availability, qualified lab procedures and raw-data/uncertainty conventions. No catalyst or loading is chosen here.
2. Establish paired target capsule morphology, geometry and small-deformation mechanical/contact response. Compare matched bulk PMMA and n-octadecane/PMMA literature only as comparators.
3. Acquire cause-classified capsule failure/survival/bracket data and justify the relevant stress mapping. Run the batch/rate/temperature pilot and set precision/interval/power criteria before expanding sample counts.
4. In parallel, observe actual epoxy crack paths, capsule activation and connected liquid release. The crack-propagation evidence is essential because the static50% quantile is beyond matrix initiation.
5. Confirm actual DCPD lot/phase and characterize viscosity/tension/wetting, neck/vent/retention; prepare a nonoverlapping mass ledger. This supports entry to Phase12, not an automatic completion claim.
6. Only after formulation approval, obtain compatible conversion/rheology data for later Phase13. Prepare matched mode-specific fracture groups for later Phase14; maintain independent held-out lots.

All numerical measurement uncertainties, instrument availability and sample counts remain OPEN until calibration certificates and pilot observations exist. Templates contain headers/nulls, not invented instrument data. Reserve held-out specimens/batches before fitting. Save force/time/image synchronization, geometry/temperature/rate/process history, cause labels, raw hashes and exclusions.

Phase11 preparation can be accepted when the baseline is preserved, literature-transfer boundaries are clear, the identification matrix and protocols are complete, and verified inference/planning tools exist. Phase11 target identification cannot be accepted without the actual evidence above. The current package meets preparation checks only and stops before Phase12.
''')
    write('PROJECT_ROADMAP.md',r'''
# Research roadmap and stop gate

| Phase | Current research acceptance state | Required next evidence |
|---|---|---|
| 11 | Preparation/software verified; target identification OPEN | Finalized target/process; paired geometry and mechanism-labelled failure/activation; qualified mapping and pilot uncertainty/precision. |
| 12 | ENTRY NOT MET; not started as a new calibration phase | Actual grade/phase and viscosity/tension/wetting; crack/neck/contact/vent geometry; released/retained/delivered/lost balances and criteria. |
| 13 | Not entered | Explicit formulation approval and surviving accessible catalyst/activity; conversion/network/rheology with separate calibration/validation histories. |
| 14 | Not entered | Matched mode-specific critical energies, area/adhesion, mode partition/friction and loading/healing conditions. |
| 15 | Not entered as experimentally informed UQ | Identifiable fits, measurement covariance, batch structure, model discrepancy and held-out uncertainty targets. |
| 16 | Prepared concepts; no calibrated target integration | Versioned evidence with units/formulation/domain/status/uncertainty; stage-specific calculation gates. |
| 17 | Calibration gate closed | Calibrated objectives plus processing, matrix integrity, activation, supply/retention/time, gel/cure/recovery constraints. |
| 18 | Physical validation not completed | Locked observations unused in fitting, predeclared errors/coverage, failures and validity domain. |

Earlier software demonstrations of later phases remain historical conditional/synthetic evidence. They do not satisfy the research acceptance gates above. No new target optimization, catalyst selection, simulation or Phase12 experiment was performed in this package.
''')
    write('PHASE11_SCIENTIFIC_AUDIT.md',r'''
# Independent checks and unresolved scientific risks

The audit separates archived evidence inspection, fresh mathematical checks and absent target data. It is an algorithmic/source review by this assistant, not a new independent human/laboratory certification.

Frozen baseline: complete preserved import and existing working MATLAB files/drivers were hashed before this phase. The named formal run, consistent specimen amendment, raw records and endpoint Pareto outputs are retained. The old1mm illustrative specimen is not silently changed in its historical register. New register identifies the formal100mm half-crack and flags actual specimen dimensions/domain as unresolved.

The estimator/test/fixture source is copied byte-for-byte. No fracture, shell stress, hazard/reference-volume, transport, ROMP or recovery equation is changed. New information-matrix/confidence/power calculations are an explicitly idealized statistical planning layer with an independent score-integral check; they are not material laws or target uncertainty estimates.

Published PMMA elasticity, source-group geometry and bulk comparisons do not establish target microcapsule statistics. Source mean/scatter is not a transferable target confidence interval. A published FE input is not an independently measured Poisson/yield parameter. Actual DCPD exposure, shell process/defects and strain-rate/temperature may alter response. Contact/geometry/nu identifiability and competing interface paths are unresolved.

Reference V0 stays fixed when comparing geometry and stress maps. Simultaneously fitting V0 and sigma0 is confounded. Nonuniform integrated hazard must not acquire a second size correction. The median formal rupture extrapolation is rejected above matrix initiation; it does not solve the propagating crack/activation problem.

The parameter register is versioned and distinguishes published-source status from target status. No row is marked MEASURED. Uncertainty, catalyst identity/activity and actual fracture recovery remain OPEN. Specimen counts are not selected from the ideal planning table. No negative result or blocked source access is converted into a fitted value.

Main risks: local incident-field approximation; liquid tension/cavitation; unknown target defects/volume-flaw hypothesis; unqualified plate-contact failure mapping; undetected competing outcomes; batch correlations; DCPD/PMMA interaction and process survival; unknown access/vent/neck; kinetic identifiability; area/adhesion confounding; mode contamination/friction; and absent independent target validation. Each requires observations or a specifically justified model extension before physical closure.
''')
    write('SOURCE_APPLICABILITY_REVIEW.md',r'''
# Primary evidence access and transfer limits

SOURCE_REVIEW.csv records exact access scope and locators; PAPER_APPLICABILITY_REVIEW.csv retains39 prior papers with original review-depth limits. This is not a new full review of all original PDFs.

The Peng article's original publisher PDF could not be fetched (403). Its uploaded extraction was inspected for the modulus/geometry and constitutive-input distinctions; page references are explicitly extraction-based. Do not present them as fresh visual PDF confirmation. The target is PMMA/DCPD/epoxy, while that comparator has an n-octadecane core. Source geometry groups and representative sections are not a measured joint target population.

Shell's reference PDF was downloaded from the primary manufacturer and printed page2 rendered/visually inspected: viscosity0.004Pa s belongs to the94% grade at293.15K; its density range belongs to303.15K. These remain reference conditions, not a target temperature law. Source: https://www.shell.com/content/dam/shell/assets/en/business-functions/product/chemical/documents/v1/chs-dicyclopentadiene-94-pct-rev-7.pdf .

The McDonald article's fresh abstract and archived text support an observation-method comparison; full-text access encountered a browser challenge. Its shell/healing liquid differs, so no size/activation-distance constant is assigned to the target. Source: https://pubmed.ncbi.nlm.nih.gov/31780720/ .

The Keller/Sottos author-institution abstract and archived extraction support single-capsule compression as a methodology comparator; its UF shell is not PMMA. Source: https://experts.illinois.edu/en/publications/mechanical-properties-of-microcapsules-used-in-a-self-healing-pol/ .

The Mauldin primary article was accessed for formulation/measurement context. Its system differs, and its section2.5 energy-to-failure definition requires attention before any K/G recovery conversion. No catalyst, rate or recovery constant is adopted. Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC2359848/ .

Published values from other systems may guide test questions and qualified comparator scenarios. They are not target calibration data without a documented transfer argument and uncertainty.
''')

    fit=json.loads((output/'synthetic_fit_oracle.json').read_text())
    planning=json.loads((output/'sample_planning.json').read_text())
    write('WEIBULL_FIT_REPORT.md',f'''
# Actual Phase11 inference verification

Target fit: NOT PERFORMED. No target rupture observations, competing-risk review or qualified stress maps were supplied. No target confidence intervals or independent validation results are generated.

Actual synthetic fixture fit:240 deterministic complete failures generated for software verification, not240 experiments. MATLAB fitted sigma0={fit['sigma0_Pa']:.12g}Pa and m={fit['m']:.12g} at V0={fit['fixedV0_m3']:.12g}m³. Independent Python used the monotone complete-data shape-score equation and analytical profile scale, rather than the MATLAB optimizer. It also directly recomputed exact/right/interval nonuniform likelihoods and independently integrated planning scores.

Fresh Phase11 inference tests: {record['inference']['passed']}/{record['inference']['total']} passed. New planning/reference-convention/censoring tests: {record['planning']['passed']}/{record['planning']['total']} passed. Independent Python checks: {independent['count']} passed. The copied formal checker also passed1,350 scalar/history/dimension/design checks against archived MATLAB outputs; it did not rerun a new R2025a tensor solve.

The fresh desktop regression has51 framework,16 mechanics,6 previous inference,11 existing phase-tool and2 portable-kernel checks, all passed. Two original optimization-toolbox checks are explicitly excluded; no complete new53/53 R2025a claim is made. Earlier R2025a53/53 and16/16 records stay frozen.

No capsule count is selected. The ideal planning table varies complete-failure counts and a hypothetical20% scale contrast; it omits real batch/censor/measurement effects. Raw results: `{output.relative_to(PACKAGE).as_posix()}`. Target evidence gate: OPEN; Phase12 entry: NOT MET.
''')
    write('REPRODUCIBILITY_GUIDE.md',r'''
# Reproduce Phase11 preparation checks

Use the existing SHC-Research Python environment and installed desktop MATLAB. No new runtime package is installed. PDF review used bundled Poppler; it is not a dependency of the mechanics/inference calculation. Source is compatible with the existing project conventions; actual new runtime is R2026a, not the historical R2025a installation.

From the SHC-Research root:

```powershell
.\.venv\Scripts\python.exe scripts\run_phase11_research.py
.\.venv\Scripts\python.exe research\phase11\v20261106_desktop_02\independent_phase11_checks.py
.\.venv\Scripts\python.exe research\phase11\v20261106_desktop_02\build_phase11_reports.py
.\.venv\Scripts\python.exe -m unittest discover -s research\phase11\v20261106_desktop_02 -p test_phase11_package.py -v
.\.venv\Scripts\python.exe research\phase11\v20261106_desktop_02\finalize_phase11.py
```

Each MATLAB attempt gets a new executions/exec_UUID folder, raw log and test records; failed newest attempts block report assembly. The latest accepted handover files must not be overwritten after delivery: create a new version for later scientific work. The preparation script refuses to overwrite an existing version.

The original formal independent checker writes on execution/import. It was run only in regression_snapshot, a separate complete copy. Never import/execute it directly against the immutable original formal directory. Fresh output is an independent recomputation of archived outputs, not experimental data or a new tensor solve.

The protected manifest is checked before/after new MATLAB execution and at finalization. The package source estimator hash must equal its archived source. Review actual TestResult JSON/CSV, likelihood oracle, synthetic fit, score quadrature and latest attempt status. A text status alone is not sufficient evidence.

No Phase12 calibration or later optimization is triggered. Template rows are empty and criteria null. Physical progression requires actual observations and acceptance against a documented plan. No private network, application startup or ANSYS configuration is changed.
''')
    write('MODIFICATION_LOG.md',r'''
# Change control

Existing research files modified: NONE within the frozen scientific baseline. Governing equations modified: NONE. All new work is in this version and newly added Phase11 preparation/execution scripts.

- The previously verified estimator, fixture exporter and six inference tests are copied byte-for-byte and re-executed. This is reuse, not an equation repair.
- The new statistical planning layer derives complete-data Fisher information and normal-approximation diagnostics. Its assumptions, dimensions, independent numerical implementation and tests are documented; no target count is selected. It does not alter shell/transport/reaction physics.
- New reference-volume invariance and all-censored rejection tests document existing mathematical contracts.
- The new parameter register explicitly distinguishes the formal100mm half-crack from the old1mm illustration, and published comparators from target evidence. Historical registers remain untouched.
- Published-page access limits and the grade/temperature of the manufacturer comparator are recorded. No new target property is adopted.

If a future governing equation changes, it still requires the user's eight change-control items: reason, evidence, derivation, dimensions, independent implementation, regression, before/after comparison and audit. No such physics change was necessary here.
''')

    # Acquisition schemas remain empty/null; no synthetic data enter raw templates.
    pilot=dict(run_context=meta,status='PILOT_REQUIRED_NO_TARGET_COUNT_SELECTED',
               target_quantiles=None,desired_interval_width=None,coverage_probability=None,
               effect_size=None,power_target=None,independent_batches=None,
               capsule_counts_per_batch=None,censoring_and_competing_fractions=None,
               geometry_stress_measurement_covariance=None,acceptance_plan_review=None,
               calibration_and_heldout_batch_assignment=None)
    (PACKAGE/'PILOT_DESIGN.template.json').write_text(json.dumps(pilot,indent=2))
    fields=['capsule_id','batch_id','formulation_id','process_history_id','diameter_m','thickness_map_artifact',
            'temperature_K','loading_rate_definition','event_cause','event_kind','load_lower_N','load_upper_N',
            'reference_load_N','stress_mapping_artifact','volume_weights_artifact','raw_manifest_sha256',
            'force_calibration_id','imaging_calibration_id','synchronization_uncertainty_s','role','review_id']
    (PACKAGE/'OBSERVATIONS_TEMPLATE.csv').write_text(','.join(fields)+'\n')
    (PACKAGE/'OBSERVATIONS_TEMPLATE.context.json').write_text(json.dumps(dict(run_context=meta,rows=0,
        status='EMPTY_ACQUISITION_TEMPLATE_NOT_VALIDATED_IMPORTER',unit_contract='m, Pa, N, s, K, m3',
        missing_values='Do not replace missing observations/uncertainties with zeros'),indent=2))
    # Enrich generated inventories with context while retaining original-source copies.
    for filename in ('PROJECT_FILE_INVENTORY.csv','MATLAB_FUNCTION_INVENTORY.csv'):
        rows=list(csv.DictReader((PACKAGE/filename).open(encoding='utf-8-sig')))
        for row in rows:
            for key in ('execution_id','created_utc','software_version','input_configuration'):row.pop(key,None)
        table(filename,rows)
    write('README.md',r'''
# Phase11 handover: preparation accepted, target identification OPEN

Start with PROJECT_INSPECTION.md, EXPERIMENTAL_PARAMETER_IDENTIFICATION.md and PARAMETER_IDENTIFICATION_MATRIX.csv. CALIBRATION_PRIORITY_MATRIX.csv orders the five critical unknowns. SHELL_CHARACTERIZATION_PROTOCOL.md, WEIBULL_CALIBRATION_PROTOCOL.md, CAPSULE_COUNT_PLANNING.md and CRACK_PROPAGATION_ACTIVATION_PROTOCOL.md contain the observation/inference plans.

WEIBULL_FIT_REPORT.md records actual synthetic software checks, not target calibration. SOURCE_REVIEW.csv and PAPER_APPLICABILITY_REVIEW.csv retain applicability/access limits. PHASE11_SCIENTIFIC_AUDIT.md and MODIFICATION_LOG.md state unchanged equations and unresolved risks. EXPERIMENTAL_MEASUREMENT_ROADMAP.md and PROJECT_ROADMAP.md define the next evidence gate.

Raw records are in executions/. The original formal evidence remains under imports/; regression_snapshot contains isolated copies, never a replacement baseline. BASELINE_MANIFEST.json and BASELINE_PRESERVATION.json report preservation; DELIVERY_MANIFEST.csv lists new files. COMPLETION_CHECKLIST.json distinguishes preparation success from physical acceptance. See REPRODUCIBILITY_GUIDE.md for commands.

Phase12 entry is NOT MET. Stop here until the actual material/process, qualified measurements and accepted pilot plan establish the required evidence. ANSYS remains deferred.
''')
    print(json.dumps(dict(package=str(PACKAGE),execution_id=meta['execution_id'],reports='assembled',phase12_entry=False),indent=2))


if __name__=='__main__':main()
