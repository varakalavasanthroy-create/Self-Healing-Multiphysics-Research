"""Assemble actual desktop evidence without promoting scientific claims."""
import csv
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
REPORT=ROOT/'reports/analytical-import'


def main():
    inventory=list(csv.DictReader((REPORT/'inventory.csv').open(encoding='utf-8')))
    changed=[]
    for row in inventory:
        if row['status']!='staged':continue
        path=ROOT/'imports/analytical-9e20085dd0f6'/row['path']
        if hashlib.sha256(path.read_bytes()).hexdigest()!=row['sha256']:changed.append(row['path'])
    if changed:raise ValueError('Imported source preservation failed')
    with sqlite3.connect(ROOT/'cases/analytical-jobs.sqlite') as db:
        jobs=db.execute('SELECT request_id,state,result FROM analytical_jobs').fetchall()
    completed=[row for row in jobs if row[1]=='COMPLETED']
    if not completed:raise ValueError('No completed analytical job')
    output=Path(completed[-1][2])
    verification=json.loads((output/'desktop_verification.json').read_text())
    upstream=json.loads((ROOT/'models/analytical-v1/UPSTREAM_SOURCE_HASHES.json').read_text())
    modifications=[]
    for rel,digest in upstream.items():
        path=ROOT/'models/analytical-v1/engineering_enhancement'/rel
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:modifications.append(rel)
    commands=[
        ('desktop_python',[sys.executable,'-m','pytest','tests','-q'],ROOT),
        ('evidence_pipeline',[sys.executable,'-m','unittest','discover','-s','models/analytical-v1/engineering_enhancement/phases12_18/v20261106_01','-p','test_evidence_pipeline.py','-v'],ROOT),
    ]
    checks={}
    for label,command,cwd in commands:
        proc=subprocess.run(command,cwd=cwd,capture_output=True,text=True,timeout=90)
        (REPORT/(label+'.log')).write_text(proc.stdout+proc.stderr)
        checks[label]={'exit_code':proc.returncode,'log':str(REPORT/(label+'.log'))}
        if proc.returncode:raise ValueError('Verification failed: '+label)
    counts={name:{key:verification[name][key] for key in ('total','passed','failed','incomplete')}
            for name in ('framework','independent_mechanics','weibull_inference','phase12_18','portable_kernel_checks')}
    artifacts={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in output.iterdir() if p.is_file()}
    record=dict(scope='Archive audit and desktop mathematical/software verification; no physical validation',
                archive_sha256=json.loads((REPORT/'summary.json').read_text())['source_sha256'],
                imported_files_verified=sum(r['status']=='staged' for r in inventory),import_changed_files=changed,
                working_copy_changes=modifications,matlab_version=verification['matlabVersion'],
                required_matlab_tests=counts,optional_excluded_tests=verification['optionalExcludedTests'],
                latest_output=str(output),artifact_sha256=artifacts,python_checks=checks,
                prefect_flow_run='9a8f1e5a-01a0-44e7-81d3-1668e5a82f37',
                duplicate_status_flow_run='040b9a39-0f64-437a-a2f5-2b2e8c39d630',
                duplicate_request_id=completed[-1][0],
                gmail={'status':'PROVIDER_ACCEPTED','message_id':'1a1b0f674a43aaff','scope':'One app-connector notification; not unattended OAuth provisioning'},
                telegram='NOT_SENT_NO_CONFIGURED_CHAT_ID_OR_ROTATED_TOKEN',
                mechanical='NOT_EXECUTED_FOR_IMPORTED_MODEL',fluent='NOT_EXECUTED_FOR_IMPORTED_MODEL',
                unattended_analytical_schedule='NOT_ENABLED_PENDING_SOLVER_AND_NOTIFICATION_ACCEPTANCE')
    (REPORT/'desktop_audit.json').write_text(json.dumps(record,indent=2))
    print(json.dumps({k:v for k,v in record.items() if k not in ('artifact_sha256','python_checks')},indent=2))


if __name__=='__main__':main()
