"""Assemble a source-preserved delivery from ACTUAL retained execution records.

Does not run models, create measurements, change expected values, or infer
physical validation. Writes only this enhancement package and final provenance
in its corrected source copy. No third-party Python dependencies are required.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import math
import re
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
ENHANCEMENT = ROOT.parent
WORKSPACE = ENHANCEMENT.parent
PRODUCTION = WORKSPACE.parent / 'matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2'
CORRECTED = ENHANCEMENT / 'corrected_model'
SKIP = {'.git', '__pycache__', 'slprj', '.venv'}


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(1024*1024), b''):
            digest.update(block)
    return digest.hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False), encoding='utf-8')


def read_csv(path):
    with path.open(newline='', encoding='utf-8-sig') as handle:
        return list(csv.DictReader(handle))


def write_csv(path, rows, fields):
    with path.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader(); writer.writerows(rows)


def relative(path):
    return Path(path).resolve().relative_to(ROOT).as_posix()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--pde', type=Path, required=True)
    parser.add_argument('--simulink', type=Path, required=True)
    args = parser.parse_args()
    run = args.run.resolve(); pde = args.pde.resolve(); sim = args.simulink.resolve()
    for path in [run, pde, sim]:
        assert path.is_relative_to(ROOT / 'results'), 'Use actual package result directories.'
    record = read_json(run / 'run_report.json')
    assert record['status'] == 'CONDITIONAL_STUDY_EXECUTED'
    verification = record['verification']
    assert verification['failed']==0 and verification['incomplete']==0
    assert verification['passed']==verification['total']
    sim_result = read_json(sim / 'summary.json')
    assert sim_result['status']=='EXECUTED' and sim_result['gate']=='GREEN'
    original_csv = max((ROOT/'results/regression').glob('original29_corrected_*.csv'), key=lambda p:p.stat().st_mtime)
    regression = read_csv(original_csv)
    assert len(regression)==29 and all(row['passed'].lower() in {'true','1'} and row['status']=='PASS' for row in regression)
    comparison = read_csv(pde/'corrected_observable_comparison.csv')
    profile = read_csv(run/'aperture_discretization_convergence.csv')
    precision = read_json(run/'population_precision_report.json')
    design = read_csv(run/'feasible_pareto_designs.csv')
    design_objectives = read_csv(run/'feasible_pareto_objectives.csv')
    assert len(design)==len(design_objectives)>0
    for row in design:
        D,h,n=(float(row[k]) for k in ['diameter','thickness','numberDensity'])
        assert .006*D-1e-16<=h<=.225*D+1e-16
        assert n*math.pi*D**3/6<=.20+1e-8
    assert all(float(row['volumeFraction'])<=.20+1e-8 for row in design_objectives)

    original_rows = read_csv(WORKSPACE/'analysis/source_inventory.csv')
    changed_archive=[]
    for row in original_rows:
        path=WORKSPACE/row['Path']
        if not path.is_file() or sha(path)!=row['SHA256'].lower(): changed_archive.append(row['Path'])
    source_rows = read_csv(ENHANCEMENT/'phase1_audit/CORE_SOURCE_COVERAGE.csv')
    provenance=[]; changed_sources=[]
    for row in source_rows:
        src=PRODUCTION/row['Path']; copy=CORRECTED/row['Path']
        actual=sha(src)
        if actual!=row['SHA256'].lower(): changed_sources.append(row['Path'])
        provenance.append({'path':row['Path'],'sourceSHA256':actual,'correctedSHA256':sha(copy),
                           'modified':actual!=sha(copy)})
    known={row['Path'] for row in source_rows}
    added=[{'path':p.relative_to(CORRECTED).as_posix(),'sha256':sha(p)} for p in CORRECTED.rglob('*.m')
           if not any(part in SKIP for part in p.relative_to(CORRECTED).parts)
           and p.relative_to(CORRECTED).as_posix() not in known]
    preservation={'originalArchiveFilesChecked':len(original_rows),'changedArchiveFiles':changed_archive,
                  'originalMatlabSourcesChecked':len(source_rows),'changedOriginalMatlabSources':changed_sources,
                  'passed':not changed_archive and not changed_sources}
    assert preservation['passed'], 'Original source preservation check failed.'
    write_json(ROOT/'INPUT_PRESERVATION.json',preservation)
    write_json(CORRECTED/'SOURCE_PROVENANCE_FINAL.json',{
        'sourceRoot':str(PRODUCTION),'preservedOriginalSources':len(source_rows),
        'modifiedCopies':sum(row['modified'] for row in provenance),'addedSources':added,'records':provenance,
        'scope':'Final copied-source comparison; generated models/results are separate artifacts.'})

    failed=[]
    for path in (ROOT/'results').rglob('run_report.json'):
        item=read_json(path)
        if item.get('status') not in {'CONDITIONAL_STUDY_EXECUTED'}:
            failed.append({'path':relative(path),'status':item.get('status'), 'error':item.get('studyError')})
    for path in (ROOT/'results/test_attempts').glob('*.json'):
        item=read_json(path)
        if item.get('status')=='FAILED': failed.append({'path':relative(path),'status':'FAILED','passed':item.get('passed'),'total':item.get('total')})

    summary={'preparedClientDate':'2026-10-30','status':'VERIFIED_CONDITIONAL_RESEARCH_PACKAGE',
        'formulationStatus':'OPEN_TARGET_FORMULATION','latestRun':relative(run),
        'newMatlabTests':{'passed':verification['passed'],'total':verification['total'],'failed':0,'incomplete':0,
                          'record':relative(Path(verification['jsonPath']))},
        'originalRegression':{'passed':29,'total':29,'record':relative(original_csv)},
        'simulinkPhysicalFixtures':{'passed':sim_result['checksPassed'],'total':sim_result['checksTotal'],'record':relative(sim/'summary.json')},
        'pde':{'record':relative(pde/'corrected_observable_comparison.csv'),
               'peakRelativeError':float(comparison[0]['relativeDifference']),
               'C0RelativeError':float(comparison[3]['relativeDifference']),
               'C2RelativeError':float(comparison[4]['relativeDifference']),
               'scope':'Actual axisymmetric PDE Toolbox numerical check; not ANSYS or experiments'},
        'taperFinestRelativeTimeError':float(profile[-1]['error']),
        'populationPrecision':{'samplesPerFinalSeed':precision['maximumSamplesPerSeed'],
            'finalRelativeSE':precision['finalRelativeSamplingSE'],'targetMet':precision['precisionTargetMet'],
            'scope':precision['scope']},
        'conditionalDesign':{'gridRows':len(read_csv(run/'feasible_design_grid.csv')),'returnedParetoRows':len(design),
            'distinctParetoDesigns':len({tuple(row.values()) for row in design}),
            'allReturnedDesignsWithinDeclaredEnvelope':True,'scope':'Conditional numerical ranking, not calibrated engineering design'},
        'ansysGenerator':read_json(ROOT/'ansys/generator_verification.json'),
        'ANSYS':'NOT_EXECUTED_NO_SOLVER_DETECTED','Fluent':'NOT_EXECUTED_NO_SOLVER_DETECTED',
        'targetCalibration':'NOT_PERFORMED_OPEN_FORMULATION','experimentalValidation':'NOT_EXECUTED_NO_TARGET_DATA',
        'sourcePreservation':preservation,'retainedFailedAttempts':failed,
        'authorization':'User approved all remaining phases; open formulation confirmed separately.'}
    write_json(ROOT/'EXECUTION_SUMMARY.json',summary)
    phases=[
        (1,'Audit','DELIVERED','128 original MATLAB sources and archived evidence reviewed; coverage limits recorded'),
        (2,'Foundation corrections','IMPLEMENTED_VERIFIED','Corrected copy, regression, population/geometry/COD/UQ/constraints/gates'),
        (3,'Mode I II III','IMPLEMENTED_VERIFIED','Signed fields, face jumps, energy and mathematical limits'),
        (4,'Mixed-mode capsule','IMPLEMENTED_VERIFIED','Uniform remote tensor extension; spatial crack gradients not solved'),
        (5,'Crack interaction and anisotropic damage','PARTIAL_RESEARCH','Verified MT/compliance hypotheses; actual path/contact/branching not executed'),
        (6,'Release and transport','REDUCED_MODEL_VERIFIED','Static accessible slit, finite supply/gas/neck; moving rough contact/FSI not solved'),
        (7,'DCPD ROMP','PARAMETRIC_UNCALIBRATED','Candidate mechanism verified; formulation and rate/rheology parameters OPEN'),
        (8,'Mechanical recovery','PARAMETRIC_UNCALIBRATED','Mode-specific area/energy and proportional CZM verified; physical data missing'),
        (9,'MATLAB implementation','EXECUTED','Gated phase manager, full tests, conditional cases and retained errors'),
        (10,'ANSYS Mechanical','INPUTS_PREPARED_NOT_SOLVED','Eight examples and study generator; no Mechanical/MAPDL solver execution'),
        (11,'ANSYS Fluent','WORKFLOW_PREPARED_NOT_SOLVED','VOF/finite-reservoir/gas/reaction setup guide; no Fluent execution'),
        (12,'Verification sensitivity validation','AVAILABLE_CHECKS_EXECUTED','MATLAB/Simulink/PDE/convergence/OAT/MC/design done; external and experimental gates open'),
        (13,'Publication strategy','PLAN_DELIVERED','Primary comparison, testable hypotheses, figures/tables and required experiments')]
    write_csv(ROOT/'PHASE_STATUS.csv',[dict(phase=i,phase_name=n,status=s,evidence_and_limits=d) for i,n,s,d in phases],
              ['phase','phase_name','status','evidence_and_limits'])
    index=f'''# Actual execution artifacts

Latest conditional study: [{run.name}]({relative(run)}/run_report.json).

- [New MATLAB test record]({summary['newMatlabTests']['record']}): {verification['passed']}/{verification['total']} passed.
- [Original regression]({relative(original_csv)}): 29/29 passed.
- [Physical-release Simulink fixtures]({relative(sim/'summary.json')}): {sim_result['checksPassed']}/{sim_result['checksTotal']} checks.
- [Seven-mode case table]({relative(run)}/seven_mode_cases.csv) and [raw tensor/flow fields]({relative(run)}/seven_mode_fields.mat).
- [Profile refinement]({relative(run)}/aperture_discretization_convergence.csv) and [ODE tolerance refinement]({relative(run)}/ode_tolerance_convergence.csv).
- [Actual PDE comparison]({relative(pde)}/corrected_observable_comparison.csv), [mesh data]({relative(pde)}/corrected_observable_mesh_convergence.csv), [domain data]({relative(pde)}/corrected_observable_domain_convergence.csv).
- [20-input conditional sensitivities]({relative(run)}/conditional_sensitivity_elasticities.csv) and [assumptions]({relative(run)}/sensitivity_assumptions.json).
- [Population seed/sample convergence]({relative(run)}/population_sample_seed_convergence.csv), [precision report]({relative(run)}/population_precision_report.json), [hard gel-deadline sensitivity]({relative(run)}/gel_deadline_sensitivity.csv).
- [Feasible design grid]({relative(run)}/feasible_design_grid.csv), [returned Pareto designs]({relative(run)}/feasible_pareto_designs.csv), [raw optimization diagnostics]({relative(run)}/conditional_design.mat).
- [Synthetic cure/recovery]({relative(run)}/synthetic_cure_recovery.csv).
- [Seven-mode figure]({relative(run)}/figures/seven_mode_comparison.png), [convergence figure]({relative(run)}/figures/numerical_convergence.png), [synthetic cure/recovery figure]({relative(run)}/figures/synthetic_cure_recovery.png); SVG copies are alongside each PNG.
- [Generator checks](ansys/generator_verification.json): generated inputs checked; solver not executed.

Failed attempts remain under `results` and are listed in [EXECUTION_SUMMARY.json](EXECUTION_SUMMARY.json). The successful current source is recorded in [DELIVERY_MANIFEST.csv](DELIVERY_MANIFEST.csv). Formulation remains OPEN; the numerical curves are not target experimental predictions.
'''
    (ROOT/'RESULT_INDEX.md').write_text(index,encoding='utf-8')
    write_json(ROOT/'DELIVERY_CHECKS.json',{'status':'PREPARING'})
    if not (ROOT/'DELIVERY_MANIFEST.csv').exists():
        write_csv(ROOT/'DELIVERY_MANIFEST.csv',[],['root','path','bytes','sha256'])

    broken=[]; schema=[]
    for path in ROOT.rglob('*.md'):
        if any(part in SKIP for part in path.relative_to(ROOT).parts): continue
        for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',path.read_text(encoding='utf-8-sig')):
            target=unquote(target.strip('<>').split('#',1)[0])
            if target.startswith(('http:','https:','mailto:')) or not target: continue
            target=re.sub(r':\d+$','',target)
            if not (path.parent/target).exists(): broken.append({'file':relative(path),'target':target})
    for path in ROOT.rglob('*.csv'):
        if any(part in SKIP for part in path.relative_to(ROOT).parts): continue
        with path.open(newline='',encoding='utf-8-sig') as handle: rows=list(csv.reader(handle))
        if not rows: schema.append({'file':relative(path),'error':'no header'});continue
        for number,row in enumerate(rows[1:],2):
            if len(row)!=len(rows[0]): schema.append({'file':relative(path),'record':number})
    checks={'status':'PASSED' if not broken and not schema else 'NEEDS_WORK',
        'sourcePreservationPassed':preservation['passed'],'brokenLocalMarkdownLinks':broken,
        'csvSchemaErrors':schema,'actualTestAndStudyRecordsChecked':True,
        'scope':'Delivery integrity only; physical validation remains NOT_EXECUTED.'}
    write_json(ROOT/'DELIVERY_CHECKS.json',checks)
    manifest=[]
    for label,base in [('framework',ROOT),('corrected_model',CORRECTED)]:
        for path in sorted(base.rglob('*')):
            if not path.is_file() or any(part in SKIP for part in path.relative_to(base).parts): continue
            if path==ROOT/'DELIVERY_MANIFEST.csv':continue
            manifest.append({'root':label,'path':path.relative_to(base).as_posix(),
                             'bytes':path.stat().st_size,'sha256':sha(path)})
    write_csv(ROOT/'DELIVERY_MANIFEST.csv',manifest,['root','path','bytes','sha256'])
    print(json.dumps({'status':checks['status'],'newTests':summary['newMatlabTests'],
        'originalRegression':summary['originalRegression'],'preservation':preservation,
        'modifiedCopies':sum(row['modified'] for row in provenance),'manifestFiles':len(manifest),
        'brokenLinks':broken,'csvSchemaErrors':schema},indent=2))
    assert checks['status']=='PASSED','Delivery issues retained in DELIVERY_CHECKS.json; resolve before handover.'


if __name__=='__main__':
    main()
