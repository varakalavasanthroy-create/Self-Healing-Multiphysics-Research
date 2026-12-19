"""Read-only projection of actual batch/repair files and Prefect records."""
import json
from shc.architecture_state import BASE
from shc.desktop_health import api

def batches():
    rows=[]
    for path in sorted((BASE/'runs').glob('*/all_agents_result.json'),key=lambda p:p.stat().st_mtime,reverse=True)[:15]:
        try:
            original=json.loads(path.read_text(encoding='utf-8'));parent=path.parent
            repairs=sorted(parent.glob('fluent_completion_v2_*.json'),key=lambda p:p.stat().st_mtime,reverse=True)
            repair=json.loads(repairs[0].read_text(encoding='utf-8')) if repairs else {}
            final=parent/'FLUENT_FINAL_COMPARISON.json'
            if final.is_file():
                repair=json.loads(final.read_text(encoding='utf-8'))
                record=parent/'verified_completion_record.json'
                if record.is_file():repair['prefect_run_id']=json.loads(record.read_text())['prefect_run_id']
                repair['status']='COMPLETED_NUMERICAL_VERIFICATION' if repair.get('passed') else 'FAILED'
            fluid=repair.get('Fluent',original.get('Fluent',[]));passed=repair.get('passed',original.get('fluent_final_gates',{}).get('passed',False))
            numerical=bool(original.get('local_analysis',{}).get('proposal_count')==7 and original.get('MATLAB',{}).get('geometry_tests_passed')==6 and original.get('structural',{}).get('passed') and passed)
            job_id=repair.get('prefect_run_id',original['prefect_run_id'])
            try:r=api('/flow_runs/'+job_id);actual={'job_id':job_id,'state':r['state_type'],'observed_timestamp':r['state']['timestamp']}
            except Exception:actual={'job_id':job_id,'state':'UNVERIFIED_API_UNAVAILABLE'}
            rows.append({'case_id':parent.name,'scope':'Synthetic structural and separate steady Fluent verification; no physical healing validation',
                'local_roles_recorded':original.get('local_analysis',{}).get('proposal_count',0),'MATLAB_geometry_tests':original.get('MATLAB',{}).get('geometry_tests_passed',0),
                'structural_meshes_passed':sum(bool(m['passed']) for m in original.get('structural',{}).get('meshes',[])),
                'Fluent_meshes_passed':sum(bool(m['passed']) for m in fluid),'numerical_benchmarks_passed':numerical,
                'initial_batch_state':original['status'],'current_Fluent_completion_state':repair.get('status',original['status']),'prefect':actual,'physical_validation':'UNVERIFIED'})
        except (ValueError,KeyError,OSError):rows.append({'case_id':path.parent.name,'state':'UNVERIFIED_REPORT_READ'})
    return rows
