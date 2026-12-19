"""Immutable diagnostic record and verified archive of COMPLETED data only."""
import datetime,hashlib,json,shutil,sqlite3,sys,zipfile
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT))
from shc.healing_registry import register,retrieve,DB
from workflows.evidence_research import verify_baseline
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
def main():
    name='CFD01_L0_A07';verified_baseline=verify_baseline();video=BASE/'12_animation_videos'/name
    proofs=[BASE/'14_numerical_verification'/f'{name}_acceptance.json',BASE/'14_numerical_verification'/f'{name}_evidence_animation.json',BASE/'14_numerical_verification'/f'{name}_native_readback/RESULT.json',BASE/'13_matlab_validation'/name/'MATLAB_VALIDATION_AND_VIDEO.json',video/'NATIVE_VIDEO_VERIFICATION.json']
    for p in proofs:assert p.is_file()
    # Preserve the exact result-rendering/encoding sources after their executed checks.
    sources=video/'source_snapshots';sources.mkdir(exist_ok=False)
    for p in [BASE/'scripts/render_release.py',BASE/'scripts/native_movie.py',BASE/'scripts/evidence_postprocess.py',BASE/'scripts/readback_states.py',BASE/'scripts/verify_evidence_animation.py',BASE/'13_matlab_validation/validateAndEncode.m',BASE/'13_matlab_validation/encodeNativeEvidence.m']:(sources/p.name).write_bytes(p.read_bytes())
    files=set(proofs)
    for folder in [BASE/'06_fluent_geometry/CFD01',BASE/'07_fluent_meshes/CFD01_L0',BASE/'08_fluent_cases'/name,BASE/'09_fluent_transient_data'/name,BASE/'10_raw_field_exports'/name,BASE/'11_animation_frames'/name,video,BASE/'13_matlab_validation'/name,BASE/'14_numerical_verification'/f'{name}_field_diagnostics']:
        files.update(p for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ['.bat','.txt'])
    files.update([BASE/'RESULTS.html',BASE/'15_reports'/f'{name}_FINAL_DIAGNOSTIC_REPORT.md',BASE/'01_previous_output_audit/PREVIOUS_ANIMATION_FAILURE_AUDIT.md',BASE/'02_research_materials/MATERIAL_AND_GEOMETRY_BASIS.md',BASE/'03_mechanical_geometry/MECHANICAL_READINESS.md'])
    artifacts={p.relative_to(ROOT).as_posix():sha(p) for p in sorted(files)}
    backup=BASE/'17_execution_logs/provenance_before_capsule_record.sqlite'
    if backup.exists():raise FileExistsError('Registry backup already reserved')
    with sqlite3.connect(Path(DB).resolve().as_uri()+'?mode=ro',uri=True) as src,sqlite3.connect(backup) as dst:src.backup(dst)
    flow=json.loads((BASE/'17_execution_logs'/f'{name}_dispatch.json').read_text())['prefect_flow_id']
    data={'execution_id':name,'physical_validation':'NOT_ESTABLISHED','input_evidence_status':'ASSUMED_SYNTHETIC','input_status_explanation':'Parameterized user-authorized demonstration inputs; outputs are ACTUAL NATIVE FLUENT fields, not generated/synthetic result states','output_origin':'ACTUAL_NATIVE_FLUENT','geometry':'FINITE_CIRCULAR_CAPSULE_WITH_PRESCRIBED_OPENINGS_AND_CRACK','rupture_computed':False,'numerical_prediction_accepted':False,'original_resolution_gate':'FAILED','transient_data_traceability':'VERIFIED','matlab_inventory_and_video_checks':'PASSED','artifacts':artifacts}
    record_id='real_capsule_CFD01_L0_A07_20261110';inserted=register(record_id,flow,data);result=retrieve(record_id);assert result['artifacts_integrity_verified']
    registry=BASE/'15_reports/REGISTRY_RECORD.json';registry.write_text(json.dumps({'record_id':record_id,'prefect_id':flow,'inserted':inserted,'artifacts':len(artifacts),'retrieval_integrity_verified':True,'protected_baseline_files_unchanged':verified_baseline,'numerical_prediction_accepted':False},indent=2))
    # Bundle closed native outputs, exact inputs, videos and failed-attempt logs.
    files.add(registry)
    for folder in [BASE/'scripts',BASE/'01_previous_output_audit',BASE/'02_research_materials',BASE/'03_mechanical_geometry',BASE/'16_dashboard']:
        files.update(p for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.sqlite')
    files.update((BASE/'13_matlab_validation').glob('*.m'));files.update((BASE/'14_numerical_verification').glob('*.md'))
    for p in (BASE/'17_execution_logs').glob('*'):
        if p.is_file() and ('CFD01_L0' in p.name or p.name in ['geometry_tests.log','previous_audit.log','CFD01_field_diagnostics.log']):files.add(p)
    files.update((BASE/'17_execution_logs/control_source_snapshot_01').glob('*'))
    for folder in (BASE/'08_fluent_cases').glob('CFD01_L0_*'):
        if folder.name==name:continue
        files.update(p for p in folder.iterdir() if p.is_file() and p.suffix in ['.json','.py','.trn','.log'])
    zip_path=BASE/'15_reports/CFD01_NATIVE_CAPSULE_RESULTS_20261110.zip'
    if zip_path.exists():raise FileExistsError('Archive exists')
    entries={p.relative_to(BASE).as_posix():sha(p) for p in sorted(files) if p.is_file()}
    with zipfile.ZipFile(zip_path,'x',zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True) as z:
        for relative in entries:z.write(BASE/relative,relative)
        z.writestr('BUNDLE_MANIFEST.json',json.dumps({'sha256':entries,'scope':'Completed CFD01_L0_A07 diagnostic case and provenance; active L1 results are excluded; no calibrated rupture/healing claim'},indent=2))
    with zipfile.ZipFile(zip_path) as z:assert z.testzip() is None
    destination=Path('D:/SHC-Research-Backups').resolve();assert str(destination).lower().replace('\\','/')=='d:/shc-research-backups';destination.mkdir(exist_ok=True)
    target=destination/'CFD01_NATIVE_CAPSULE_RESULTS_20261110.zip'
    if target.exists():raise FileExistsError('HDD backup exists')
    if shutil.disk_usage(destination).free<zip_path.stat().st_size*1.2:raise RuntimeError('Insufficient backup headroom')
    shutil.copy2(zip_path,target);digest=sha(zip_path);assert sha(target)==digest
    receipt={'date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'local_archive':str(zip_path),'HDD_archive':str(target),'sha256':digest,'members':len(entries)+1,'bytes':zip_path.stat().st_size,'CRC_verified':True,'HDD_copy_hash_verified':True,'active_refinement_results_excluded':True,'source_results_preserved':True}
    (BASE/'15_reports/BACKUP_RECEIPT.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt,indent=2))
if __name__=='__main__':main()
