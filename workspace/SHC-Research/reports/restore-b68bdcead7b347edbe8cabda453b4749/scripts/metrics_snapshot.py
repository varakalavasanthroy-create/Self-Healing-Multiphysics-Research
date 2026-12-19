"""Collect real resource and Prefect counts without exporting case parameters."""
import json,datetime,urllib.request,subprocess,shutil
from pathlib import Path
import psutil
ROOT=Path(__file__).resolve().parents[1]

def collect():
    memory=psutil.virtual_memory()
    data={'observed_at':datetime.datetime.now().astimezone().isoformat(),
          'cpu_percent':psutil.cpu_percent(interval=.2),'ram_available_bytes':memory.available,
          'ram_used_percent':memory.percent,'disk_free_bytes':shutil.disk_usage(ROOT).free}
    try:
        req=urllib.request.Request('http://127.0.0.1:4200/api/flow_runs/filter',data=json.dumps({'limit':200,'sort':'START_TIME_DESC'}).encode(),headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=5) as r:runs=json.load(r)
        counts={}
        for run in runs:
            state=run.get('state_type','UNKNOWN');counts[state]=counts.get(state,0)+1
        data['prefect']={'healthy':True,'recent_run_counts':counts,'sample_limit':200}
    except Exception as exc:data['prefect']={'healthy':False,'error_type':type(exc).__name__}
    try:
        proc=subprocess.run(['nvidia-smi','--query-gpu=memory.used,memory.total','--format=csv,noheader,nounits'],capture_output=True,text=True,timeout=5,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
        used,total=map(int,proc.stdout.strip().splitlines()[0].split(','));data['gpu']={'used_mib':used,'total_mib':total}
    except Exception as exc:data['gpu']={'error_type':type(exc).__name__}
    return data

if __name__=='__main__':
    data=collect();out=ROOT/'reports/metrics.json';temp=out.with_suffix('.tmp');temp.write_text(json.dumps(data,indent=2));temp.replace(out);print(json.dumps(data))
