"""Live loopback rejection tests; no fake Telegram updates or solver jobs."""
import json
from pathlib import Path
import sys
import urllib.error
import urllib.request
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'deployment/ai_failover/v20261107_01/scripts'))
from common import secrets
from shc.desktop_health import BASE,utc


def main():
    keys=secrets();rows=[]
    cases=[('No authentication','/system',None,None,401),
        ('Wrong authentication','/system',None,'invalid-test-key',401),
        ('Malformed desktop upload','/desktop-upload',{'unexpected':'field'},keys['SHC_PHONE_UPLOAD_SECRET'],400),
        ('Unauthorized Telegram account','/instruction',{'schema_version':1,'channel':'telegram','account':'default',
            'sender_id':'9999999','chat_id':'9999999','message_id':'1','content':'/research health','has_media':False},keys['SHC_PHONE_BRIDGE_SECRET'],403),
        ('Unowned Prefect job lookup','/job',{'sender_id':'1438344444','chat_id':'1438344444','job_id':'00000000-0000-4000-8000-000000000000'},keys['SHC_PHONE_BRIDGE_SECRET'],403)]
    for name,path,body,key,expected in cases:
        request=urllib.request.Request('http://127.0.0.1:20131'+path,data=None if body is None else json.dumps(body).encode(),
            headers={'Content-Type':'application/json',**({'Authorization':'Bearer '+key} if key else {})})
        try:
            with urllib.request.urlopen(request,timeout=10) as response:code=response.status
        except urllib.error.HTTPError as error:code=error.code
        rows.append({'test':name,'expected_status':expected,'actual_status':code,'passed':code==expected})
    report={'observed_at':utc(),'results':rows,'passed':all(r['passed'] for r in rows),
        'scope':'Actual private bridge responses; no new scientific jobs, external messages or simulated Telegram deliveries'}
    (BASE/'HTTP_ACCESS_CONTROL_TEST.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))


if __name__=='__main__':main()
