"""Real local-only qualification. Tools are pure, whitelisted geometry functions."""
import json
from pathlib import Path
import subprocess
import sys
import threading
import time
import urllib.error
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import psutil
from shc.architecture_state import BASE,utc
from shc.local_reasoning import ollama,identity,admission,MODEL,CONTEXT,contract
from shc.rve_geometry import CubicCapsule

def main():
    admission();model=identity();observations=[];stop=threading.Event()
    def sample():
        while not stop.is_set():
            row={'available_ram_bytes':psutil.virtual_memory().available}
            try:
                out=subprocess.check_output(['nvidia-smi','--query-gpu=memory.used,memory.total','--format=csv,noheader,nounits'],creationflags=subprocess.CREATE_NO_WINDOW,text=True,timeout=4)
                used,total=map(int,out.strip().split(','));row.update(vram_used_mib=used,vram_total_mib=total)
            except (OSError,ValueError,subprocess.SubprocessError):pass
            observations.append(row);stop.wait(.5)
    monitor=threading.Thread(target=sample,daemon=True);monitor.start()
    records=[];started=time.monotonic()
    function={'type':'function','function':{'name':'capsule_geometry','description':'Verified SI geometry calculation; pure function with no side effects.',
        'parameters':{'type':'object','properties':{'diameter_m':{'type':'number'},'shell_thickness_m':{'type':'number'},'capsule_volume_fraction':{'type':'number'}},
        'required':['diameter_m','shell_thickness_m','capsule_volume_fraction'],'additionalProperties':False}}}
    try:
        for diameter in [180e-6,50e-6,60e-6]:
            admission();args={'diameter_m':diameter,'shell_thickness_m':diameter*.01,'capsule_volume_fraction':.1}
            messages=[{'role':'user','content':f"Use the capsule_geometry tool for diameter_m {diameter:.17g}, shell_thickness_m {args['shell_thickness_m']:.17g} and capsule_volume_fraction 0.1."}]
            start=time.monotonic();response=ollama('/api/chat',{'model':MODEL,'messages':messages,'tools':[function],'stream':False,'think':False,'keep_alive':0,'options':{'num_ctx':CONTEXT,'num_predict':1024,'temperature':0}},110)
            calls=response.get('message',{}).get('tool_calls',[])
            if len(calls)!=1 or calls[0]['function']['name']!='capsule_geometry':raise ValueError('Whitelisted single-tool call not returned')
            actual=CubicCapsule.model_validate(calls[0]['function']['arguments']).model_dump()
            if actual!=args:raise ValueError('Tool arguments changed from requested SI inputs')
            result=CubicCapsule(**actual).calculate();messages.extend([response['message'],{'role':'tool','tool_name':'capsule_geometry','content':json.dumps({'reference_id':'VERIFIED_GEOMETRY_FIXTURE','cell_side_m':result['cell_side_m']})}])
            final=ollama('/api/chat',{'model':MODEL,'messages':messages+[{'role':'user','content':'Return JSON with reference_id copied exactly and cell_side_m copied numerically from the tool result. /no_think'}],
                'format':{'type':'object','properties':{'reference_id':{'type':'string'},'cell_side_m':{'type':'number'}},'required':['reference_id','cell_side_m'],'additionalProperties':False},
                'stream':False,'think':False,'keep_alive':0,'options':{'num_ctx':CONTEXT,'num_predict':160,'temperature':0}},110)
            parsed=json.loads(final['message']['content'])
            if parsed['reference_id']!='VERIFIED_GEOMETRY_FIXTURE' or abs(parsed['cell_side_m']/result['cell_side_m']-1)>1e-9:raise ValueError('Tool result/provenance not preserved')
            records.append({'test':'pure_tool_round_trip','arguments':actual,'passed':True,'seconds':time.monotonic()-start,'prompt_tokens':response.get('prompt_eval_count'),
                'completion_tokens':response.get('eval_count'),'tokens_per_second':response.get('eval_count',0)/max(response.get('eval_duration',1)/1e9,1e-9),'response':parsed})
            print('Tool test passed',len(records),flush=True)
        # Actual missing model response; no quota is consumed or simulated as real.
        try:ollama('/api/chat',{'model':'shc-controlled-missing-model:does-not-exist','messages':[{'role':'user','content':'Controlled missing-model test'}],'stream':False},10)
        except urllib.error.HTTPError as e:
            records.append({'test':'controlled_missing_model','http_status':e.code,'failure_category':'LOCAL_MODEL_MISSING_NOT_CODEX_QUOTA','passed':e.code==404})
        else:raise ValueError('Missing-model failure not observed')
        # A real, evidence-linked role proposal is checked separately from tools.
        sys.path.insert(0,str(ROOT/'research/evidence_workflow/v20261108_01/integrations'))
        from shc.evidence import PACKAGE,EvidenceBundle
        bundle=EvidenceBundle.model_validate_json((PACKAGE/'sources/accepted_evidence.json').read_text(encoding='utf-8'));fact=bundle.facts[0]
        payload={'problem':'Check target applicability without treating a different shell material as PMMA. Propose a source-backed evidence gap.',
            'evidence':[{'evidence_id':fact.fact_id,'paper_id':fact.paper_id,'source_location':str(fact.location.model_dump())[:1200],'fact':fact.location.quote[:1000]}],'delegation_depth':0}
        helpers=contract();ids=helpers.validate_payload(payload)
        response=ollama('/api/chat',{'model':MODEL,'messages':[{'role':'user','content':helpers.role_prompt('physics',payload)+' /no_think'}],
            'format':'json','stream':False,'think':False,'keep_alive':0,'options':{'num_ctx':CONTEXT,'num_predict':450,'temperature':0}},110)
        proposal=helpers.validate_proposal(json.loads(response['message']['content']),'physics',ids)
        records.append({'test':'actual_role_schema_and_provenance','passed':True,'proposal':proposal,'prompt_tokens':response.get('prompt_eval_count')})
        eligible=all(r['passed'] for r in records) and len(records)==5
        error=None
    except Exception as e:eligible=False;error={'category':type(e).__name__,'message':str(e)[:600]}
    finally:stop.set();monitor.join(6)
    output={'execution_id':'architecture_f_20261108_01','observed_at':utc(),'model':model,'configured_context_tokens':CONTEXT,
        'context_scope':'Only the recorded prompt lengths were tested; not a full-window stress test','records':records,'error':error,
        'eligible_for_bounded_local_roles':eligible,'eligible_for_autonomous_scientific_laws_or_solver_shell':False,
        'minimum_available_ram_bytes':min((x['available_ram_bytes'] for x in observations),default=None),
        'peak_total_vram_used_mib':max((x.get('vram_used_mib',0) for x in observations),default=None),
        'gpu_total_mib':max((x.get('vram_total_mib',0) for x in observations),default=None),'elapsed_seconds':time.monotonic()-started,
        'requests':'Local127.0.0.1 only; keep_alive0; no cloud; no real Codex quota exhaustion',
        'limitations':'Small qualification set, no guarantee of scientific accuracy; no vision capability claimed'}
    path=BASE/'LOCAL_MODEL_BENCHMARK.json'
    if path.exists():raise FileExistsError('Preserve the previous benchmark; version a new run before replacement')
    path.write_text(json.dumps(output,indent=2,allow_nan=False),encoding='utf-8');print(json.dumps(output,indent=2));return 0 if eligible else 1

if __name__=='__main__':sys.exit(main())
