"""Bounded local health checks and tiny inference benchmark. No messaging."""
import json,time,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def request(url,data=None,timeout=10):
    raw=None if data is None else json.dumps(data).encode()
    req=urllib.request.Request(url,data=raw,headers={'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(req,timeout=timeout))
results={}
for name,url in {'grafana':'http://127.0.0.1:3000/api/health','prefect':'http://127.0.0.1:4200/api/health','ollama':'http://127.0.0.1:11434/api/tags'}.items():
    try:results[name]={'status':'WORKING','scope':'Health endpoint only','response':request(url)}
    except Exception as exc:results[name]={'status':'BLOCKED','error':str(exc)}
try:
    model=results['ollama']['response']['models'][0]['name']
    info=request('http://127.0.0.1:11434/api/show',{'model':model})
    results['model_info']={k:v for k,v in info.items() if k in ('model_info','details','capabilities','parameters')}
    started=time.monotonic()
    answer=request('http://127.0.0.1:11434/api/generate',{'model':model,'prompt':'Return only this JSON: {"status":"ok"}','stream':False,'keep_alive':0,'options':{'num_ctx':2048,'num_predict':32,'temperature':0}},timeout=120)
    results['inference']={'status':'WORKING','scope':'Small 2048-context prompt; not Hermes agent qualification','seconds':time.monotonic()-started,**{k:v for k,v in answer.items() if k in ('response','eval_count','eval_duration','load_duration','prompt_eval_count')}}
except Exception as exc:results['inference']={'status':'BLOCKED','error':str(exc)}
(ROOT/'reports/local-services.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results)[:1800])
