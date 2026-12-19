"""Provision one namespaced, loopback, authenticated scientific review receiver.

Only review receipts are accepted. No approval, job, email or arbitrary-code
submission is possible. Existing workflows and credentials are not modified.
Credentials stay in n8n's encrypted store and the existing Windows DPAPI store.
"""
from __future__ import annotations
import argparse
import datetime
import hashlib
import http.cookiejar
import json
from pathlib import Path
import secrets as random
import socket
import sys
import re
import urllib.error
import urllib.request
from uuid import uuid4
from uuid import UUID

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
AI_BASE = ROOT/'deployment/ai_failover/v20261107_01'
NAME = 'SHC scientific review receipts v1 — no execution or approval'
PATH = 'shc-scientific-review-v1'
SECRET_KEY = 'SHC_RESEARCH_REVIEW_SECRET'
CRED_KEY = 'SHC_RESEARCH_REVIEW_CREDENTIAL_ID'
WORKFLOW_KEY = 'SHC_RESEARCH_REVIEW_WORKFLOW_ID'

VALIDATOR_JS = """const body = $input.first().json.body;
const expected = ['artifact_sha256','review_id','schema_version'];
const plain = body !== null && typeof body === 'object' && !Array.isArray(body);
const keys = plain ? Object.keys(body).sort() : [];
const valid = plain && JSON.stringify(keys) === JSON.stringify(expected)
 && body.schema_version === 1
 && typeof body.review_id === 'string'
 && /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(body.review_id)
 && typeof body.artifact_sha256 === 'string' && /^[0-9a-f]{64}$/.test(body.artifact_sha256);
if (!valid) return [{json:{valid:false,received:false,error:'INVALID_REVIEW_CONTRACT',approval_granted:false}}];
return [{json:{valid:true,received:true,schema_version:1,review_id:body.review_id,
 artifact_sha256:body.artifact_sha256,decision:'PENDING_HUMAN_REVIEW',
 approval_granted:false,scheduler:'Prefect only'}}];"""


def build_workflow(credential_id):
    return {'name': NAME, 'nodes': [
        {'id': 'incoming', 'name': 'Authenticated local review request',
         'type': 'n8n-nodes-base.webhook', 'typeVersion': 2, 'position': [0, 0],
         'webhookId': PATH, 'parameters': {'httpMethod': 'POST', 'path': PATH,
            'authentication': 'headerAuth', 'responseMode': 'responseNode',
            'options': {'ipWhitelist': '127.0.0.1,::1,::ffff:127.0.0.1'}},
         'credentials': {'httpHeaderAuth': {'id': credential_id, 'name': 'SHC scientific review receiver'}}},
        {'id': 'validate', 'name': 'Validate fixed review contract only',
         'type': 'n8n-nodes-base.code', 'typeVersion': 2, 'position': [260, 0],
         'parameters': {'mode': 'runOnceForAllItems', 'jsCode': VALIDATOR_JS}},
        {'id': 'receipt', 'name': 'Receipt is not scientific approval',
         'type': 'n8n-nodes-base.respondToWebhook', 'typeVersion': 1.4, 'position': [520, 0],
         'parameters': {'respondWith': 'json', 'responseBody': '={{ JSON.stringify($json) }}',
                        'options': {'responseCode': '={{ $json.valid ? 202 : 400 }}'}}}],
      'connections': {'Authenticated local review request': {'main': [[{
            'node': 'Validate fixed review contract only', 'type': 'main', 'index': 0}]]},
          'Validate fixed review contract only': {'main': [[{
            'node': 'Receipt is not scientific approval', 'type': 'main', 'index': 0}]]}},
      'settings': {'executionOrder': 'v1', 'saveDataSuccessExecution': 'none', 'saveDataErrorExecution': 'all'}}


def runtime_helpers():
    sys.path.insert(0, str(AI_BASE/'scripts'))
    from common import secrets, store_secret
    return secrets, store_secret


def local_api(values):
    client = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def api(path, body=None, method=None):
        req = urllib.request.Request('http://127.0.0.1:5678/rest'+path,
              data=None if body is None else json.dumps(body).encode(),
              headers={'Content-Type': 'application/json'}, method=method)
        with client.open(req, timeout=20) as response: return json.load(response)['data']
    api('/login', {'emailOrLdapLoginId': 'varakalavasanthroy@gmail.com', 'password': values['N8N_OWNER_PASSWORD']})
    return api


