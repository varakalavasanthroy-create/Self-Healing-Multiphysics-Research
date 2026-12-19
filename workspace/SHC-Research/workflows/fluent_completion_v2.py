"""Explicit repair of the identified pre-launch Python-environment failure."""
import hashlib
import hmac
import json
import os
from pathlib import Path
import sys
import uuid
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from prefect import flow
from prefect.context import get_run_context
from shc.architecture_state import BASE,Registry,sha,file_sha,utc
from workflows.all_agents import structural_mesh_fluent_agent,notify

def repair_manifest_v2(parent_id,repair_id):
    uuid.UUID(parent_id);uuid.UUID(repair_id);parent=BASE/'runs'/parent_id
    verification=json.loads((parent/'verification.json').read_text())
    checked=(parent/'fluent_8/fluent.trn').read_text(encoding='utf-8',errors='replace')
    if not verification['passed'] or 'Mesh check failed' not in checked:raise PermissionError('Only the identified rejected-mesh benchmark is eligible')
    if any(parent.glob('fluent_v2_*')):raise PermissionError('A version2attempt already exists; reconcile before any repeat')
    paths=[Path(__file__),ROOT/'workflows/all_agents.py',ROOT/'scripts/agent_fluent_solver.py',ROOT/'shc/agent_slit.py',ROOT/'research/agent_execution/v20261108_01/SCOPE_V2.md']
    return {'operation':'explicit_native_mesh_verified_fluent_completion_v2','parent_case_id':parent_id,'repair_id':repair_id,
        'source_sha256':{p.relative_to(ROOT).as_posix():file_sha(p) for p in paths},'matlab_reference_sha256':file_sha(parent/'transport_matlab/reference.json'),'structural_verification_sha256':file_sha(parent/'verification.json'),'scope':'Corrected and native-checked synthetic steady slit; preserve completed MATLAB/structural results'}

@flow(name='shc-verified-mesh-fluent-completion-v2',retries=0,persist_result=True)
def complete_fluent_v2(parent_id:str,repair_id:str):
    if os.environ.get('PREFECT_API_URL')!='http://127.0.0.1:4200/api':raise RuntimeError('Private Prefect required')
    inputs=repair_manifest_v2(parent_id,repair_id);record=json.loads((BASE/'private/batch-approvals'/(repair_id+'.json')).read_text());signature=record.pop('hmac_sha256')
    sys.path.insert(0,str(ROOT/'deployment/ai_failover/v20261107_01/scripts'));from common import dpapi
    key=dpapi((BASE/'private/owner-review-key.dpapi').read_bytes())
    if record['input_sha256']!=sha(inputs) or not hmac.compare_digest(signature,hmac.new(key,json.dumps(record,sort_keys=True).encode(),hashlib.sha256).hexdigest()):raise PermissionError('Exact owner repair authorization required')
    reg=Registry();old=reg.reserve(repair_id,inputs,str(get_run_context().flow_run.id))
    if old:return {'no_automatic_replay':True,'existing_state':old['state']}
    parent=BASE/'runs'/parent_id;output=parent/('fluent_completion_v2_'+repair_id+'.json');result={'execution_id':'agent_execution_20261108_01','repair_id':repair_id,'parent_case_id':parent_id,'prefect_run_id':str(get_run_context().flow_run.id),'inputs':inputs,'started_at':utc(),'status':'RUNNING','MATLAB_or_structural_replayed':False,'physical_validation':'UNVERIFIED'}
    def save():output.write_text(json.dumps(result,indent=2))
    save()
    try:
        rows=[]
        for ny in [8,16,32]:rows.append(structural_mesh_fluent_agent(parent_id,ny));result['Fluent']=rows;save()
        fine=rows[-1];change=abs(fine['mean_mass_flow_kg_s_per_m']/rows[-2]['mean_mass_flow_kg_s_per_m']-1)
        result['passed']=all(x['passed'] for x in rows) and fine['profile_L2_relative_error']<=.01 and fine['flow_relative_error']<=.01 and change<=.02;result['fine_middle_flow_change']=change
        if not result['passed']:raise RuntimeError('Declared final refinement gates failed')
        for name,h in inputs['source_sha256'].items():
            if file_sha(ROOT/name)!=h:raise RuntimeError('Repair source changed during solve')
        result.update(status='COMPLETED_NUMERICAL_VERIFICATION',finished_at=utc());save();reg.finish(repair_id,'COMPLETED',result)
        notify(parent_id,'fluent-completion',f'Batch {parent_id}: corrected native mesh and all3steady-slit meshes passed numerical comparison/conservation. Previously completed7local roles, MATLAB and3structural meshes retained. Target rupture/curing/recovery still unvalidated.');return result
    except Exception as e:
        result.update(status='OUTCOME_UNKNOWN' if isinstance(e,TimeoutError) else 'FAILED',error=str(e)[:1000],error_category=type(e).__name__,finished_at=utc());save();reg.finish(repair_id,result['status'],result);notify(parent_id,'fluent-repair-failed',f'Fluent completion {repair_id} stopped: {result["status"]}. Actual outputs retained; no automatic retry.');raise
