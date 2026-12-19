"""Verify truthful native-result visualization WITHOUT promoting numerical gates."""
import hashlib,json
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1]
def check(name):
    p=BASE/'14_numerical_verification'/f'{name}_acceptance.json'
    if not p.exists():raise RuntimeError('Original numerical/animation screen must be recorded first')
    original=json.loads(p.read_text());state=json.loads((BASE/'08_fluent_cases'/name/'execution.json').read_text());h=json.loads((BASE/'08_fluent_cases'/name/'history.json').read_text())
    a=np.load(BASE/h[0]['npz']);core=(a['xyz']**2).sum(axis=1)<state['geometry']['Ri_m']**2
    user_gates={k:v for k,v in original['gates'].items() if k!='meaningful_crack_advance'}
    user_gates['initial_liquid_confined_to_core']=bool(np.all(a['alpha'][core]==1) and np.all(a['alpha'][~core]==0))
    result={'execution_id':name,'software':state['software'],'status':'TRACEABILITY_PASSED' if all(user_gates.values()) else 'FAILED','purpose':'DIAGNOSTIC_NATIVE_RESULT_ONLY','user_transient_and_conservation_gates':user_gates,'original_acceptance_file':p.relative_to(BASE).as_posix(),'original_acceptance_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'original_release_acceptance':original['release_animation_acceptance'],'original_resolution_screen_passed':original['gates']['meaningful_crack_advance'],'numerical_prediction_accepted':False,'mesh_time_verification':'NOT_ESTABLISHED','physical_validation':'NOT_ESTABLISHED','scope':'Original2-wall-cell volume-equivalent-length screen remains failed where recorded. It is not silently changed or used as a claim of accuracy. This gate permits only inspection of actual fields satisfying the requested transient/traceability/conservation requirements. It does not authorize dependent cases.','physical_end_time_s':original['final_time_s'],'saved_states':original['saved_states'],'unique_nonzero_states':original['unique_nonzero_states']}
    dest=BASE/'14_numerical_verification'/f'{name}_evidence_animation.json'
    if dest.exists():raise FileExistsError('Do not replace an evidence-animation decision')
    dest.write_text(json.dumps(result,indent=2));return result
