"""Assemble actual audit evidence; no model run, measurement or validation invented."""
from pathlib import Path
import csv
import hashlib
import json
import re
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parent
ENHANCEMENT=ROOT.parent
FRAMEWORK=ENHANCEMENT/'framework'
WORKSPACE=ENHANCEMENT.parent
PRODUCTION=WORKSPACE.parent/'matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2'


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def rows(path):
    with path.open(newline='',encoding='utf-8-sig') as stream:return list(csv.DictReader(stream))


def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def save(path,value):path.write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')


def latest(pattern):return max((ROOT/'execution').glob(pattern),key=lambda p:p.stat().st_mtime)


def main():
    before_file=latest('independent_before_fixes_*.json')
    after_file=latest('independent_after_fixes_*.json')
    regression_file=latest('framework_after_independent_audit_*.json')
    before=load(before_file);after=load(after_file);regression=load(regression_file)
    assert before['passed']==14 and before['failed']==2
    assert after['passed']==after['total']==16 and after['failed']==after['incomplete']==0
    assert regression['passed']==regression['total']==53 and regression['failed']==regression['incomplete']==0
    sensitivity_dir=max((ROOT/'execution').glob('sensitivity_revision_*'),key=lambda p:p.stat().st_mtime)
    new=load(sensitivity_dir/'sensitivity_assumptions.json')
    old=load(FRAMEWORK/'results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/sensitivity_assumptions.json')
    comparison={'previousSampledPeakPa':old['baselineResponses'][0],
        'revisedSampledPeakPa':new['baselineResponses'][0],
        'relativePeakIncrease':new['baselineResponses'][0]/old['baselineResponses'][0]-1,
        'previousWeibullProbability':old['baselineResponses'][2],
        'revisedWeibullProbability':new['baselineResponses'][2],
        'scope':'Conditional synthetic sensitivity baseline; no target strength or experimental validation'}
    assert new['baselineResponses'][0]>=old['baselineResponses'][0]
    assert new['baselineResponses'][2]==old['baselineResponses'][2]

    changes=[];after_rows=[]
    for row in rows(ROOT/'execution/source_before.csv'):
        path=Path(row['Path']);actual=digest(path)
        after_rows.append({'Path':str(path),'Bytes':path.stat().st_size,'SHA256':actual})
        if actual!=row['SHA256']:
            changes.append({'path':path.relative_to(WORKSPACE).as_posix(),
                            'beforeSHA256':row['SHA256'],'afterSHA256':actual})
    expected={'engineering_enhancement/framework/+shm/+mechanics/mixedModeFractureCriterion.m',
              'engineering_enhancement/framework/+shm/+damage/volumetricWeibull.m',
              'engineering_enhancement/framework/+shm/runConditionalSensitivity.m'}
    assert {row['path'] for row in changes}==expected,'Unexpected audited-source changes.'
    with (ROOT/'execution/source_after.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=['Path','Bytes','SHA256']);writer.writeheader();writer.writerows(after_rows)
    original_changes=[]
    for row in rows(ENHANCEMENT/'phase1_audit/CORE_SOURCE_COVERAGE.csv'):
        path=PRODUCTION/row['Path']
        if not path.is_file() or digest(path)!=row['SHA256']:original_changes.append(row['Path'])
    archive_changes=[]
    for row in rows(WORKSPACE/'analysis/source_inventory.csv'):
        path=WORKSPACE/row['Path']
        if not path.is_file() or digest(path)!=row['SHA256']:archive_changes.append(row['Path'])
    assert not original_changes and not archive_changes,'Original preservation failed.'

    lab=load(ROOT/'calibration_experiments/execution/execution_record.json')
    assert lab['software_checks_passed'] and lab['material_observations_generated']==0
    assert not lab['ANSYS_Mechanical_run'] and not lab['ANSYS_Fluent_run']
    regression_check=next(item for item in lab['checks'] if item['name']=='synthetic_regression')
    lab_log=(ROOT/'calibration_experiments'/regression_check['stderr_path']).read_text(encoding='utf-8-sig')
    count_match=re.search(r'Ran (\d+) tests?',lab_log)
    assert count_match and int(count_match.group(1))==23
    summary={'scope':'Independent code audit and calibration/experimental readiness; not physical validation',
        'independentBefore':{'record':before_file.relative_to(ROOT).as_posix(),'passed':14,'failed':2},
        'independentAfter':{'record':after_file.relative_to(ROOT).as_posix(),'passed':16,'failed':0,'incomplete':0},
        'frameworkRegression':{'record':regression_file.relative_to(ROOT).as_posix(),'passed':53,'failed':0,'incomplete':0},
        'sourceChanges':changes,'permanentRegressionFile':'../framework/tests/testAuditRegressions.m',
        'sensitivityRevision':sensitivity_dir.relative_to(ROOT).as_posix(),'sensitivityComparison':comparison,
        'ANSYS_Mechanical':'DEFERRED_BY_USER','ANSYS_Fluent':'DEFERRED_BY_USER',
        'targetFormulation':'OPEN_NOT_CONFIRMED','targetCalibration':'NOT_PERFORMED',
        'experiments':'PROTOCOLS_READY_NO_REAL_MEASUREMENTS','scientificValidation':'NOT_VALIDATED',
        'labSoftwareChecksRecord':'calibration_experiments/execution/execution_record.json',
        'labSyntheticTestsPassed':int(count_match.group(1)),
        'sourcePreservation':{'originalMatlabFilesChecked':128,'changedOriginalMatlabFiles':original_changes,
                              'archiveFilesChecked':286,'changedArchiveFiles':archive_changes}}
    save(ROOT/'AUDIT_SUMMARY.json',summary)
    save(FRAMEWORK/'AUDIT_REVISION.json',{
        'currentAudit':'../priority_validation/AUDIT_SUMMARY.json',
        'earlierReleaseManifestSHA256':digest(FRAMEWORK/'DELIVERY_MANIFEST.csv'),
        'earlierReleaseManifestScope':'Historical preceding release, retained unchanged',
        'sourceChanges':changes,'independentTestsPassed':16,'frameworkRegressionsPassed':53,
        'ANSYS_Mechanical':'DEFERRED_BY_USER','ANSYS_Fluent':'DEFERRED_BY_USER',
        'targetFormulation':'OPEN_NOT_CONFIRMED','experimentalValidation':'NOT_PERFORMED'})
    save(ROOT/'HANDOVER_CHECKS.json',{'status':'PREPARING'})
    if not (ROOT/'MANIFEST.csv').exists():
        (ROOT/'MANIFEST.csv').write_text('root,path,bytes,sha256\n',encoding='utf-8')
    bad_links=[];bad_csv=[]
    for path in ROOT.rglob('*.md'):
        for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',path.read_text(encoding='utf-8-sig')):
            target=unquote(target.strip('<>').split('#',1)[0])
            if not target or target.startswith(('http:','https:','mailto:')):continue
            target=re.sub(r':\d+$','',target)
            if not (path.parent/target).exists():bad_links.append({'file':str(path.relative_to(ROOT)),'target':target})
    for path in ROOT.rglob('*.csv'):
        with path.open(newline='',encoding='utf-8-sig') as stream:content=list(csv.reader(stream))
        if not content:bad_csv.append({'file':str(path.relative_to(ROOT)),'error':'empty'});continue
        for i,row in enumerate(content[1:],2):
            if len(row)!=len(content[0]):bad_csv.append({'file':str(path.relative_to(ROOT)),'row':i})
    checks={'status':'PASSED' if not bad_links and not bad_csv else 'NEEDS_WORK',
        'originalSourcesPreserved':not original_changes and not archive_changes,
        'brokenLocalLinks':bad_links,'malformedCsvRows':bad_csv,
        'actualExecutionRecordsChecked':True,'scientificValidation':'NOT_PERFORMED'}
    save(ROOT/'HANDOVER_CHECKS.json',checks)
    manifest=[]
    for path in sorted(ROOT.rglob('*')):
        if not path.is_file() or '__pycache__' in path.parts or path==ROOT/'MANIFEST.csv':continue
        manifest.append({'root':'priority_validation','path':path.relative_to(ROOT).as_posix(),
                         'bytes':path.stat().st_size,'sha256':digest(path)})
    for rel in sorted(expected|{'engineering_enhancement/framework/tests/testAuditRegressions.m',
                                'engineering_enhancement/framework/AUDIT_REVISION.json',
                                'engineering_enhancement/framework/README.md'}):
        path=WORKSPACE/rel
        manifest.append({'root':'workspace','path':rel,'bytes':path.stat().st_size,'sha256':digest(path)})
    with (ROOT/'MANIFEST.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=['root','path','bytes','sha256']);writer.writeheader();writer.writerows(manifest)
    print(json.dumps({'checks':checks,'independentTests':16,'frameworkRegressions':53,
        'sourceChanges':len(changes),'sensitivityComparison':comparison,'manifestFiles':len(manifest)},indent=2))
    assert checks['status']=='PASSED','Handover issues must be resolved.'


if __name__=='__main__':main()
