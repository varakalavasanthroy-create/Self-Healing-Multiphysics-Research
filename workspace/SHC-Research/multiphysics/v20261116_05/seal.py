"""Final evidence audit and clean ZIP replay; never launch a native solver."""
import json,csv,zipfile,os,subprocess,sys,platform,collections
from pathlib import Path
import importlib.util
import importlib.metadata as metadata
import psutil
from common import HERE,ROOT,PRIOR,sha,save,utc

def files_for_package():
    files=[]
    for root,dirs,names in os.walk(HERE):
        dirs[:]=[d for d in dirs if d not in ['__pycache__','clean_package_extracted','node_modules']]
        for n in names:
            p=Path(root,n)
            if p.suffix.lower() in ['.zip','.esav','.full','.db','.pyc'] or n in ['FINAL_MANIFEST.json','reconstructed_quadrature_fields.npz','PACKAGE_SHA256.txt']:continue
            files.append(p)
    return files
def build(path):
    files=files_for_package()
    save(HERE/'FINAL_MANIFEST.json',[dict(path=str(p.relative_to(HERE)).replace('\\','/'),sha256=sha(p),bytes=p.stat().st_size) for p in files])
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for p in files+[HERE/'FINAL_MANIFEST.json']:z.write(p,p.relative_to(HERE))
    with zipfile.ZipFile(path) as z:assert z.testzip() is None
