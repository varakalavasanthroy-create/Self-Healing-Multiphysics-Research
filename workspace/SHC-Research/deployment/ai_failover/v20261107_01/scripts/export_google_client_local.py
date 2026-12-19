"""One-time loopback form for an approved visible Google Console client export.

Used when the browser-generated Download JSON cannot be retrieved. This is a
reconstructed web-client export, not a claimed original Google download.
No Google login, OAuth grant, token capture, API call or email is performed.
"""
import datetime, html, http.server, json, os, secrets as random, subprocess
import urllib.parse
from pathlib import Path
from common import PRIVATE, dpapi, save
from prepare_gmail_client import CALLBACK,client_data

TOKEN=random.token_urlsafe(32)
CREATED=False


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,code,text):
        b=text.encode();self.send_response(code)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Security-Policy',"default-src 'none'; form-action 'self'; frame-ancestors 'none'")
        self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        if self.path!='/'+TOKEN:return self.reply(404,'Not found')
        self.reply(200,'<h1>SHC approved local client export</h1>'
            '<p>This form saves only the approved Google web client locally. It grants no Gmail access.</p>'
            '<form method="POST"><input type="hidden" name="csrf" value="'+html.escape(TOKEN)+'">'
            '<label>Client ID <input name="clientId" autocomplete="off" required></label><br>'
            '<label>Client Secret <input type="password" name="clientSecret" autocomplete="off" required></label><br>'
            '<button>Save protected local export</button></form>')
    def do_POST(self):
        global CREATED
        expected='http://127.0.0.1:'+str(self.server.server_port)
        if self.path!='/'+TOKEN or self.headers.get('Origin')!=expected:return self.reply(403,'Rejected origin or path')
        size=int(self.headers.get('Content-Length','0'))
        if CREATED or not 1<=size<=8192:return self.reply(409,'Already processed or invalid request')
        if self.headers.get('Content-Type','').split(';')[0]!='application/x-www-form-urlencoded':return self.reply(415,'Invalid content type')
        f=urllib.parse.parse_qs(self.rfile.read(size).decode(),strict_parsing=True)
        if f.get('csrf')!=[TOKEN]:return self.reply(403,'Rejected form token')
        d={'web':{'client_id':f.get('clientId',[''])[0],'project_id':'gen-lang-client-0907882159',
            'client_secret':f.get('clientSecret',[''])[0],'auth_uri':'https://accounts.google.com/o/oauth2/auth',
            'token_uri':'https://oauth2.googleapis.com/token','redirect_uris':[CALLBACK]}}
        try:client_data(d,CALLBACK)
        except ValueError:return self.reply(400,'Invalid client details; nothing saved')
        CREATED=True
        # User explicitly requested a file in Downloads and a local protected copy.
        path=Path.home()/'Downloads'/('shc_n8n_oauth_client_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'.json')
        path.touch(exist_ok=False)
        user=os.environ['USERDOMAIN']+'\\'+os.environ['USERNAME']
        subprocess.run(['icacls',str(path),'/inheritance:r','/grant:r',user+':F','SYSTEM:F'],capture_output=True,check=True)
        blob=json.dumps(d,indent=2).encode()
        path.write_bytes(blob)
        sealed=PRIVATE/(path.stem+'.dpapi');sealed.write_bytes(dpapi(blob,True))
        save('gmail-client-local-export.json',{'source':'Approved visible Google Console OAuth client-created dialog; reconstructed export',
            'downloads_path':str(path),'protected_copy':str(sealed),'callback':CALLBACK,
            'plaintext_file_acl':'Current Windows user and SYSTEM only','oauth_authorized':False})
        self.reply(200,'<h1>Saved protected local export</h1><p>Client details were saved locally. Google consent is still required.</p>')


if __name__=='__main__':
    with http.server.HTTPServer(('127.0.0.1',0),Handler) as server:
        server.timeout=2
        print('LOCAL_FORM_URL=http://127.0.0.1:'+str(server.server_port)+'/'+TOKEN,flush=True)
        until=datetime.datetime.now().timestamp()+600
        while not CREATED and datetime.datetime.now().timestamp()<until:server.handle_request()
