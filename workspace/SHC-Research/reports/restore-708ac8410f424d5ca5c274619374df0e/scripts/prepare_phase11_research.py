"""Freeze existing evidence and prepare a new Phase-11 package, standard library."""
import csv
import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import uuid

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'imports/analytical-9e20085dd0f6'
ENHANCEMENT=BASE/'engineering_enhancement'
DEST=ROOT/'research/phase11/v20261106_desktop_02'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    if DEST.exists():raise RuntimeError('Version exists; refusing replacement')
    DEST.mkdir(parents=True)
    meta=dict(version=DEST.name,execution_id='phase11_'+str(uuid.uuid4()),
              created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
              historical_baseline='run_c9e315ec-c470-4c95-b927-1bf1101fa23e',
              historical_matlab='25.1.0.2973910 (R2025a) Update 1',
              desktop_matlab='26.1.0.3346908 (R2026a) Update 5',
              python='standard library; no new dependency',
              input_configuration='Frozen formal connected_consistent; OPEN PMMA/DCPD/epoxy target; synthetic inference/planning fixtures only',
              target_calibration='OPEN',experimental_validation='NOT_COMPLETED',ANSYS='DEFERRED')
    (DEST/'RUN_CONTEXT.json').write_text(json.dumps(meta,indent=2))
    frozen={str(p.relative_to(ROOT)):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file()}
    for folder in (ROOT/'models/analytical-v1',ROOT/'matlab'):
        for path in sorted(folder.rglob('*.m')):frozen[str(path.relative_to(ROOT))]=sha(path)
    (DEST/'BASELINE_MANIFEST.json').write_text(json.dumps(dict(scope='Preserved import, working MATLAB v1 and existing MATLAB drivers before Phase11 changes',files=frozen),indent=2))
    files=[];functions=[]
    for path in sorted(BASE.rglob('*')):
        if not path.is_file():continue
        rel=path.relative_to(BASE).as_posix()
        files.append(dict(path=rel,bytes=path.stat().st_size,extension=path.suffix,sha256=sha(path)))
        if path.suffix=='.m':
            text=path.read_text(encoding='utf-8-sig',errors='replace')
            declaration=next((s.strip() for s in text.splitlines() if re.match(r'^\s*(function|classdef)\b',s)),'SCRIPT')
            functions.append(dict(path=rel,declaration=declaration))
    def table(name,rows):
        with (DEST/name).open('w',newline='',encoding='utf-8') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    table('PROJECT_FILE_INVENTORY.csv',files);table('MATLAB_FUNCTION_INVENTORY.csv',functions)
    previous=ENHANCEMENT/'phase11_calibration/versions/v20261106_01'
    rows=list(csv.DictReader((previous/'PARAMETER_IDENTIFICATION_MATRIX.csv').open(encoding='utf-8-sig')))
    for row in rows:
        row.update(execution_id=meta['execution_id'],created_utc=meta['created_utc'],
                   software_version=meta['desktop_matlab'],input_configuration=meta['input_configuration'],
                   target_parameter_status='OPEN',published_transfer_approved='false',
                   measurement_uncertainty='OPEN: instrument calibration, repeatability, batch and inverse-model covariance must be evaluated',
                   source_verification='ARCHIVED_PRIMARY_TEXT_OR_BASELINE; inspect SOURCE_REVIEW.csv for fresh access status')
        if row['parameter']=='halfCrack':
            row['existing_provisional_value']='0.1'
            row['source']='formal connected_consistent; original 0.001 m illustration retained separately'
        if row['parameter']=='V0':
            row['status']='ASSUMED';row['target_parameter_status']='DECLARED_NORMALIZATION_NOT_INDEPENDENTLY_FITTED'
            row['measurement_method']='Fix V0=1.0754141501457557e-14 m3 from formal nominal shell geometry; estimate sigma0 and m at that reference'
            row['measurement_uncertainty']='No independent sampling uncertainty for a convention; geometry/mapping uncertainty is propagated separately'
        if row['parameter']=='shellNu':
            row['published_range_or_context']='0.37 is a cited FE constitutive input, not a measured target capsule Poisson ratio'
            row['source_page_figure']='Peng p5182 FE constitutive paragraph, archived extracted text; fresh publisher PDF inaccessible'
        if row['parameter']=='shellE':
            row['source_page_figure']='Peng p5181 and Fig5, archived extracted text; fresh publisher PDF inaccessible'
        if row['parameter']=='shellThickness':
            row['published_range_or_context']='2.38 um representative section; not a paired thickness for the 40.28 um diameter group'
        if row['parameter']=='referenceViscosity':
            row['source_verification']='FRESH_PRIMARY_MANUFACTURER_PDF_P2_VISUALLY_CHECKED'
    additions=[
        ('shellYieldStrength','sigma_y','Pa','OPEN','A','Independent onset of permanent deformation with unloading/reloading; do not use 70 MPa FE input as target measurement','Instrumented capsule compression/appropriate micromechanical tension with synchronized imaging'),
        ('shellFractureStrength','sigma_f','Pa','OPEN','A','Cause-classified rupture after verified stress reduction; distinguish from yielding and a deterministic default','Micromechanical load frame, calibrated imaging and matched geometry'),
        ('shellDefectPopulation','defect_geometry','m','OPEN','A','Registered flaw size, density and spatial distribution with resolution/censoring limits','SEM/fractography; TEM only when unresolved'),
        ('surfaceMorphology','roughness_height','m','OPEN','A','Mapped roughness/pores and segmentation repeatability','SEM plus calibrated AFM/profilometry'),
        ('shellCoreAdhesion','G_shell_core','J/m2','OPEN','A','Qualified interface-sensitive observable/inverse model; do not infer a solid-interface G for an inviscid liquid boundary without a definition','Appropriate interface test and chemistry-sensitive microscopy'),
        ('capsuleProcessingHistory','processing_record','category','OPEN','B','Lot, mixing/cure/storage, before/after containment and surviving activity','Traceable process records and paired microscopy/chemical assays'),
        ('competingFailureCause','event_cause','category','OPEN','B','Shell rupture, matrix crack, debond, deflection, penetration, buckling, unresolved labels with blinded adjudication','Synchronized load/crack/capsule/liquid imaging'),
        ('eventTimeResolution','delta_t','s','OPEN','B','Pilot-derived event bracket resolution and load/imaging synchronization uncertainty','Calibrated synchronized acquisition'),
        ('independentBatchVariation','batch_effect','category','OPEN','A','Pilot between-batch variation; specimens are capsules, not camera frames','Independent manufacturing lots and batch-aware analysis'),
    ]
    existing={r['parameter'] for r in rows}
    for name,symbol,unit,value,critical,method,instrument in additions:
        if name in existing:continue
        row={key:'' for key in rows[0]}
        row.update(parameter=name,symbol=symbol,SI_unit=unit,existing_provisional_value=value,
                   published_range_or_context='OPEN: no transferable target range established',
                   target_applicability='Actual PMMA-shell/DCPD-core capsule and cured epoxy process',
                   source='No target measurement supplied',source_page_figure='OPEN',measurement_method=method,
                   instrument=instrument,measurement_uncertainty='OPEN: qualified instrument and pilot uncertainty budget required',
                   priority='CRITICAL',critical_unknown=critical,model_module=name,
                   validation_requirement='Independent batches and matched formulation, temperature and loading domain',status='OPEN',
                   execution_id=meta['execution_id'],created_utc=meta['created_utc'],software_version=meta['desktop_matlab'],
                   input_configuration=meta['input_configuration'],target_parameter_status='OPEN',published_transfer_approved='false',
                   source_verification='NO_TARGET_EVIDENCE')
        rows.append(row)
    table('PARAMETER_IDENTIFICATION_MATRIX.csv',rows)
    table('PARAMETER_REGISTER.csv',rows)
    shutil.copy2(ENHANCEMENT/'PAPER_REVIEW_MATRIX.csv',DEST/'PAPER_APPLICABILITY_BASELINE.csv')
    for name in ('WEIBULL_PARAMETER_ESTIMATION.m','testPhase11Weibull.m','exportSyntheticFitFixture.m','FAILURE_MODE_CLASSIFICATION.csv'):
        shutil.copy2(previous/name,DEST/name)
    summary=json.loads((ENHANCEMENT/'formal_verification/runs/run_c9e315ec-c470-4c95-b927-1bf1101fa23e/summary.json').read_text())
    archived=dict(status=summary['status'],framework={k:summary['framework'][k] for k in ('total','passed','failed','incomplete')},
                  independent={k:summary['independent'][k] for k in ('total','passed','failed','incomplete')},
                  connected=summary['connected'],optimization=summary['optimization'],amendment=summary['connectedFixtureAmendment'],
                  independent_assertions=json.loads((ENHANCEMENT/'formal_verification/runs/run_c9e315ec-c470-4c95-b927-1bf1101fa23e/independent_scalar_checks.json').read_text())['count'],
                  evidence_type='ARCHIVED_EXECUTION_RECORDS_NOT_NEW_R2025a_EXECUTION')
    (DEST/'FORMAL_BASELINE_RECONCILIATION.json').write_text(json.dumps(archived,indent=2))
    # The historical checker writes reports at import/execution. Run only in a
    # copy, never against the immutable formal evidence directory.
    sandbox=DEST/'regression_snapshot/engineering_enhancement'
    shutil.copytree(ENHANCEMENT,sandbox,ignore=shutil.ignore_patterns('__pycache__'))
    print(json.dumps(dict(package=str(DEST),execution_id=meta['execution_id'],frozen_files=len(frozen),
                          imported_files=len(files),matlab_files=len(functions),parameter_rows=len(rows)),indent=2))


if __name__=='__main__':main()
