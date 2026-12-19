"""Observe supported OpenClaw model_fallback_decision events; never route or retry work."""
import hashlib, json, subprocess, time

def extract(value):
    if isinstance(value,dict):
        if value.get('event')=='model_fallback_decision':yield value
        for v in value.values():
            if isinstance(v,(dict,list)):yield from extract(v)
            elif isinstance(v,str) and v.startswith(('{','[')):
                try:yield from extract(json.loads(v))
                except ValueError:pass
    elif isinstance(value,list):
        for v in value:yield from extract(v)

def normalized(d):
    if d.get('event')!='model_fallback_decision' or d.get('fallbackStepFinalOutcome')!='succeeded':return None
    target=d.get('fallbackStepToModel','');source=d.get('fallbackStepFromModel','')
    if not target.startswith('shc-omniroute/'):return None
    simulation=source.split('/')[0].startswith('shc-simulator')
    failure={'reason':d.get('fallbackStepFromFailureReason')}
    if isinstance(d.get('status'),int):failure['status']=d['status']
    # OpenClaw masks some codes as ***. Preserve that uncertainty, never infer quota from error text.
    if isinstance(d.get('code'),str) and d['code']!='***':failure['code']=d['code']
    return {'schema_version':1,'component':'OpenClaw.supported.fallback','event':'model_result',
        'timestamp':d.get('_source_time'),
        'request_id':hashlib.sha256(json.dumps(d,sort_keys=True).encode()).hexdigest(),
        'combo':'SHC_OPENCLAW_CONTROLLED_SIMULATION' if simulation else 'shc-research',
        'primary_model':source,'selected_model':target,'fallback_succeeded':True,
        'primary_verified':False,'response_verified':True,'failure':failure,'simulation':simulation,
        'evidence':'supported model_fallback_decision / fallbackStepFinalOutcome=succeeded'}

def follow(ingest):
    while True:
        try:
            with subprocess.Popen(['openclaw','logs','--follow','--json','--limit','500','--max-bytes','500000',
                '--interval','1000','--timeout','10000'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                text=True,encoding='utf-8',errors='replace',creationflags=subprocess.CREATE_NO_WINDOW) as proc:
                for line in proc.stdout:
                    try:
                        obj=json.loads(line)
                        for d in extract(obj):
                            event=normalized({**d,'_source_time':obj.get('time')})
                            if event:ingest(event)
                    except (ValueError,TypeError):continue
        except Exception:pass
        time.sleep(10)
