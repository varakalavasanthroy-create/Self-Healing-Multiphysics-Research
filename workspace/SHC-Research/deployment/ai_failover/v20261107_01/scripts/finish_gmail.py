"""After the user assigns and authorizes Gmail OAuth in n8n, enable delivery + receipts.
No OAuth token/password is accepted on the command line. Optional explicit self-test.
"""
import argparse, datetime, http.cookiejar, json, time, urllib.request
from common import PRIVATE, secrets, save
from transition_state import Transitions

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--send-test',action='store_true');args=parser.parse_args()
    s=secrets();jar=http.cookiejar.CookieJar()
    client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    def api(path,body=None,method=None):
        req=urllib.request.Request('http://127.0.0.1:5678/rest'+path,
            data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'},method=method)
        with client.open(req,timeout=30) as r:return json.load(r)['data']
    api('/login',{'emailOrLdapLoginId':'varakalavasanthroy@gmail.com','password':s['N8N_OWNER_PASSWORD']})
    ident=s['N8N_TRANSITION_WORKFLOW_ID'];w=api('/workflows/'+ident)
    gmail=next(n for n in w['nodes'] if n['id']=='gmail')
    if not gmail.get('credentials',{}).get('gmailOAuth2',{}).get('id'):
        raise SystemExit('Gmail OAuth is not assigned. Authorize the Gmail node locally first; workflow unchanged.')
    credential_id=gmail['credentials']['gmailOAuth2']['id']
    credential=api('/credentials/'+credential_id+'?includeData=true')
    if credential.get('type')!='gmailOAuth2' or not credential.get('data',{}).get('oauthTokenData'):
        raise SystemExit('Google consent is not recorded for the assigned Gmail credential; workflow unchanged.')
    # Stored OAuth state is only an activation gate. A real returned Gmail message
    # ID below is still required to establish actual notification delivery.
    for n in w['nodes']:
        if n['id'] in ('gmail','receipt-callback'):n['disabled']=False
    update={k:w[k] for k in ['name','nodes','connections','settings','versionId']}
    result=api('/workflows/'+ident,update,'PATCH')
    api('/workflows/'+ident+'/activate',{'versionId':result['versionId']})
    state=Transitions(PRIVATE/'transitions.sqlite')
    with state.db() as c:
        # Only previously acknowledged receipt-only REAL transitions are eligible for a first email.
        rows=c.execute("SELECT id,payload FROM outbox WHERE n8n_status='accepted' AND gmail_status='OAUTH_REQUIRED'").fetchall()
        for row,payload in rows:
            if not json.loads(payload).get('simulation'):
                c.execute("UPDATE outbox SET n8n_status='pending' WHERE id=?",(row,))
        if args.send_test:
            route='GMAIL_OAUTH_ACCEPTANCE_TEST_V1'
            exists=c.execute('SELECT id FROM outbox WHERE route=?',(route,)).fetchone()
            if not exists:
                payload={'kind':'gmail_authorization_test','simulation':True,'route':route,
                    'model':'not applicable; notification self-test','failure_category':'none',
                    'fallback_succeeded':False,'reset_time':None}
                stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
                cur=c.execute('INSERT INTO outbox(route,payload,created) VALUES (?,?,?)',(route,json.dumps(payload),stamp))
                payload['transition_id']=cur.lastrowid;c.execute('UPDATE outbox SET payload=? WHERE id=?',(json.dumps(payload),cur.lastrowid))
    save('gmail-activation.json',{'workflow_id':ident,'enabled_after_local_credential_assignment':True,
        'delivery_verified':False,'note':'Only a successful Gmail message ID and receipt verifies delivery.'})
    if args.send_test:
        for _ in range(12):
            with state.db() as c:row=c.execute('SELECT gmail_status FROM outbox WHERE route=?',('GMAIL_OAUTH_ACCEPTANCE_TEST_V1',)).fetchone()
            if row and row[0].startswith('SENT:'):
                save('gmail-oauth-delivery-test.json',{'status':row[0],'verified':True,'scope':'Real n8n Gmail OAuth self-test'})
                print('Gmail OAuth delivery verified by its returned message ID.');return
            time.sleep(5)
        raise SystemExit('No verified Gmail delivery receipt yet. Inspect n8n execution history; do not blindly resend.')
    print('Gmail and receipt nodes enabled. Delivery remains unverified until a successful message ID is recorded.')

if __name__=='__main__':main()
