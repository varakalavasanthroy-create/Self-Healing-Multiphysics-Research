"""Prepare local-only monitoring; no Telegram/external account authorization."""
import json
import os
from pathlib import Path
import secrets as random_secrets
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'deployment/phone_research/v20261108_01'
sys.path.insert(0,str(ROOT/'deployment/ai_failover/v20261107_01/scripts'))
from common import secrets,store_secret

def main():
    BASE.mkdir(parents=True,exist_ok=True);private=BASE/'private';private.mkdir(exist_ok=True)
    user=os.environ['USERDOMAIN']+'\\'+os.environ['USERNAME']
    subprocess.run(['icacls',str(private),'/inheritance:r','/grant:r',user+':(OI)(CI)F','SYSTEM:(OI)(CI)F'],capture_output=True,check=True)
    values=secrets()
    for name in ['SHC_PHONE_BRIDGE_SECRET','SHC_PHONE_UPLOAD_SECRET']:
        if name not in values:store_secret(name,random_secrets.token_urlsafe(32))
    cfg=BASE/'config.json'
    if not cfg.exists():cfg.write_text(json.dumps({'schema_version':1,'telegram_delivery_enabled':False,
        'authorized_users':[],'authorized_chats':[],'approved_deployments':{
            'baseline':'403cb267-637a-47f9-a234-e3b093a91e0f','health':None,'reference_review':None},
        'external_heartbeat':{'enabled':False,'it_approval_reference':None,'provider':None},
        'http_bind':'127.0.0.1','http_port':20131,'streamlit_bind':'127.0.0.1','streamlit_port':8501,
        'telegram_limit_mib':20,'dashboard_limit_mib':100,'pdf_page_limit':300,'image_pixel_limit':25000000},indent=2))
    freeze=subprocess.run([str(ROOT/'.venv-monitor/Scripts/python.exe'),'-m','pip','freeze'],capture_output=True,text=True,check=True)
    (BASE/'MONITOR_REQUIREMENTS.lock.txt').write_text(freeze.stdout)
    print('Prepared private directory, DPAPI-only local keys and disabled Telegram/external configuration. No credential values displayed.')

if __name__=='__main__':main()
