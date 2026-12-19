"""Idempotent local-only provisioning through authenticated OmniRoute APIs."""
import http.cookiejar
import json
import urllib.request
from common import BASE, request, secrets, store_secret, save

def configure():
    s = secrets()
    jar = http.cookiejar.CookieJar()
    client = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    def admin(path, body=None, method=None):
        req = urllib.request.Request('http://127.0.0.1:20128'+path,
            data=None if body is None else json.dumps(body).encode(),
            headers={'Content-Type':'application/json'}, method=method)
        with client.open(req, timeout=60) as r:
            return json.load(r)
    admin('/api/auth/login', {'password':s['INITIAL_PASSWORD']})
    admin('/api/settings', {'cloudEnabled':False,'requireLogin':True,
        'requireAuthForModels':True,'mcpEnabled':False,'a2aEnabled':False,
        'cliCompatProviders':[], 'modelsDevSyncEnabled':False,
        'fallbackStrategy':'fill-first'}, 'PATCH')
    nodes = admin('/api/provider-nodes')['nodes']
    node = next((n for n in nodes if n['prefix']=='shc-local'), None)
    if not node:
        node = admin('/api/provider-nodes', {'name':'SHC local Ollama only',
            'prefix':'shc-local','type':'openai-compatible','apiType':'chat',
            'baseUrl':'http://127.0.0.1:11434/v1'})['node']
    connections = admin('/api/providers')['connections']
    if not any(c['provider']==node['id'] for c in connections):
        admin('/api/providers', {'provider':node['id'],'apiKey':'ollama-local-marker',
            'name':'SHC local Ollama','defaultModel':'shc-gemma4:16k'})
    combos = admin('/api/combos')['combos']
    if not any(c['name']=='shc-local' for c in combos):
        admin('/api/combos', {'name':'shc-local','models':['shc-local/shc-gemma4:16k'],
            'strategy':'priority','config':{'maxRetries':0,'timeoutMs':180000,
                'concurrencyPerModel':1,'healthCheckEnabled':False}})
    else:
        combo=next(c for c in combos if c['name']=='shc-local')
        admin('/api/combos/'+combo['id'],{'models':['shc-local/shc-gemma4:16k']},'PUT')
    if not any(c['name']=='shc-hermes' for c in combos):
        admin('/api/combos',{'name':'shc-hermes','models':['shc-local/shc-gemma4:64k'],
            'strategy':'priority','config':{'maxRetries':0,'timeoutMs':180000,'concurrencyPerModel':1,'healthCheckEnabled':False}})
    if not s.get('ROUTER_API_KEY'):
        key = admin('/api/keys', {'name':'SHC local research client','noLog':True})
        store_secret('ROUTER_API_KEY',key['key'])
        save('router-key-metadata.json',{'id':key['id'],'name':key['name'],'noLog':True})
    key_meta=json.loads((BASE/'reports/router-key-metadata.json').read_text())
    admin('/api/keys/'+key_meta['id'],{'allowedModels':['shc-local','shc-local/shc-gemma4:16k','shc-hermes','shc-local/shc-gemma4:64k'],
        'noLog':True,'autoResolve':False},'PATCH')
    save('router-provisioning.json', {'base_url':'http://127.0.0.1:20128/v1',
        'local_provider_id':node['id'],'local_model':'shc-local/shc-gemma4:16k',
        'combo':'shc-local','cloud_connections_configured':0,
        'failover_owner':'OpenClaw after supported Codex sign-in; OmniRoute local route has ONE target',
        'settings':admin('/api/settings')})
    print('Authenticated local-only router configured; credentials remain DPAPI protected.')

if __name__ == '__main__':
    configure()
