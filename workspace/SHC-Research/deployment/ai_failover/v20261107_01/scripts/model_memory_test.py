"""Real local tool request at the intended 16k context; no solver or external provider."""
import json, time, urllib.request
from common import save
import psutil

def api(path,body=None):
    req=urllib.request.Request('http://127.0.0.1:11434'+path,
        data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=180) as r:return json.load(r)

def main():
    model='shc-gemma4:16k';before=psutil.virtual_memory().available
    if before<8*1024**3:raise RuntimeError('Less than reserved 8 GiB free RAM; inference benchmark deferred.')
    request={'model':model,'messages':[{'role':'user','content':'Call get_research_status with case_id SHC-SMOKE. Do not guess.'}],
        'tools':[{'type':'function','function':{'name':'get_research_status','description':'Read-only job status',
            'parameters':{'type':'object','properties':{'case_id':{'type':'string'}},'required':['case_id']}}}],
        'stream':False,'think':False,'keep_alive':'20s','options':{'num_ctx':16384,'num_predict':128,'temperature':0,'num_thread':4}}
    started=time.monotonic()
    try:
        d=api('/api/chat',request);loaded=api('/api/ps');after=psutil.virtual_memory().available
        calls=d.get('message',{}).get('tool_calls',[])
        ok=any(c.get('function',{}).get('name')=='get_research_status' and c['function'].get('arguments',{}).get('case_id')=='SHC-SMOKE' for c in calls)
        result={'test_class':'REAL LOCAL INFERENCE','tool_call_pass':ok,'model':model,'context_requested':16384,
            'wall_seconds':time.monotonic()-started,'generation_tokens_per_second':d.get('eval_count',0)/(d.get('eval_duration',1)/1e9),
            'available_ram_before':before,'available_ram_loaded':after,'system_ram_delta_observed':before-after,
            'ollama_loaded_models':loaded,'response':d,'limitations':'Short prompt at configured 16k capacity; not a 16k filled-context quality benchmark.'}
    finally:
        api('/api/generate',{'model':model,'keep_alive':0})
    result['after_unload']=api('/api/ps');save('model-memory-test.json',result)
    print(json.dumps({k:v for k,v in result.items() if k not in ['response']}))
    if not ok:raise RuntimeError('Model did not issue required tool call.')

if __name__=='__main__':main()
