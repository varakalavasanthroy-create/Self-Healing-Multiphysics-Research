"""Read-only recovery audit; creates a new versioned evidence record only."""
from pathlib import Path
import csv, datetime, hashlib, importlib.metadata, json, shutil, sys, urllib.request
import psutil
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[2]
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def save(p,d):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    t=p.with_suffix('.tmp');t.write_text(json.dumps(d,indent=2,allow_nan=False),encoding='utf-8');t.replace(p)
def run():
    if (BASE/'BASELINE.json').exists():raise FileExistsError('Audit baseline already reserved')
    paths=[ROOT/'scripts/phone_dashboard.py',ROOT/'scripts/healing_dashboard.py',ROOT/'scripts/run_healing_native.py',ROOT/'workflows/evidence_research.py']
    paths+=list((ROOT/'research/engineering/v20261106_01/ansys').glob('*.py'))
    paths+=list((ROOT/'research/evidence_workflow/v20261108_01/adapters').glob('*.*'))
    paths+=[ROOT/'research/engineering/v20261106_01/ansys/verification_parameters.json',ROOT/'microcapsule_geometry_library/validation/STEP_REPAIR_RESULTS.json']
    paths+=list((ROOT/'models/analytical-v1/engineering_enhancement/framework').rglob('*.m'))
    state={'execution_id':BASE.name,'observed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':sys.version,'files':{p.relative_to(ROOT).as_posix():sha(p) for p in paths if p.is_file()}}
    save(BASE/'BASELINE.json',state)
    old=ROOT/'research/engineering/v20261106_01/raw_solver';cases=[]
    for p in sorted(old.glob('*/execution.json')):
        d=json.loads(p.read_text());c={k:d.get(k) for k in ['kind','family','mesh_level','status','elapsed_seconds','solver_error_markers','solver_warning_markers']};c['folder']=p.parent.relative_to(ROOT).as_posix()
        check=d.get('output_checksums',{});c['csv_hashes_match']=bool(check) and all((p.parent/n).is_file() and sha(p.parent/n)==h for n,h in check.items());c['binary_result_present']=any(p.parent.glob('*.rst'))
        c['classification']='EXECUTED_BUT_NOT_VERIFIED' if c['csv_hashes_match'] and c['binary_result_present'] else 'UNVERIFIED'
        cases.append(c)
    packages={}
    for n in ['ansys-mapdl-core','ansys-mechanical-core','ansys-fluent-core','ansys-dpf-core','prefect','numpy','matplotlib','pymupdf','pyvista']:
        try:packages[n]=importlib.metadata.version(n)
        except importlib.metadata.PackageNotFoundError:packages[n]='NOT_INSTALLED_IN_THIS_ENVIRONMENT'
    jobs=[]
    for identifier in ['e57b011e-6e18-4ae5-8401-6a25a6a5bcbb','54323429-978f-4216-bc0e-b31eaec60c62']:
        try:
            with urllib.request.urlopen('http://127.0.0.1:4200/api/flow_runs/'+identifier,timeout=10) as r:d=json.load(r)
            jobs.append({'id':identifier,'state':d['state']['type'],'name':d['name']})
        except Exception as e:jobs.append({'id':identifier,'state':'UNVERIFIED','error_type':type(e).__name__})
    report={'execution_id':BASE.name,'observed_utc':state['observed_utc'],'packages':packages,'matlab_executable':shutil.which('matlab'),'ansys_directory':'C:/Program Files/ANSYS Inc/v261','license_scope':'Native checkout establishes only the executed solver; other product entitlements remain UNVERIFIED','active_solver_processes':[p.info for p in psutil.process_iter(['pid','name']) if (p.info['name'] or '').lower() in {'ansys261.exe','fl2610.exe','fluent.exe','matlab.exe'}],'available_ram_GiB':psutil.virtual_memory().available/1024**3,'free_disk_GiB':shutil.disk_usage(ROOT).free/1024**3,'previous_prefect_jobs':jobs,'legacy_structural_cases':cases,'original_sources_modified':0,'experimental_validation':'NOT_ESTABLISHED'}
    save(BASE/'ENVIRONMENT_AND_RECOVERY_AUDIT.json',report)
    print(json.dumps({'baseline_files':len(state['files']),'legacy_cases':len(cases),'matched_csv_cases':sum(c['csv_hashes_match'] for c in cases),'prefect':jobs,'ram_GiB':report['available_ram_GiB'],'packages':packages},indent=2))
if __name__=='__main__':run()
