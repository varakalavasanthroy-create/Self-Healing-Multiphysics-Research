"""One-shot loopback receiver for a browser-API screenshot, without clipboard use."""
import base64,http.server,secrets as random,time,urllib.parse
from common import BASE

token=random.token_urlsafe(32);done=False
class Proof(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def respond(self,code,text):
        b=text.encode();self.send_response(code);self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Cache-Control','no-store');self.send_header('Content-Security-Policy',"default-src 'none'; form-action 'self'; frame-ancestors 'none'")
        self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        if self.path!='/'+token:return self.respond(404,'Not found')
        self.respond(200,'<h1>Local browser screenshot archive</h1><form method="POST"><label>Screenshot <textarea name="image"></textarea></label><button>Save screenshot</button></form>')
    def do_POST(self):
        global done
        if done or self.path!='/'+token or self.headers.get('Origin')!='http://127.0.0.1:'+str(self.server.server_port):return self.respond(403,'Rejected')
        n=int(self.headers.get('Content-Length','0'))
        if not 1<=n<=2000000:return self.respond(413,'Invalid size')
        try:
            f=urllib.parse.parse_qs(self.rfile.read(n).decode(),strict_parsing=True)
            b=base64.b64decode(f['image'][0],validate=True)
            if not b.startswith(b'\xff\xd8\xff'):raise ValueError('Not JPEG')
        except Exception:return self.respond(400,'Invalid JPEG')
        target=BASE/'reports/google-gmail-send-only-proof.jpg'
        if target.exists():return self.respond(409,'Archive already exists')
        target.write_bytes(b);done=True;self.respond(200,'<h1>Saved screenshot archive</h1>')

if __name__=='__main__':
    with http.server.HTTPServer(('127.0.0.1',0),Proof) as s:
        s.timeout=2;print('http://127.0.0.1:'+str(s.server_port)+'/'+token,flush=True)
        deadline=time.monotonic()+300
        while not done and time.monotonic()<deadline:s.handle_request()