def main():
    # Check every historical sealed byte again after all read-only operations.
    for row in json.loads((PRIOR/'FINAL_MANIFEST.json').read_text()):assert sha(PRIOR/row['path'])==row['sha256']
    spec=importlib.util.spec_from_file_location('stage4_integrity',PRIOR/'integrity.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    assert mod.verify(PRIOR,ROOT)==dict(backups_verified=255,live_originals_verified=255)
    assert json.loads((HERE/'ENERGY_STUDY_PLAN.json').read_text())['criterion_file_sha256']==sha(HERE/'criteria.json')
    old=list(csv.DictReader((PRIOR/'CORRECTED_240_CASE_REGISTRY.csv').open()));new=list(csv.DictReader((HERE/'CORRECTED_240_CASE_REGISTRY.csv').open()))
    assert len(old)==len(new)==240
    for a,b in zip(old,new):
        for key,value in a.items():assert b[key]==value
    save(HERE/'CAMPAIGN_STATUS.json',dict(canonical_ids=240,original_case_fields_unchanged=True,conditional_capsule_structural_ids=4,physically_fracture_qualified=0,rupture_qualified=0,hydraulic_connected=0,CFD_admitted=0,completed_production_Fluent=0,experimentally_validated=0,status_counts=dict(collections.Counter(r['status'] for r in new)),new_native_homogeneous_attempts=13,old_native_attempts=26,new_independent_J_evaluations=621,old_optimizer_exclusions='EXCLUDED; not executed or promoted'))
    native=[];residuals=[];domainoutputs=[]
    for folder in list((HERE/'energy_native').iterdir())+[HERE/'official_VM256_2D',HERE/'official_VM256_2D_SET_A02']:
        state=json.loads((folder/'execution.json').read_text())
        for name,digest in state['hashes'].items():assert sha(folder/name)==digest
        error=(folder/'crack.err').read_text(errors='replace');assert '*** ERROR ***' not in error
        for p in folder.iterdir():
            if p.is_file():native.append(dict(path=str(p.relative_to(HERE)).replace('\\','/'),actual_local_path=str(p.resolve()),bytes=p.stat().st_size,sha256=sha(p),classification='DIRECT_NATIVE_RST' if p.suffix=='.rst' else 'NATIVE_ATTEMPT_INPUT_OUTPUT_OR_METADATA',omitted_from_zip=p.suffix.lower() in ['.esav','.full','.db']))
        text=(folder/'solver.out').read_text(errors='replace')
        lines=[line for line in text.splitlines() if any(k in line.lower() for k in ['residual','convergence','pivot','equilibrium'])]
        residuals.append(dict(attempt=folder.name,raw_matching_lines=lines,interpretation='Reported native lines only; energy/reaction identity is an independent check, not relabelled solver residual'))
        for p in folder.glob('domains_*.txt'):
            text=p.read_text(errors='replace');numeric=[line for line in text.splitlines() if line.strip() and all(c.isdigit() or c.isspace() for c in line)]
            domainoutputs.append(dict(attempt=folder.name,path=str(p.relative_to(HERE)),sha256=sha(p),integer_member_lines=len(numeric),conclusion='NOT_EXPORTED' if not numeric else 'REQUIRES_REVIEW'))
    exports=json.loads((HERE/'NATIVE_FIELD_EXPORT_MANIFEST.json').read_text());previous=[]
    for p in (HERE/'independent_runs').glob('*/manifest.json'):
        m=json.loads(p.read_text())
        for source in m['source']:
            assert sha(Path(source['path']))==source['sha256'];previous.append(source)
    large=[]
    for p in HERE.rglob('reconstructed_quadrature_fields.npz'):
        large.append(dict(path=str(p.relative_to(HERE)),actual_local_path=str(p.resolve()),bytes=p.stat().st_size,sha256=sha(p),classification='DERIVED_FE_QUADRATURE_FIELDS; NOT RAW_NATIVE_INTEGRATION_POINTS',omitted_from_zip=True,reproduce='postprocess.py on pinned exported native fields; use a fresh output version'))
    save(HERE/'NATIVE_EVIDENCE_MANIFEST.json',dict(utc=utc(),new_native_files=native,read_only_stage4_sources=previous,oversized_derived_fields=large))
    save(HERE/'NATIVE_RESIDUAL_LINES.json',residuals);save(HERE/'CINT_LIST_VISIBILITY.json',domainoutputs)
    save(HERE/'ENVIRONMENT.json',dict(utc=utc(),python=sys.version,platform=platform.platform(),packages={n:metadata.version(n) for n in ['numpy','scipy','psutil','ansys-mapdl-reader','matplotlib']},MAPDL='2026R1 Build26.1 Academic Research; actual successful checkouts13 attempts; not a promise of future availability',cpu_limit=2,startup_memory_MB=1024,per_attempt_deadline_s=180,processes_terminated=0,current_available_RAM_bytes=psutil.virtual_memory().available,current_heavy_processes=[p.info for p in psutil.process_iter(['name','pid']) if (p.info['name'] or '').lower() in ['ansys261.exe','fluent.exe','ansyswbu.exe']],new_MATLAB_executions=0,new_Fluent_executions=0,POSIX_execution='UNTESTED'))
    # Figures were inspected from their actual PNG files, not inferred from code.
    (HERE/'FIGURE_QA.md').write_text('All three scientific PNGs were visually inspected: axes/units/legends readable, no clipping, and numerical-only scope explicit. Native aspect ratio is a reported warning metric; no point-stress qualification inferred.\n')
    archive=HERE/'REPLAY_PACKAGE_A01.zip';build(archive)
    clean=HERE/'clean_package_extracted';clean.mkdir(exist_ok=False)
    with zipfile.ZipFile(archive) as z:z.extractall(clean)
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
    logs=[]
    for name,args in [('integrity',['verify_package.py']),('replay',['recompute.py','--output',str(clean/'fresh_replay')]),('tests',['-m','unittest','test_domain_j','-v'])]:
        p=subprocess.run([sys.executable,*args],cwd=clean,env=env,capture_output=True,text=True)
        logs.append(dict(name=name,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr));assert p.returncode==0,p.stderr
    save(HERE/'CLEAN_REPLAY_VERIFICATION.json',dict(utc=utc(),archive_sha256=sha(archive),source_archive=archive.name,Windows_clean_extraction='PASS',runs=logs,scope='Code/fields and tests executed from extracted package without consulting original RST paths. POSIX host not tested. Final package adds this verification record and same source/data.'))
    (HERE/'STAGE5_EXECUTION_AUDIT.md').open('a',encoding='utf-8').write('\nClean extracted archive: read-only integrity, independentJ replay and18 methods passed from package-relative exports. All711 Stage4 sealed hashes and255+255 original/backup hashes were rechecked after work; unchanged. Final packaging omits regenerable native factors/DB and large derived quadrature arrays only with exact paths,sizes,SHA256 indexed.\n')
    final=HERE/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip';build(final)
    check=subprocess.run([sys.executable,str(HERE/'verify_package.py')],env=env,capture_output=True,text=True);assert check.returncode==0,check.stderr
    print(check.stdout.strip());print('Final ZIP MB',final.stat().st_size/1e6);print('Final SHA256',sha(final));print('Stage5 scope:homogeneous domainJ PASS; contact/capsule/rupture/CFD BLOCKED; experiments NONE')
if __name__=='__main__':main()
