"""Pin scientific source evidence and run only the reviewed read-only verifier."""
import csv,io,json,sqlite3,subprocess,sys,zipfile,shutil,re
from pathlib import Path
from discover import HERE,ROOT,sha,save,redact
def main():
    versions=['v20261115_01','v20261115_02','v20261116_03','v20261116_04','v20261116_05','v20261116_06','v20261116_06B','v20261116_06C','v20261116_06C2']
    keys={'ANALYSIS_AND_RUN_STATUS.md','EXECUTION_RESULTS.md','CURRENT_STATE_AUDIT.md','FRACTURE_ADMISSION.json','STAGE4_EXECUTION_AUDIT.md','STAGE5_EXECUTION_AUDIT.md','STAGE6_EXECUTION_AUDIT.md','STAGE6B_EXECUTION_AUDIT.md','STAGE6C_EXECUTION_AUDIT.md','STAGE6C2_EXECUTION_AUDIT.md','STAGE6B_CONTACT_ADMISSION.json','STAGE6C_CONTACT_ADMISSION.json','STAGE6C2_CONTACT_ADMISSION.json','CONTACT_SOLVER_ROOT_CAUSE.md','J_SUMMARY.json','ENERGY_RELEASE_CHECK.json','NATIVE_CINT_ROOT_CAUSE_REPORT.md','CONTACT_MEASUREMENT_RECONCILIATION.csv','CONTACT_MESH_SENSITIVITY.csv','SPATIAL_PRESSURE_CONVERGENCE.csv','ORIGINAL_NORMS_REPRODUCED.csv','FORCE_RECONCILIATION_SUMMARY.json','BASELINE_CLAIMS_RECHECK.json','TARGETED_ASSESSMENT.json','criteria.json','FROZEN_STAGE6C_CRITERIA.json','CORRECTED_240_CASE_REGISTRY.csv','EXECUTION_REGISTRY_240.csv','NEXT_EXECUTABLE_ACTIONS.md','FAILURE_REGISTER.csv','TEST_RESULTS.log','INDEPENDENT_TEST_RESULTS.json','INDEPENDENT_DOMAIN_J_METHOD.md','CONDENSATION_DERIVATION.md','PORTABILITY_VERIFICATION.json'}
    files=[];snapshot=HERE/'evidence_snapshots';snapshot.mkdir(exist_ok=True)
    for version in versions:
        folder=ROOT/'multiphysics'/version
        for p in sorted(folder.iterdir()):
            if p.is_file() and (p.name in keys or p.name.endswith(('MANIFEST.json','MANIFEST_RELATIVE.json'))):files.append(p)
    for p in [ROOT/'docs/BLOCKERS.md',ROOT/'pyproject.toml',ROOT/'microcapsule_geometry_library/configurations/all_cases.json',ROOT/'shc/reasoning_graph.py',ROOT/'shc/evidence.py',ROOT/'shc/local_scientific_team.py',ROOT/'workflows/analytical.py',ROOT/'workflows/local_scientific_team.py']:
        if p.exists():files.append(p)
    # Native input/output samples are inspected, not treated as complete field validation.
    native=[]
    for sub in ['multiphysics/v20261116_06C2/TARGETED_NATIVE_REFINEMENT/AXIAL_EDGE_COSINE_A01','multiphysics/v20261116_06C2/NATIVE_METADATA_PROBE']:
        for name in ['crack.inp','solver.out','crack.err','execution.json','PROVENANCE.json','INPUT_MANIFEST.json','PLAN.json','target_ids.csv']:
            p=ROOT/sub/name
            if p.exists():files.append(p);native.append(p)
    records=[]
    for p in dict.fromkeys(files):
        rel=p.relative_to(ROOT).as_posix();dest=snapshot/rel;dest.parent.mkdir(parents=True,exist_ok=True)
        h=sha(p)
        if not dest.exists():shutil.copy2(p,dest)
        if sha(dest)!=h:raise RuntimeError('Snapshot mismatch '+rel)
        records.append(dict(workspace_relative=rel,original_path=str(p),snapshot_path=dest.relative_to(HERE).as_posix(),size=p.stat().st_size,sha256=h,scope='SOURCE_INTEGRITY_AND_CONTENT_REVIEW_NOT_FIELD_VALIDATION'))
    # Include the three original pressure-point snapshots for independent offline norm replay.
    for p in sorted((ROOT/'multiphysics/v20261116_06C2/PACKAGED_SOURCES').glob('compression*_fields.json')):
        dest=snapshot/'pressure_fields'/p.name;dest.parent.mkdir(exist_ok=True)
        if not dest.exists():shutil.copy2(p,dest)
        records.append(dict(workspace_relative=p.relative_to(ROOT).as_posix(),original_path=str(p),snapshot_path=dest.relative_to(HERE).as_posix(),size=p.stat().st_size,sha256=sha(p),scope='HASH_PINNED_NATIVE_NEAREST_GAUSS_EXPORT'))
    save('SCIENTIFIC_SOURCE_MANIFEST.json',records)
    cmd=[sys.executable,'-B',str(ROOT/'multiphysics/v20261116_06C2/offline_verify.py'),'--live-root',str(ROOT)]
    q=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True);(HERE/'LATEST_EVIDENCE_READONLY_VERIFY.log').write_text(q.stdout+q.stderr)
    save('LATEST_EVIDENCE_READONLY_VERIFY.json',dict(command=cmd,returncode=q.returncode,output=q.stdout.strip(),stderr=q.stderr[:1000],new_solver_runs=0))
    if q.returncode:raise RuntimeError('Latest scientific evidence integrity rejected')
    db=ROOT/'multiphysics/v20261115_02/campaign.sqlite';before=sha(db)
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as c:
        c.execute('PRAGMA query_only=ON');tables=[r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")];counts={t:c.execute('SELECT count(*) FROM "'+t.replace('"','""')+'"').fetchone()[0] for t in tables};schema={t:[x[1] for x in c.execute('PRAGMA table_info("'+t.replace('"','""')+'")')] for t in tables}
    if sha(db)!=before:raise RuntimeError('Historical campaign DB changed')
    save('HISTORICAL_DATABASE_READONLY_AUDIT.json',dict(path=str(db),sha256=before,tables=counts,columns=schema,mode='mode=ro plus PRAGMA query_only; no EvidenceStore constructor',unchanged=True))
    package=ROOT/'multiphysics/v20261116_06C2/REPRODUCIBLE_EVIDENCE_PACKAGE.zip';expected=json.loads((package.parent/'PACKAGE_SHA256.json').read_text())
    assert sha(package)==expected['sha256']
    with zipfile.ZipFile(package) as z:bad=z.testzip();entries=len(z.namelist())
    save('LATEST_PACKAGE_CHECK.json',dict(path=str(package),sha256=expected['sha256'],crc_bad_entry=bad,entries=entries,extracted=False))
    print(json.dumps(dict(source_snapshots=len(records),latest_readonly_verifier=q.returncode,latest_package_CRC=bad,SQLite_tables=counts,heavy_solver_runs=0)))
if __name__=='__main__':main()
