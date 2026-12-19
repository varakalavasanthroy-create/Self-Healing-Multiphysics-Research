"""Prepared independent-monitor client; default configuration makes zero requests."""
from pathlib import Path
import hashlib
import json
import urllib.request
from urllib.parse import urlparse
from shc.desktop_health import all_critical_healthy,critical_state,utc
from shc.heartbeat_policy import HeartbeatPolicy

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):raise ValueError('Heartbeat redirects are prohibited')

def send(snapshot,settings,secret_url=None):
    if settings.get('enabled') is not True:return {'state':'DISABLED_PENDING_COLLEGE_IT_APPROVAL','external_request_sent':False}
    approval=Path(settings.get('it_approval_reference',''))
    if not approval.is_file() or hashlib.sha256(approval.read_bytes()).hexdigest()!=settings.get('it_approval_sha256'):
        raise PermissionError('Reviewed IT approval reference/hash is missing or changed')
    policy=HeartbeatPolicy(enabled=True,it_approval_reference=str(approval),approved_hostname=settings.get('approved_hostname'))
    policy.validate_destination(secret_url or '')
    parsed=urlparse(secret_url)
    if parsed.query or parsed.fragment:raise ValueError('Use the approved check UUID URL; no arbitrary query or auto-provisioning')
    if critical_state(snapshot)=='UNKNOWN':return {'state':'NOT_SENT_HEALTH_UNVERIFIED','external_request_sent':False}
    healthy=all_critical_healthy(snapshot)
    destination=secret_url.rstrip('/')+('' if healthy else '/fail')
    body=json.dumps({'observed_at':snapshot['observed_at'],'verified_service_health':healthy}).encode()
    req=urllib.request.Request(destination,data=body,headers={'Content-Type':'application/json'},method='POST')
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=5) as response:
        if response.status!=200 or response.read(100).strip()!=b'OK':raise RuntimeError('Heartbeat provider acceptance not verified')
    return {'state':'HEALTH_REPORTED' if healthy else 'SERVICE_FAILURE_REPORTED','external_request_sent':True,
            'accepted_at':utc(),'scope':'Independent provider must separately configure missed-ping/recovery Gmail delivery'}
