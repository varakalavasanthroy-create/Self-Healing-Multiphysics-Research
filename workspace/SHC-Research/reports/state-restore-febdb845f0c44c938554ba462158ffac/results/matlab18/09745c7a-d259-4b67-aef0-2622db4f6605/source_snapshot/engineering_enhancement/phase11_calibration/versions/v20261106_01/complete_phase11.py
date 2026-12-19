"""Independent inference checks, project inventory and versioned Phase-11 handoff.

No raw material observations or target parameters are generated. Standard library.
"""
import csv
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parent
BASE=ROOT.parents[2]
WORKSPACE=BASE.parent
execution=max((ROOT/'executions').glob('exec_*'),key=lambda p:p.stat().st_mtime)
record=json.loads((execution/'execution.json').read_text())
assert record['status']=='PASSED'
stamp=datetime.now(timezone.utc).isoformat()
meta=f"Identifier: v20261106_01 / {execution.name}; date: {stamp}; MATLAB: {record['matlabVersion']}; Python: standard library. Configuration: frozen baseline, OPEN formulation, synthetic software fixtures only."
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,text): (ROOT/name).write_text(text,encoding='utf-8')
def table(name,rows):
    with (ROOT/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

# Read-only freeze comparison; the historical freeze/check files are not edited.
freeze=json.loads((BASE/'phase11_calibration/FREEZE_MANIFEST.json').read_text())
drift=[p for p,h in freeze['files'].items() if not (BASE/p).is_file() or sha(BASE/p)!=h]
assert not drift,drift
write('BASELINE_PRESERVATION.json',json.dumps({'checkedUTC':stamp,'frozenFiles':len(freeze['files']),'changedOrMissing':drift,'status':'PASSED'},indent=2))

# Independent direct likelihood and 1-D analytical MLE equations, no production call.
oracle=json.loads((execution/'likelihood_oracle.json').read_text());checks=[]
for j,row in enumerate(oracle['input']):
    def H(F):return sum(w/oracle['fixedV0_m3']*(s*F/(oracle['sigma0_Pa']*row['referenceLoad_N']))**oracle['m'] for s,w in zip(row['referenceStress_Pa'],row['volumeWeights_m3']))
    lo=row['loadLower_N']
    if row['event']=='exact':expected=math.log(oracle['m']*H(lo)/lo)-H(lo)
    elif row['event']=='right':expected=-H(lo)
    else:expected=math.log(math.exp(-H(lo))-math.exp(-H(row['loadUpper_N'])))
    actual=oracle['logContributions'][j]
    checks.append({'quantity':row['event']+' nonuniform likelihood','actual':actual,'expected':expected,'passed':abs(actual-expected)<1e-11})
fixture=json.loads((execution/'synthetic_fit_oracle.json').read_text())
F=fixture['syntheticLoad_N'];logs=[math.log(x) for x in F];mean=sum(logs)/len(logs)
def score(m):
    weights=[math.exp(m*(x-max(logs))) for x in logs]
    return 1/m+mean-sum(w*x for w,x in zip(weights,logs))/sum(weights)
lo,hi=.1,20.
for _ in range(100):
    mid=(lo+hi)/2
    if score(mid)>0:lo=mid
    else:hi=mid
shape=(lo+hi)/2
scale=math.exp((math.log(sum(math.exp(shape*(x-max(logs))) for x in logs)/len(logs))+shape*max(logs))/shape)*1e6
for key,expected in [('m',shape),('sigma0_Pa',scale)]:
    actual=fixture[key];checks.append({'quantity':'MLE '+key,'actual':actual,'expected':expected,'passed':abs(actual/expected-1)<1e-6})
assert all(x['passed'] for x in checks),checks
write('INDEPENDENT_INFERENCE_CHECKS.json',json.dumps({'status':'PASSED','count':len(checks),'checks':checks,'provenance':'SYNTHETIC_TEST_ONLY'},indent=2))

# Structural inventory of all workspace files, excluding git internals only.
inventory=[]
for p in sorted(WORKSPACE.rglob('*')):
    if not p.is_file() or '.git' in p.relative_to(WORKSPACE).parts:continue
    st=p.stat();inventory.append({'path':str(p.relative_to(WORKSPACE)),'extension':p.suffix.lower(),'bytes':st.st_size})
table('PROJECT_FILE_INVENTORY.csv',inventory)
matlab=[r for r in inventory if r['extension']=='.m']
table('MATLAB_FUNCTION_INVENTORY.csv',matlab)
papers=list(csv.DictReader((BASE/'PAPER_REVIEW_MATRIX.csv').open(encoding='utf-8-sig')))
table('PAPER_APPLICABILITY_SNAPSHOT.csv',papers)

# Expanded register: source/figure context, no unmeasured uncertainty invented.
baseline=list(csv.DictReader((BASE/'connected_assessment/PARAMETER_REGISTER.csv').open(encoding='utf-8-sig')))
rows=[]
for r in baseline:
    raw=r['status'];status='SYNTHETIC' if 'SYNTHETIC' in raw else ('PUBLISHED' if 'LITERATURE' in raw or 'MANUFACTURER' in raw else ('OPEN' if 'UNSELECTED' in raw else 'ASSUMED'))
    source=r['source_or_basis'];loc='No primary page established; existing provisional baseline'
    spread='OPEN: no transferable target range established'
    if 'Peng' in source:
        source+='; DOI 10.1021/acs.langmuir.0c00399; n-octadecane core'
        loc={'shellE':'p5181 average-modulus paragraph and Fig 5 context','capsuleDiameter':'p5180 diameter-group paragraph; Fig 4','shellThickness':'p5180 morphology paragraph; Fig 3c'}.get(r['parameter'],'F26 constitutive input; exact printed location OPEN')+'; extracted-text footer mapping, not a fresh PDF render'
        spread={'shellE':'Reported capsule-average 3.12e9 +/-0.32e9 Pa; not target interval','capsuleDiameter':'One source group 40.28e-6 +/-0.59e-6 m; not target distribution'}.get(r['parameter'],'Representative source input; no target interval')
    if 'Shell cargo' in source:loc='Revision 7 dated 2023-05-12 p2';spread='0.004 Pa s at 293.15 K for Shell 94 percent grade'
    value=r['value'];unit=r['unit']
    if r['parameter']=='halfCrack':value='0.1';source='formal connected_consistent fixture';loc='formal run_c9e315ec summary/connectedFixtureAmendment'
    if r['parameter']=='theta':value=str(math.radians(25));unit='rad';source+='; convert to thetaDeg for existing MATLAB API'
    family='A' if r['parameter'] in ['shellE','shellNu','capsuleDiameter','shellThickness','sigma0','weibullM','V0'] else ('B' if r['parameter'] in ['matrixE','matrixNu','matrixKIc','halfCrack','Y','grossArea'] else ('D' if r['parameter'] in ['kp_times_ca','kx_times_ca','betaGel','viscosityExponent','DCPD_composition','catalyst_formulation'] else ('E' if 'Gc' in r['parameter'] or r['parameter'] in ['betaBond','adhesionEfficiency'] else 'C')))
    rows.append(dict(parameter=r['parameter'],symbol=r['parameter'],SI_unit=unit,existing_provisional_value=value,
        published_range_or_context=spread,target_applicability=r['target_requirement'],source=source,source_page_figure=loc,
        measurement_method='See assigned WP and existing laboratory protocols; separate direct measurement from inverse fit',
        instrument='Calibrated microscopy/load frame for A-B; rheometer/goniometer/tensiometer for C; DSC/FTIR for D; fracture rig for E',
        measurement_uncertainty='OPEN: instrument plus reduction and batch covariance budget required',
        priority='CRITICAL' if family in ['A','B','C'] else 'HIGH',critical_unknown=family,
        model_module=r['parameter']+'; retain existing mapping',validation_requirement='Independent batch/history; '+r['target_requirement'],status=status))
extras=[
('shellTensileStrength','sigma_t','Pa','OPEN','A','Independent tensile-sensitive micromechanics and verified inverse stress mapping'),
('shellYieldStrength','sigma_y','Pa','OPEN','A','Yield identification distinct from rupture; published Peng 70e6 Pa FE example is only a comparator'),
('shellFractureStrength','sigma_f','Pa','OPEN','A','Failure-law and flaw definition with event evidence'),
('thicknessDistribution','p_t','m','OPEN','A','Paired cross-sections and population statistics'),
('initialDefects','defect_map','m','OPEN','A','SEM AFM morphology and resolution/detection limits'),
('shellResidualStress','sigma_res','Pa','OPEN','A','Reviewed stress-release/deformation inverse method; images alone insufficient'),
('shellCoreAdhesion','Gc_sc','J/m2','OPEN','A','Core compatibility/interface characterization; liquid wetting is not solid cohesive energy'),
('shellMatrixAdhesion','Gc_sm','J/m2','OPEN','B','Competing interface fracture with independently verified geometry'),
('temperatureDependenceShell','E_s(T)','Pa','OPEN','A','Matched actual capsules at recorded temperatures'),
('loadingRateDependenceShell','sigma_f(rate)','Pa','OPEN','A','Matched rates and loading configuration'),
('processingSurvival','P_survive','1','OPEN','B','Before/after actual mixing cure and storage containment/activity'),
('capsuleActivation','P_access_given_path','1','OPEN','B','Tracked crack path shell event and connected core release'),
('crackRoughness','roughness','m','OPEN','C','Registered crack topography and contact/dilation'),
('retainedLiquid','V_retained','m3','OPEN','C','Independent initial released retained and loss ledger'),
('bulkVsShellPMMA','E_bulk_comparator','Pa','OPEN','A','Matched bulk specimen comparator; never declare equivalent to shell'),
('reactionOrder','n','1','1','D','Independent conversion/activity histories'),
('activationDelay','t_ind','s','0','D','Measured contact origin and induction history'),
('initialConversion','alpha0','1','0','D','Spectroscopic conversion definition and baseline'),
('initialNetwork','beta0','1','0','D','Network state independent from heat conversion'),
('precursorInitial','cp0','mol/m3','0','D','Phase-basis catalyst identity and activity'),
('activeInitial','ca0','mol/m3','1','D','Normalization fixture only; never target loading'),
('temperature','T','K','298.15','D','Actual liquid/cure temperature history'),
('heatCapacity','cp','J/(kg K)','1500','D','Actual heat capacity if enabling lumped thermal branch'),
('heatROMP','DeltaH_ROMP','J/kg','0','D','Assigned reaction heat and residual DSC baseline'),
('heatNetwork','DeltaH_network','J/kg','0','D','Separately identifiable network-associated heat'),
('virginGIc','GIc_v','J/m2','78.0716911764706','E','Derived baseline KIc/Eprime; target matched fracture test'),
('healedModuli','Eprime_h_and_mu_h','Pa','OPEN','E','Independent cured layer/interface stiffness'),
('recoveryExponentModes','p_i','1','[1 1.5 2]','E','Mode-specific cure and independently observed bonded area')]
for name,symbol,unit,value,family,method in extras:
    rows.append(dict(parameter=name,symbol=symbol,SI_unit=unit,existing_provisional_value=value,
        published_range_or_context='OPEN: no matching target dataset',target_applicability='Target characterization or reviewed inverse estimate required',
        source='Baseline candidate fixture or explicit missing property',source_page_figure='Not a published target constant',measurement_method=method,
        instrument='See SHELL_CHARACTERIZATION_PROTOCOL.md and existing LAB_PROTOCOLS.md',measurement_uncertainty='OPEN: no target instrument data',
        priority='CRITICAL' if family in ['A','B','C'] else 'HIGH',critical_unknown=family,model_module=name,
        validation_requirement='Independent specimens/batches and intended loading/thermal domain',status='OPEN' if value=='OPEN' else ('ASSUMED' if name in ['temperature','virginGIc'] else 'SYNTHETIC')))
for reaction in ['activation','deactivation','propagation','network']:
    for typ,unit in [('A','1/s' if reaction in ['activation','deactivation'] else 'm3/(mol s)'),('E','J/mol')]:
        row=rows[-1].copy();row.update(parameter=typ+'_'+reaction,symbol=typ+'_'+reaction,SI_unit=unit,existing_provisional_value='OPEN; zero or effective fixture values only',critical_unknown='D',model_module='cure '+reaction,status='OPEN',measurement_method='Joint formulation-specific multihistory inverse fit; activity and identifiability required')
        rows.append(row)
methods={
 'matrixE':('Uniaxial modulus with measured strain at actual cure/rate/temperature','Calibrated load frame and extensometer or DIC','ProjectConfig.matrixE'),
 'matrixNu':('Simultaneous lateral and axial strain','Load frame and calibrated multiaxial strain imaging','ProjectConfig.matrixNu'),
 'matrixKIc':('Matched precracked Mode-I fracture and verified data reduction','Fracture fixture load/displacement acquisition and crack imaging','ProjectConfig.matrixKIc'),
 'shellE':('Paired capsule microcompression inverse contact mechanics','Instrumented microcompression and registered microscopy','ProjectConfig.shellE'),
 'shellNu':('Independent shell constitutive evidence or quantified literature-transfer sensitivity','Qualified micromechanical strain measurement','ProjectConfig.shellNu'),
 'capsuleDiameter':('Paired per-capsule diameter mapping','Calibrated optical microscopy or SEM','ProjectConfig.capsuleDiameter'),
 'shellThickness':('Paired thickness/defect map with sectioning correction','Calibrated SEM cross-section; TEM only if needed','ProjectConfig.shellThickness'),
 'sigma0':('Censor-aware nonuniform-field likelihood at fixed V0','Calibrated micromechanical load/displacement plus imaging','volumetricWeibull sigma0'),
 'weibullM':('Censor-aware failure statistics across independent capsules/batches','Same force and geometry evidence as sigma0','volumetricWeibull m'),
 'V0':('Fixed normalization convention; not a fitted experimental unknown','No independent instrument; retain traceable nominal geometry convention','volumetricWeibull V0'),
 'coreBulkModulus':('Reviewed liquid pressure-volume compressibility or qualified acoustic inference with thermal-condition distinction','Pressure-volume apparatus or qualified acoustics and density measurement','ProjectConfig.coreBulkModulus'),
 'coreRho':('Density of actual released blend at recorded temperature','Calibrated densitometer or pycnometer','ProjectConfig.coreRho'),
 'baselineViscosity':('Actual-grade dynamic viscosity over relevant temperature/rate','Calibrated low-viscosity rheometer or viscometer','cure.muReference'),
 'referenceViscosity':('Published comparator only; separately measure target grade','Manufacturer sheet plus actual target rheometry','Separate reference scenario'),
 'gamma':('Liquid-air surface tension at controlled composition/temperature','Calibrated tensiometer','transport.gamma'),
 'theta':('Advancing/receding angles on freshly fractured actual epoxy/PMMA','Calibrated contact-angle goniometer and surface preparation record','transport.thetaDeg after documented rad-to-degree conversion'),
 'neckRadius':('Registered rupture opening versus time with detection bounds','High-speed microscopy or resolved 3D imaging','ruptureNeckResistance radius'),
 'DCPD_composition':('Lot identity purity endo/exo and inhibitor quantification','Quantitative GC or NMR plus reference standards','cure.formulation'),
 'catalyst_formulation':('Selected identity loading phase basis location and post-processing functional activity','Identity assay location imaging and qualified activity measurement','cure.formulation and active0')}
for row in rows:
    if row['parameter'] in methods:
        row['measurement_method'],row['instrument'],row['model_module']=methods[row['parameter']]
    if row['parameter']=='bulkVsShellPMMA':
        row.update(status='PUBLISHED',published_range_or_context='Bulk nanoindentation comparator 3.33e9 +/-0.04e9 Pa; not a target shell value',source='Peng 2020 DOI 10.1021/acs.langmuir.0c00399',source_page_figure='p5181 bulk-PMMA paragraph; extracted-text footer mapping')
    if row['parameter']=='shellYieldStrength':
        row.update(published_range_or_context='70e6 Pa elastic-plastic FE comparator; not microcapsule fracture statistics',source='Peng 2020 DOI 10.1021/acs.langmuir.0c00399; actual target yield OPEN')
table('PARAMETER_IDENTIFICATION_MATRIX.csv',rows)
priorities=[dict(unknown=x,priority=p,first_measurement=first,acceptance_gate=gate) for x,p,first,gate in [
 ('A','1 CRITICAL','Paired shell geometry processing survival and censor-aware rupture tests','Reviewed stress maps and identifiable sigma0 m at fixed V0'),
 ('B','1 CRITICAL','Tracked matrix crack capsule and interface events','Registered rupture versus debond and connected access'),
 ('C','2 CRITICAL','Actual grade phase viscosity wetting gap and independent mass ledger','Identifiable hydraulic inputs and held-out delivery'),
 ('D','3 HIGH','Finalized formulation activity DSC FTIR rheometry','Identifiable kinetics and withheld thermal histories'),
 ('E','4 HIGH','Matched virgin damaged healed I II III and bonded area','Mode-specific critical energies and independent recovery')]]
table('CALIBRATION_PRIORITY_MATRIX.csv',priorities)

inspection=f'''# Project inspection and applicability record

{meta}

Inventory: {len(inventory)} workspace files and {len(matlab)} MATLAB files, including archived copies/generated results. Git internals excluded. PROJECT_FILE_INVENTORY.csv and MATLAB_FUNCTION_INVENTORY.csv give exact paths. This is complete structural inventory, not a claim to read every archive byte or rederive every historical equation.

Current architecture: original literature/governance/core/integration/validation/uncertainty/optimization folders; engineering_enhancement contains corrected_model, framework, phase1_audit, priority_validation, connected_assessment, formal_verification and phase11_calibration. The active mechanics/transport/cure/healing code is in framework/+shm and its corrected_model dependencies. Source resolution uses setupFramework; 171 frozen sources match their existing hashes.

Read for this phase: framework README, formal VERIFICATION_PLAN, connected SCIENTIFIC_AUDIT and parameter register, paper applicability matrix, hazard implementation, independent mechanics audit and current Phase-11/lab plans. Prior tensor derivations and actual test records remain linked rather than replaced.

Papers: {len(papers)} applicability records preserved in PAPER_APPLICABILITY_SNAPSHOT.csv. Rechecked primary metadata for Peng DOI 10.1021/acs.langmuir.0c00399 and Mauldin DOI 10.1098/rsif.2006.0200. Uploaded F26 extracted parameter passages and source reconciliation remain the numerical basis. Footers locate representative D/t at printed p5180 and capsule-average/bulk-comparator moduli at p5181; a fresh PDF render was not performed. Other unverified locations remain OPEN. Reviews/compiled F25 are not primary calibration evidence. UF/DCPD, PMMA/n-octadecane, bulk PMMA and epoxy/amine sources are not a compatible target dataset.

Formal run retained: 53+16 tests, 4 access scenarios, 1350 scalar/history checks, 27 designs and 5 Pareto candidates. Current new estimator tests and rerun records appear below. No target observation or finalized formulation is supplied; existing measurement templates remain empty.

Literature links: https://pubmed.ncbi.nlm.nih.gov/32340458/ and https://pmc.ncbi.nlm.nih.gov/articles/PMC2359848/ . See original PAPER_REVIEW_MATRIX.csv for review depth and transfer limits.
'''
write('PROJECT_INSPECTION.md',inspection)
write('WEIBULL_FIT_REPORT.md',f'''# Weibull fit report — target fit not performed

{meta}

New inference tests: {record['newEstimator']['passed']}/{record['newEstimator']['total']}. Frozen framework: {record['framework']['passed']}/{record['framework']['total']}. Independent mechanics: {record['independent']['passed']}/{record['independent']['total']}. Cross-language direct likelihood and analytical-MLE checks: {len(checks)}/{len(checks)}.

Synthetic quantile fixture only: 240 mathematically generated independent row identifiers, known constant stress/volume map. MATLAB trial fit m={fixture['m']:.9g}, sigma0={fixture['sigma0_Pa']:.9g} Pa. Python independently solves the one-dimensional exact-event MLE score and scale equation. These rows are software inputs, not capsules, instrument output or statistical sample-size evidence.

Target formulation: OPEN. Real observations: zero. Target sigma0/m confidence intervals: OPEN. Reference-volume convention retained. No real shell failure statistics, fit goodness or experimental validation is reported. New code estimates a conditional trial fit only after input/evidence checks; convergence alone does not establish calibration validity.

No alternative failure distribution selected. No universal capsule sample count specified. See WEIBULL_CALIBRATION_PROTOCOL.md for pilot-driven interval/power design and competing-risk treatment.
''')
roadmap=f'''# Roadmap and phase acceptance gate

{meta}

| Phase | Current state | Entry/acceptance evidence |
|---|---|---|
| 11 | Preparation and inference software verified; physical identification OPEN | Finalized target identity/processing, paired geometry and failure/activation observations, instrument and reduction uncertainty, pilot-derived counts/criteria |
| 12 | NOT ENTERED | Selected grade/phase, independently measured viscosity/tension/wetting, crack/neck/contact/vent geometry, traceable initial/released/retained/delivered/lost liquid and acceptance plan |
| 13 | NOT ENTERED | Formulation approval, surviving accessible catalyst, independent conversion/heat/network/rheology and held-out thermal assignments |
| 14 | NOT ENTERED | Matched virgin/healed energies, front mode partition, friction/path controls and bonded area |
| 15 | NOT ENTERED | Real measurement covariance and identifiable fitted parameters; historical OAT is not posterior uncertainty |
| 16 | NOT ENTERED | Versioned parameter evidence with formulation/units/domain/uncertainty; stage-specific gates |
| 17 | NOT ENTERED | Calibrated objectives plus processing survival, matrix integrity, access, delivery, cure and recovery constraints |
| 18 | NOT ENTERED | Locked independent observations; predeclared errors, prediction intervals and validity domain |

Stop at Phase-11 evidence gate. This package completes work possible without a laboratory; it does not mark target identification/calibration complete. ANSYS remains deferred. A specific evolving crack/path/contact/FSI discrepancy may justify a later resolved simulation.

Mass accounting in later transport work must be a nonoverlapping ledger. Released/delivered/retained/reacted labels can be nested or cumulative; do not add them as disjoint volumes. Reaction mass is conserved subject to recorded losses; volume conversion requires density/shrinkage information. Do not fabricate an apparent balance from double-counted states.
'''
write('PROJECT_ROADMAP.md',roadmap)
created=sorted(str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file())
completion={'identifier':'v20261106_01','generatedUTC':stamp,'execution':execution.name,
    'software':{'matlab':record['matlabVersion'],'python':'standard library'},
    'inputConfiguration':'Frozen 171-source baseline; target formulation OPEN; synthetic inference fixtures only',
    'newFilesAtAssembly':created,'modifiedHistoricalFiles':[],
    'tests':{'newEstimator':record['newEstimator'],'framework':record['framework'],'independent':record['independent'],'crossLanguage':{'passed':len(checks),'total':len(checks)}},
    'baselinePreservation':'PASSED','preparationAcceptance':'PASSED','targetIdentification':'OPEN',
    'targetCalibration':'NOT_STARTED','experimentalValidation':'NOT_COMPLETED','phase12Entry':'NOT_MET',
    'blockers':['No selected documented formulation','No target capsule failure/activation observations','No actual liquid/wetting/gap/neck data','No target kinetics/rheology','No matched I/II/III fracture recovery','Pilot-driven count and tolerance decisions remain OPEN']}
write('COMPLETION_CHECKLIST.json',json.dumps(completion,indent=2))
write('README.md',f'''# Phase 11 — versioned inspection, identification and inference handoff

{meta}

Start with [EXPERIMENTAL_PARAMETER_IDENTIFICATION.md](EXPERIMENTAL_PARAMETER_IDENTIFICATION.md), [PARAMETER_IDENTIFICATION_MATRIX.csv](PARAMETER_IDENTIFICATION_MATRIX.csv) ({len(rows)} entries), [CALIBRATION_PRIORITY_MATRIX.csv](CALIBRATION_PRIORITY_MATRIX.csv), [SHELL_CHARACTERIZATION_PROTOCOL.md](SHELL_CHARACTERIZATION_PROTOCOL.md) and [FAILURE_MODE_CLASSIFICATION.csv](FAILURE_MODE_CLASSIFICATION.csv).

Inference: [WEIBULL_CALIBRATION_PROTOCOL.md](WEIBULL_CALIBRATION_PROTOCOL.md), [WEIBULL_PARAMETER_ESTIMATION.m](WEIBULL_PARAMETER_ESTIMATION.m), [WEIBULL_FIT_REPORT.md](WEIBULL_FIT_REPORT.md). Runtime records are under `{execution.relative_to(ROOT)}`. Verification: new estimator {record['newEstimator']['passed']}/{record['newEstimator']['total']}, frozen framework {record['framework']['passed']}/{record['framework']['total']}, independent mechanics {record['independent']['passed']}/{record['independent']['total']}, Python cross-language {len(checks)}/{len(checks)}.

The original 171-source freeze matches. No historical scientific source/test/result was modified. Preparation acceptance is PASSED; physical identification remains OPEN and Phase 12 entry is NOT MET. See [PROJECT_INSPECTION.md](PROJECT_INSPECTION.md), [PROJECT_ROADMAP.md](PROJECT_ROADMAP.md) and [COMPLETION_CHECKLIST.json](COMPLETION_CHECKLIST.json).

To reproduce: add this directory to MATLAB path; run runPhase11Verification; call exportSyntheticFitFixture with its new output directory; run complete_phase11.py. New MATLAB attempts get unique execution IDs. Preserve accepted versioned reports when preparing a subsequent version rather than overwriting this accepted handoff. Python assembly formats the newest passed execution and rejects a failed newest attempt. No target data are synthesized and no new dependencies are required.
''')
manifest=[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)} for p in sorted(ROOT.rglob('*')) if p.is_file() and p.name!='MANIFEST.json']
write('MANIFEST.json',json.dumps(manifest,indent=2))
print(json.dumps({'status':'PREPARATION_PASSED_TARGET_IDENTIFICATION_OPEN','parameters':len(rows),'workspaceFilesIndexed':len(inventory),'matlabFilesIndexed':len(matlab),'crossLanguageChecks':len(checks),'baselineSourcesUnchanged':len(freeze['files']),'phase12':'NOT_ENTERED'}))
