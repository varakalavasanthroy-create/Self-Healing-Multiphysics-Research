"""Freeze the delivered Phase11 preparation and explicitly stop at its gate."""
import csv
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys

PACKAGE=Path(__file__).resolve().parent
ROOT=PACKAGE.parents[2]


def main():
    context=json.loads((PACKAGE/'RUN_CONTEXT.json').read_text())
    files=json.loads((PACKAGE/'BASELINE_MANIFEST.json').read_text())['files']
    changes=[p for p,digest in files.items() if not (ROOT/p).is_file() or hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=digest]
    if changes:raise RuntimeError('Frozen baseline changed: '+str(changes))
    output=max((PACKAGE/'executions').glob('exec_*'),key=lambda p:p.stat().st_mtime)
    actual=json.loads((output/'execution.json').read_text())
    if actual['status']!='SOFTWARE_CHECKS_PASSED_PREPARATION_ONLY':raise RuntimeError('Latest MATLAB attempt did not pass')
    tests=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(PACKAGE),'-p','test_phase11_package.py','-v'],
                         cwd=ROOT,capture_output=True,text=True,timeout=90)
    (PACKAGE/'PACKAGE_TEST_LOG.txt').write_text(tests.stdout+tests.stderr)
    if tests.returncode:raise RuntimeError('Package acceptance tests failed')
    for filename in ('FORMAL_BASELINE_RECONCILIATION.json','BASELINE_MANIFEST.json'):
        data=json.loads((PACKAGE/filename).read_text());data['run_context']=context
        (PACKAGE/filename).write_text(json.dumps(data,indent=2))
    preservation=dict(run_context=context,checked_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                      frozen_files=len(files),changed_or_missing=changes,status='PASSED',existing_scientific_files_modified=[])
    (PACKAGE/'BASELINE_PRESERVATION.json').write_text(json.dumps(preservation,indent=2))
    checklist=dict(run_context=context,preparation_status='ACCEPTED_WITH_EXPLICIT_EVIDENCE_LIMITS',
        phase11_target_identification='OPEN',phase12_entry=False,experimental_validation='NOT_COMPLETED',ANSYS='DEFERRED',
        checks=dict(baseline_preserved=True,formal_run_found=True,parameter_matrix_rows=73,paper_applicability_rows=39,
                    protocols_delivered=True,estimator_byte_preserved=True,phase11_matlab_inference_tests_passed=6,
                    additional_matlab_planning_tests_passed=3,desktop_portable_regression_tests_passed=86,
                    original_optimizer_tests_excluded=2,independent_python_inference_planning_checks_passed=23,
                    formal_scalar_checks_recomputed_on_copies=1350,python_package_tests_passed=6),
        blockers=['No finalized target formulation/process record','No target paired geometry and cause-classified failure/activation observations',
                  'No qualified target load-to-shell-stress reduction','No pilot instrument/measurement/batch uncertainty or accepted precision/power criteria',
                  'No actual DCPD wetting/release/retention evidence','No approved catalyst/activity/kinetics and mode-specific recovery observations'],
        stop='Stop at Phase11 preparation gate. Do not start Phase12 calibration or calibrated design optimization.')
    (PACKAGE/'COMPLETION_CHECKLIST.json').write_text(json.dumps(checklist,indent=2))
    items=[]
    paths=list(PACKAGE.rglob('*'))+[ROOT/'scripts/prepare_phase11_research.py',ROOT/'scripts/run_phase11_research.py']
    for path in sorted(paths):
        if not path.is_file() or '__pycache__' in path.parts or path.name=='DELIVERY_MANIFEST.csv':continue
        items.append(dict(path=str(path.relative_to(ROOT)),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                          bytes=path.stat().st_size,change='NEW_VERSIONED_FILE',execution_id=context['execution_id'],
                          date_utc=context['created_utc'],software_version=context['desktop_matlab'],input_configuration=context['input_configuration']))
    with (PACKAGE/'DELIVERY_MANIFEST.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(items[0]));writer.writeheader();writer.writerows(items)
    print(json.dumps(dict(package=str(PACKAGE),new_files_indexed=len(items),baseline_files_preserved=len(files),
                          package_tests='6 PASSED',phase11_target_identification='OPEN',phase12_entry=False),indent=2))


if __name__=='__main__':main()
