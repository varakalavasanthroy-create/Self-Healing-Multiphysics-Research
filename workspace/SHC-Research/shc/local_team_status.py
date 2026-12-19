"""Actual Prefect observation plus explicitly recorded local-role evidence."""
import json
from pathlib import Path
from uuid import UUID
from shc.desktop_health import api
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'research/local_agents/v20261109_01'
PROJECTION=Path('C:/Users/Public/SHC-Research-AI/workspace/local-scientific-agents-status.json')
def snapshot(base=BASE,projection=PROJECTION,transport=api):
    try:
        current=json.loads(projection.read_text());ident=current['run_id'];UUID(ident)
        state=json.loads((base/'runs'/ident/'result.json').read_text());job_id=state['prefect_run_id'];UUID(job_id)
        if current['prefect_run_id']!=job_id:raise ValueError('Projection identity mismatch')
    except (OSError,ValueError,KeyError,TypeError):return {'status':'UNVERIFIED','reason':'No valid local-team execution record'}
    try:observed=transport('/flow_runs/'+job_id);prefect=observed['state']['type']
    except Exception:prefect='UNVERIFIED'
    return {'status':'EXECUTED_RECORD','run_id':ident,'prefect_job_id':job_id,'prefect_state':prefect,
      'recorded_status':state['status'],'recorded_at':state['observed_at'],
      'roles':[{'role':r,'recorded_state':state.get('role_states',{}).get(r,'UNVERIFIED')} for r in ['science','matlab','structural','fluent']],
      'model_used':'qwen3:4b, 4096 context, local Ollama','verification_state':state.get('verification_state','NOT_REQUESTED'),
      'physical_validation':'NOT_ESTABLISHED','model_tool_calling':'FAILED_NARROW_QUALIFICATION_USE_DETERMINISTIC_MCP_PREFETCH'}