def write_report(name, report):
    report.setdefault('software', {'n8n':json.loads((ROOT/'n8n/node_modules/n8n/package.json').read_text())['version'],
                                  'python':sys.version.split()[0]})
    report.setdefault('input_configuration', 'Namespaced loopback review-receipt channel; no scientific approval or execution')
    path = HERE/name
    if path.exists():
        history = HERE/'history';history.mkdir(exist_ok=True)
        (history/(datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-'+name)).write_bytes(path.read_bytes())
    path.write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf-8')


def check_local_confinement():
    """No network configuration changes. Test only this workstation's own IPs."""
    import psutil
    starter = (ROOT/'scripts/start-n8n.ps1').read_text(encoding='utf-8')
    if "$env:N8N_LISTEN_ADDRESS = '127.0.0.1'" not in starter:
        raise RuntimeError('Existing n8n starter is not explicitly loopback-only')
    listeners = [c for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port==5678]
    if any(c.laddr.ip not in ('127.0.0.1', '::1') for c in listeners):
        raise RuntimeError('n8n has a non-loopback listener')
    addresses = sorted({a.address for rows in psutil.net_if_addrs().values() for a in rows
                        if a.family==socket.AF_INET and not a.address.startswith(('127.', '169.254.'))})
    nonlocal_open = []
    for address in addresses:
        with socket.socket() as probe:
            probe.settimeout(2)
            if probe.connect_ex((address, 5678))==0: nonlocal_open.append(address)
    if nonlocal_open: raise RuntimeError('n8n reachable on a non-loopback self-interface')
    return {'starter_loopback_binding': True, 'visible_listener_count': len(listeners),
            'nonloopback_self_interfaces_tested': len(addresses), 'nonloopback_interfaces_reachable': 0,
            'limitation': 'Host/MXC listener enumeration may be incomplete; own-interface probes and route IP allowlist are additional evidence'}


def provision():
    confinement = check_local_confinement()
    read_secrets, store_secret = runtime_helpers(); values = read_secrets()
    api = local_api(values)
    secret = values.get(SECRET_KEY)
    if not secret:
        secret = random.token_urlsafe(40);store_secret(SECRET_KEY, secret)
    credential_id = values.get(CRED_KEY)
    if not credential_id:
        listed = api('/credentials')
        if isinstance(listed, dict): listed = listed.get('data', [])
        matches = [c for c in listed if c.get('name')=='SHC scientific review receiver']
        if matches: raise RuntimeError('Unreconciled existing review credential; inspect before repeating creation')
        credential = api('/credentials', {'name': 'SHC scientific review receiver', 'type': 'httpHeaderAuth',
            'data': {'name': 'X-SHC-Review-Key', 'value': secret}})
        credential_id = credential['id'];store_secret(CRED_KEY, credential_id)
    workflow_id = values.get(WORKFLOW_KEY)
    if not workflow_id:
        listed = api('/workflows')
        if isinstance(listed, dict): listed = listed.get('data', [])
        if any(w.get('name')==NAME for w in listed):
            raise RuntimeError('Unreconciled existing review workflow; inspect before repeating creation')
        workflow = api('/workflows', build_workflow(credential_id))
        workflow_id = workflow['id'];store_secret(WORKFLOW_KEY, workflow_id)
    else:
        workflow = api('/workflows/'+workflow_id)
        if workflow.get('name') != NAME: raise RuntimeError('Saved review workflow identity changed')
        expected = build_workflow(credential_id)
        observed = {n['id']:n for n in workflow['nodes']}
        if set(observed) != {n['id'] for n in expected['nodes']}:
            raise RuntimeError('Review workflow node identities changed; preserving edits for review')
        for node in expected['nodes']:
            if any(observed[node['id']].get(k) != node[k] for k in node):
                raise RuntimeError('Review workflow definition changed; preserving edits for review')
        if workflow.get('connections') != expected['connections']:
            raise RuntimeError('Review workflow connections changed; preserving edits for review')
    if not workflow.get('active'):
        api('/workflows/'+workflow_id+'/activate', {'versionId': workflow['versionId']})
    current = api('/workflows/'+workflow_id)
    if current.get('active') is not True: raise RuntimeError('New review workflow activation not confirmed')
    report = {'execution_id': 'n8n_scientific_review_20261108_01',
       'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
       'workflow_id': workflow_id, 'version_id': current.get('versionId'),
       'active_version_id': current.get('activeVersionId'), 'active': True,
       'credential_id': credential_id, 'webhook_url': 'http://127.0.0.1:5678/webhook/'+PATH,
       'header_name': 'X-SHC-Review-Key', 'secret_storage': 'Existing current-user Windows DPAPI and encrypted n8n credential store',
       'effects': 'Receipt only; no approval, scientific job submission or email', 'confinement': confinement,
       'rollback': {'action': 'POST /rest/workflows/'+workflow_id+'/deactivate',
                    'delete_after_review_only': 'New workflow '+workflow_id+' and dedicated credential '+credential_id}}
    write_report('N8N_REVIEW_PROVISIONING.json', report)
    return report


def test_endpoint():
    read_secrets, _ = runtime_helpers(); values = read_secrets()
    valid = {'schema_version': 1, 'review_id': str(uuid4()), 'artifact_sha256': hashlib.sha256(b'CONTROLLED_REVIEW_RECEIPT_TEST_NOT_AN_APPROVAL').hexdigest()}
    rows = []
    for name, payload, key in [('missing_auth', valid, None), ('wrong_auth', valid, 'SYNTHETIC_WRONG_KEY'),
         ('null_body', None, values[SECRET_KEY]),
         ('missing_review_identity', {'schema_version':1,'artifact_sha256':valid['artifact_sha256']}, values[SECRET_KEY]),
         ('malformed_hash', {**valid, 'artifact_sha256': 'invalid'}, values[SECRET_KEY]),
         ('unexpected_execution_field', {**valid, 'command': 'DO_NOT_EXECUTE'}, values[SECRET_KEY]),
         ('valid_receipt', valid, values[SECRET_KEY])]:
        headers={'Content-Type':'application/json'}
        if key: headers['X-SHC-Review-Key']=key
        req = urllib.request.Request('http://127.0.0.1:5678/webhook/'+PATH,
                  data=json.dumps(payload).encode(),headers=headers)
        try:
            with urllib.request.urlopen(req,timeout=40) as response:
                code=response.status; body=json.load(response)
        except urllib.error.HTTPError as exc:
            code=exc.code
            try:body=json.load(exc)
            except (ValueError,TypeError):body={}
        expected = (401,403) if name in ('missing_auth','wrong_auth') else (202,) if name=='valid_receipt' else (400,)
        okay=code in expected
        if name=='valid_receipt':
            okay=okay and body.get('review_id')==valid['review_id'] and body.get('artifact_sha256')==valid['artifact_sha256'] and body.get('approval_granted') is False and body.get('decision')=='PENDING_HUMAN_REVIEW'
        rows.append({'test':name,'http_status':code,'passed':okay,
                     'receipt_decision':body.get('decision'),'approval_granted':body.get('approval_granted')})
    report={'execution_id':'n8n_scientific_review_http_tests_20261108_01',
            'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'input_classification':'CONTROLLED_INTEGRATION_TEST_NO_SCIENTIFIC_APPROVAL',
            'tests':rows,'all_passed':all(r['passed'] for r in rows),'emails_sent':0,'scientific_jobs_submitted':0}
    write_report('N8N_REVIEW_HTTP_TESTS.json',report)
    return report


def send_review(review_id, artifact_sha256):
    """A single authenticated receipt request, never a decision or job submission.

    The authoritative evidence DB must first bind this stable ID/hash to the
    reviewed artifact. An ambiguous HTTP outcome must be inspected, not retried.
    """
    if str(UUID(review_id)) != review_id or not re.fullmatch(r'[0-9a-f]{64}', artifact_sha256):
        raise ValueError('Canonical review UUID and lowercase SHA-256 required')
    read_secrets, _ = runtime_helpers(); values = read_secrets()
    payload = {'schema_version': 1, 'review_id': review_id, 'artifact_sha256': artifact_sha256}
    req = urllib.request.Request('http://127.0.0.1:5678/webhook/'+PATH,
          data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json',
          'X-SHC-Review-Key': values[SECRET_KEY]})
    with urllib.request.urlopen(req, timeout=20) as response:
        code=response.status; result=json.load(response)
    if (code != 202 or result.get('review_id') != review_id
            or result.get('artifact_sha256') != artifact_sha256
            or result.get('approval_granted') is not False
            or result.get('decision') != 'PENDING_HUMAN_REVIEW'):
        raise RuntimeError('Receipt failed validation; no scientific approval is established')
    return {**result,'http_status':code}


def deactivate_review():
    """Reversible rollback limited to this specifically stored namespace."""
    read_secrets, _ = runtime_helpers(); values = read_secrets(); api = local_api(values)
    ident = values[WORKFLOW_KEY]
    current = api('/workflows/'+ident)
    if current.get('name') != NAME:
        raise RuntimeError('Stored workflow identity does not match this integration; refusing rollback')
    if current.get('active'): api('/workflows/'+ident+'/deactivate', {})
    result = api('/workflows/'+ident)
    if result.get('active') is not False: raise RuntimeError('Review workflow deactivation not confirmed')
    report={'workflow_id':ident,'active':False,'credentials_preserved':True,
            'existing_workflows_untouched':True,'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    write_report('N8N_REVIEW_ROLLBACK.json',report)
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--activate-new-review',action='store_true')
    parser.add_argument('--test',action='store_true')
    parser.add_argument('--send-review')
    parser.add_argument('--artifact-sha256')
    parser.add_argument('--deactivate-review',action='store_true')
    args=parser.parse_args()
    if not args.activate_new_review and not args.test and not args.send_review and not args.deactivate_review:raise SystemExit('Choose explicit provisioning, test, review receipt or rollback')
    if args.deactivate_review and (args.activate_new_review or args.test or args.send_review):raise SystemExit('Rollback must be a standalone action')
    if args.activate_new_review:print(json.dumps(provision(),indent=2))
    if args.test:
        result=test_endpoint();print(json.dumps(result,indent=2))
        if not result['all_passed']:raise SystemExit(1)
    if args.send_review:
        if not args.artifact_sha256: raise SystemExit('Artifact hash is required')
        print(json.dumps(send_review(args.send_review, args.artifact_sha256), indent=2))
    if args.deactivate_review:print(json.dumps(deactivate_review(),indent=2))


if __name__=='__main__':main()
