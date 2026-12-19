"""Import an approved downloaded Google web client into encrypted local n8n storage.

No OAuth consent, token extraction, workflow activation or mail sending occurs.
Client values are never written to reports or accepted as command-line strings.
"""
import argparse, http.cookiejar, json, urllib.error, urllib.request
from pathlib import Path
from common import secrets, store_secret, save

CALLBACK='http://127.0.0.1:5678/rest/oauth2-credential/callback'
SCOPE='https://www.googleapis.com/auth/gmail.send'
NAME='SHC Gmail send-only OAuth'


def client_data(document,callback):
    web=document.get('web')
    if not isinstance(web,dict):raise ValueError('A Google Web application client JSON is required.')
    if callback != CALLBACK or callback not in web.get('redirect_uris',[]):
        raise ValueError('The downloaded client must contain the exact verified loopback callback.')
    ident=web.get('client_id');secret=web.get('client_secret')
    if not isinstance(ident,str) or not ident.endswith('.apps.googleusercontent.com'):
        raise ValueError('Invalid Google OAuth client identifier.')
    if not isinstance(secret,str) or not secret.strip():raise ValueError('Missing client secret.')
    return {'clientId':ident,'clientSecret':secret,'customScopes':True,'enabledScopes':SCOPE}


def main():
    p=argparse.ArgumentParser();p.add_argument('--client-json',required=True,type=Path)
    p.add_argument('--validate-only',action='store_true');a=p.parse_args()
    if a.client_json.stat().st_size>131072:raise SystemExit('Client JSON is unexpectedly large.')
    document=json.loads(a.client_json.read_text(encoding='utf-8-sig'))
    data=client_data(document,CALLBACK)
    if a.validate_only:
        print('Web client format, callback and send-only scope validated; no credential imported.');return
    s=secrets();c=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def api(path,body=None,method=None):
        req=urllib.request.Request('http://127.0.0.1:5678/rest'+path,
            data=None if body is None else json.dumps(body).encode(),
            headers={'Content-Type':'application/json'},method=method)
        with c.open(req,timeout=25) as r:return json.load(r)['data']
    api('/login',{'emailOrLdapLoginId':'varakalavasanthroy@gmail.com','password':s['N8N_OWNER_PASSWORD']})
    callback=api('/settings').get('oauthCallbackUrls',{}).get('oauth2')
    if callback != CALLBACK:raise SystemExit('Runtime callback changed. Preserve the current configuration and inspect locally.')
    workflow_id=s['N8N_TRANSITION_WORKFLOW_ID'];w=api('/workflows/'+workflow_id)
    gmail=next(n for n in w['nodes'] if n['id']=='gmail')
    existing=gmail.get('credentials',{}).get('gmailOAuth2',{}).get('id')
    if existing:raise SystemExit('Gmail credential already assigned; preserving it. Authorize it locally.')
    credentials=api('/credentials')
    if any(x.get('name')==NAME for x in credentials):
        raise SystemExit('A matching named credential already exists. Inspect and assign it locally; do not duplicate it.')
    created=api('/credentials',{'name':NAME,'type':'gmailOAuth2','data':data})
    credential_id=created['id'];store_secret('N8N_GMAIL_CREDENTIAL_ID',credential_id)
    save('gmail-client-import-created.json',{'credential_id':credential_id,'credential_name':NAME,
        'callback':callback,'scope':SCOPE,'oauth_authorized':False,'mail_sent':False})
    # A connection may already exist in the owner's Gmail connector. It is not
    # reused here: this separate credential requires explicit Google consent.
    gmail.setdefault('credentials',{})['gmailOAuth2']={'id':credential_id,'name':NAME}
    gmail['disabled']=True
    update={k:w[k] for k in ['name','nodes','connections','settings','versionId']}
    result=api('/workflows/'+workflow_id,update,'PATCH')
    save('gmail-client-assignment.json',{'workflow_id':workflow_id,'credential_id':credential_id,
        'version_id':result['versionId'],'gmail_node_disabled':True,'oauth_authorized':False})
    print('Client imported into n8n encrypted storage and assigned to the disabled Gmail node. Google consent is still required.')
    print('Open locally: http://127.0.0.1:5678/home/credentials')


if __name__=='__main__':
    try:main()
    except urllib.error.HTTPError as e:
        raise SystemExit('n8n HTTP error '+str(e.code)+'. No automatic retry; inspect the saved credential metadata before trying again.')
