"""Append one immutable numerical record through the existing provenance adapter."""
from pathlib import Path
import datetime,json,sys
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[2]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE))
from audit import sha,save
from shc.healing_registry import register,retrieve

def run():
    record_id='advanced_multiphysics_20261109_01_audited_20261110'
    state=json.loads((BASE/'STRUCTURAL_EXECUTION.json').read_text())
    paths=[BASE/n for n in ['FINAL_AUDIT.md','SCIENTIFIC_GAPS_AND_METHODS.md','RECOVERY_AND_REPRODUCTION.md','DELIVERABLE_STATUS.csv','FIGURE_REQUEST_STATUS.csv','FIGURE_MANIFEST.json','FINAL_CHECKS.json','RESULTS_GALLERY.html','INVALID_FINE_SNAPSHOTS.json','DASHBOARD_COMPONENT_TEST.json','GALLERY_LINK_CHECK.json','STRUCTURAL_EXECUTION.json','matlab_before/checks.json','matlab_after/checks.json','matlab_after/matlab_fracture_comparison.csv','literature/EVIDENCE_APPEND_RESULT.json']]
    for f in json.loads((BASE/'FIGURE_MANIFEST.json').read_text()):paths.extend(ROOT/p for p in f['outputs'])
    for folder in (BASE/'mechanical').iterdir():
        if folder.is_dir():paths.extend(folder.glob('*.rst'));paths.extend(folder.glob('*.inp'));paths.extend(folder.glob('*.csv'));paths.append(folder/'execution.json')
    paths+=[ROOT/'scripts/run_healing_native.py',ROOT/'shc/native_step_guard.py',ROOT/'scripts/advanced_multiphysics_dashboard.py']
    media=ROOT/'simulation_capsule_healing/v20261109_01/animations/common_middle_03_v2'
    paths.extend(media/n for n in ['computed_capillary.mp4','preview.gif','frame_manifest.json','mp4_verification.json'])
    artifacts={p.relative_to(ROOT).as_posix():sha(p) for p in sorted(set(paths))}
    data={'physical_validation':'NOT_ESTABLISHED','input_evidence_status':'ASSUMED_SYNTHETIC','execution_id':BASE.name,'artifacts':artifacts,'structural_native_runs':16,'fracture_scope':'Fixed-crack isotropic elastic leading-field benchmark; no capsule growth/rupture','shell_scope':'Intact bonded axisymmetric cell; cavitation gate open','fluid_scope':'Reservoir-fed capillary; spatial/time verification FAILED; short diagnostic only','matlab_tests_passed':86,'matlab_optimizer_tests_excluded':2,'new_figures':13,'animation_actual_states':51,'material_law_approval_granted':False}
    inserted=register(record_id,state['prefect_flow_id'],data)
    result=retrieve(record_id)
    assert result['artifacts_integrity_verified']
    save(BASE/'REGISTRY_INTEGRATION.json',{'record_id':record_id,'prefect_id':state['prefect_flow_id'],'inserted':inserted,'recorded_utc':result['recorded_utc'],'artifact_count':len(artifacts),'retrieval_integrity_verified':True,'database':'research/evidence_workflow/v20261108_01/research.sqlite','physical_validation':'NOT_ESTABLISHED','target_calibration':'OPEN'})
    print(json.dumps({'record_id':record_id,'inserted':inserted,'artifact_count':len(artifacts),'retrieval_integrity_verified':True},indent=2))
if __name__=='__main__':run()
