"""Provision one authenticated local event-receipt workflow; Gmail awaits local OAuth."""
import argparse, http.cookiejar, json, secrets as random, urllib.request
from common import BASE, secrets, store_secret, save

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--update-template',action='store_true');options=parser.parse_args()
    s=secrets();jar=http.cookiejar.CookieJar()
    client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    def api(path,body=None,method=None):
        req=urllib.request.Request('http://127.0.0.1:5678/rest'+path,
            data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'},method=method)
        with client.open(req,timeout=30) as r:return json.load(r).get('data')
    settings=api('/settings')
    if settings['userManagement']['showSetupOnFirstLoad']:
        password=random.token_urlsafe(30)+'aA1!';store_secret('N8N_OWNER_PASSWORD',password)
        api('/owner/setup',{'email':'varakalavasanthroy@gmail.com','firstName':'Vasanth','lastName':'Roy','password':password})
        s=secrets()
    else:
        if not s.get('N8N_OWNER_PASSWORD'):
            raise RuntimeError('Existing n8n owner preserved; import prepared workflow manually in the existing account.')
        api('/login',{'emailOrLdapLoginId':'varakalavasanthroy@gmail.com','password':s['N8N_OWNER_PASSWORD']})
    credential_id=s.get('N8N_EVENT_CREDENTIAL_ID')
    if not credential_id:
        c=api('/credentials',{'name':'SHC local transition receiver','type':'httpHeaderAuth',
            'data':{'name':'Authorization','value':'Bearer '+s['SHC_EVENT_SECRET']}})
        credential_id=c['id'];store_secret('N8N_EVENT_CREDENTIAL_ID',credential_id)
    workflow={'name':'SHC AI transitions — receipt; Gmail OAuth pending',
      'nodes':[
        {'id':'incoming','name':'Authenticated local transition','type':'n8n-nodes-base.webhook','typeVersion':2,
         'position':[0,0],'webhookId':'shc-ai-transition-v1','parameters':{'httpMethod':'POST','path':'shc-ai-transitions',
         'authentication':'headerAuth','responseMode':'responseNode'},'credentials':{'httpHeaderAuth':{'id':credential_id,'name':'SHC local transition receiver'}}},
        {'id':'gmail','name':'Gmail — AUTHORIZE OAUTH THEN ENABLE','type':'n8n-nodes-base.gmail','typeVersion':2.1,
         'disabled':True,'position':[260,0],'parameters':{'resource':'message','operation':'send',
         'sendTo':'varakalavasanthroy@gmail.com','subject':'={{ ($json.body.simulation ? "[SIMULATION] " : "") + "SHC AI: " + $json.body.kind }}',
         'message':'={{ JSON.stringify($json.body, null, 2) }}','options':{}},'retryOnFail':False},
        {'id':'receipt-callback','name':'Enable delivery receipt after Gmail authorization','type':'n8n-nodes-base.httpRequest','typeVersion':4.2,
         'disabled':True,'position':[500,0],'parameters':{'method':'POST','url':'http://127.0.0.1:20130/notification-result',
         'authentication':'genericCredentialType','genericAuthType':'httpHeaderAuth','sendBody':True,'specifyBody':'json',
         'jsonBody':"={{ { transition_id: $('Authenticated local transition').first().json.body.transition_id, message_id: $json.id } }}",'options':{}},
         'credentials':{'httpHeaderAuth':{'id':credential_id,'name':'SHC local transition receiver'}},'retryOnFail':False},
        {'id':'receipt','name':'Receipt does not claim Gmail delivery','type':'n8n-nodes-base.respondToWebhook','typeVersion':1.4,
         'position':[760,0],'parameters':{'respondWith':'json','responseBody':"={{ JSON.stringify({ accepted: true, gmail_status: $json.gmail_status || ($json.id ? 'SENT' : 'OAUTH_REQUIRED'), message_id: $json.id || null }) }}",'options':{'responseCode':200}}}],
      'connections':{'Authenticated local transition':{'main':[[{'node':'Gmail — AUTHORIZE OAUTH THEN ENABLE','type':'main','index':0}]]},
         'Gmail — AUTHORIZE OAUTH THEN ENABLE':{'main':[[{'node':'Enable delivery receipt after Gmail authorization','type':'main','index':0}]]},
         'Enable delivery receipt after Gmail authorization':{'main':[[{'node':'Receipt does not claim Gmail delivery','type':'main','index':0}]]}},
      'settings':{'executionOrder':'v1','saveDataSuccessExecution':'none','saveDataErrorExecution':'all'}}
    # Credentials are references, not exported secret values.
    (BASE/'config').mkdir(exist_ok=True)
    (BASE/'config/n8n-transition-workflow.json').write_text(json.dumps(workflow,indent=2),encoding='utf-8')
    workflow_id=s.get('N8N_TRANSITION_WORKFLOW_ID')
    if not workflow_id:
        result=api('/workflows',workflow);workflow_id=result['id'];store_secret('N8N_TRANSITION_WORKFLOW_ID',workflow_id)
        api('/workflows/'+workflow_id+'/activate',{'versionId':result['versionId']})
    elif options.update_template:
        old=api('/workflows/'+workflow_id)
        if any(n.get('credentials',{}).get('gmailOAuth2') for n in old['nodes']):
            raise RuntimeError('Gmail already configured; preserving user edits. Apply receipt node changes in the UI.')
        save('n8n-workflow-before-template-update.json',old)
        result=api('/workflows/'+workflow_id,{**workflow,'versionId':old['versionId']},'PATCH')
        api('/workflows/'+workflow_id+'/activate',{'versionId':result['versionId']})
    save('n8n-provisioning.json',{'workflow_id':workflow_id,'webhook':'http://127.0.0.1:5678/webhook/shc-ai-transitions',
        'authentication':'headerAuth','gmail':'OAUTH_REQUIRED; node disabled','owner_created_only_if_empty':True})
    print('Local authenticated n8n receipt workflow provisioned. Gmail node remains disabled pending OAuth.')

if __name__=='__main__':main()
