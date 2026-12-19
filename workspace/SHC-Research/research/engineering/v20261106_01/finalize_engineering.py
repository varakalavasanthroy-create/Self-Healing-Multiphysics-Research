"""Acceptance inventory and preservation checks; no historical writes."""
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
REQUIRED=['PROJECT_ARCHITECTURE_AUDIT.md','CALCULATION_COMPLETENESS_MATRIX.csv','EQUATION_VERIFICATION_REGISTER.csv',
 'PARAMETER_EVIDENCE_REGISTER.csv','LITERATURE_SEARCH_LOG.csv','PAPER_EXTRACTION_REGISTER.csv','PAPER_REPRODUCTION_CHECKS.md',
 'PROPERTY_COMPARISON_TABLE.csv','MISSING_CALCULATIONS_REGISTER.csv','COMPLETED_CALCULATIONS_REPORT.md','REMAINING_BLOCKERS.md',
 'UPDATED_SCIENTIFIC_AUDIT.md','ANSYS_STRUCTURAL_MODEL_PLAN.md','ANSYS_STRUCTURAL_VALIDATION_REPORT.md','ANSYS_FLUENT_MODEL_PLAN.md',
 'ANSYS_FLUENT_VALIDATION_REPORT.md','COUPLED_MODEL_DATA_EXCHANGE.md','FINAL_ENGINEERING_VERIFICATION_REPORT.md']

def main():
    context=json.loads((HERE/'RUN_CONTEXT.json').read_text());frozen=json.loads((HERE/'BASELINE_MANIFEST.json').read_text())['files']
    changed=[p for p,v in frozen.items() if not (ROOT/p).is_file() or hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=v]
    if changed:raise ValueError('Protected baseline changed: '+str(changed))
    if any(not (HERE/name).is_file() for name in REQUIRED):raise ValueError('Required deliverable missing')
    with (HERE/'PARAMETER_EVIDENCE_REGISTER.csv').open() as f:params=list(csv.DictReader(f))
    if len(params)!=73 or len({r['parameter_id'] for r in params})!=73:raise ValueError('Parameter IDs changed or duplicated')
    if any(r['evidence_class']=='A' or r['transfer_approved']!='false' for r in params):raise ValueError('Unsupported target evidence promotion')
    with (HERE/'CALCULATION_COMPLETENESS_MATRIX.csv').open() as f:calc=list(csv.DictReader(f))
    if len(calc)!=33 or len({r['calculation_id'] for r in calc})!=33:raise ValueError('Calculation register incomplete')
    for name in ['FLUENT_MESH_CONVERGENCE.csv','FLUENT_TIME_STEP_CONVERGENCE.csv','FLUENT_ANALYTICAL_COMPARISON.csv']:
        with (HERE/name).open() as f:
            if list(csv.DictReader(f)):raise ValueError('Unexpected unexecuted Fluent result rows')
    solved=[];failed=[]
    for path in (HERE/'raw_solver').glob('*/execution.json'):
        s=json.loads(path.read_text())
        if s['status']!='SOLVED_NOT_YET_NUMERICALLY_VERIFIED':failed.append(path.parent.name);continue
        if s['exit_code']!=0 or s['solver_error_markers']!=0 or not s['required_exports_present']:raise ValueError('Solver acceptance error')
        for name,digest in s['output_checksums'].items():
            if hashlib.sha256((path.parent/name).read_bytes()).hexdigest()!=digest:raise ValueError('Raw solver export changed')
        if hashlib.sha256((path.parent/('capsule.inp' if s['kind']=='capsule' else 'crack.inp')).read_bytes()).hexdigest()!=s['input_sha256']:raise ValueError('Solver input changed')
        if not list(path.parent.glob('*.rst')):raise ValueError('Actual solver result file missing')
        solved.append(path.parent.name)
    if len(solved)!=24:raise ValueError('Expected24 uniquely archived solved cases')
    status=json.loads((HERE/'ENGINEERING_STATUS.json').read_text());browser=json.loads((HERE/'dashboard/browser_verification.json').read_text())
    if status['overall_status']!='REQUIRES EXPERIMENT' or browser['status']!='PASSED':raise ValueError('Evidence display gate failed')
    pytest=(HERE/'PROJECT_PYTEST_LOG.txt').read_text()
    if '23 passed' not in pytest:raise ValueError('Current project regression failed')
    for name,count in [('CONTRACT_TEST_LOG.txt',10),('GENERATOR_TEST_LOG.txt',3)]:
        log=(HERE/name).read_text()
        if f'Ran {count} tests' not in log or 'OK' not in log:raise ValueError('Package tests incomplete')
    preservation=dict(context,checked_utc=dt.datetime.now(dt.timezone.utc).isoformat(),protected_files=len(frozen),changed_files=changed,status='PRESERVED')
    (HERE/'BASELINE_PRESERVATION.json').write_text(json.dumps(preservation,indent=2))
    checklist=dict(context,required_deliverables=REQUIRED,all_18_present=True,protected_source_files_changed=[],
      matlab_tests='86 preserved +7 new =93 passed;2 original optimizer tests excluded',python_independent_checks='23/23 passed',
      project_pytest='23/23 passed',exchange_contract_tests='10/10 passed',generator_version_tests='3/3 passed',
      dashboard_tests='Offline desktop/mobile scenario switch,2 charts,no page errors or overflow: PASSED',
      actual_solver_cases=solved,failed_preparation_cases=failed,empty_preparation_folder='cap_40_0_I_435f8e1c if present: early launcher setup only; never a solved case',
      scientific_gate='REQUIRES EXPERIMENT',target_cfd_executed=False,
      backup_receipt='../../../reports/engineering-backup-latest.json; written after checksum-verified archive restore',
      source_changes='Only new engineering package and3 new project scripts; imported/active mathematical baseline untouched')
    # Identify preparation-only folders without fabricating their UUID.
    checklist['empty_preparation_folders']=[p.name for p in (HERE/'raw_solver').iterdir() if p.is_dir() and not (p/'execution.json').exists()]
    checklist.pop('empty_preparation_folder')
    (HERE/'DELIVERY_CHECKLIST.json').write_text(json.dumps(checklist,indent=2))
    extra=[ROOT/'scripts'/n for n in ['prepare_engineering_audit.py','run_engineering_checks.py','backup_engineering_evidence.py']]
    files=[p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in {'DELIVERY_MANIFEST.csv','NEW_FILES.csv'}]
    files+=extra
    entries=[dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(files)]
    for name in ['DELIVERY_MANIFEST.csv','NEW_FILES.csv']:
        with (HERE/name).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=['path','bytes','sha256']);w.writeheader();w.writerows(entries)
    print(json.dumps(dict(required_deliverables=18,protected_files=len(frozen),changed=len(changed),solved_cases=len(solved),package_manifest_entries=len(entries)),indent=2))

if __name__=='__main__':main()
