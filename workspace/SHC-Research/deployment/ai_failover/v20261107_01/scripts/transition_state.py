"""Durable transition state. Observes evidence; never routes or executes jobs."""
import datetime as dt
import hashlib
import json
import sqlite3
from contextlib import contextmanager

def classify(failure):
    code = (failure or {}).get('code')
    status = (failure or {}).get('status')
    if status == 429 and code in ('insufficient_quota','usage_limit_reached','quota_exceeded'):
        return 'quota_exhausted'
    if status in (401,403): return 'authentication'
    if status == 429: return 'rate_limited_unclassified'
    if status in (408,504): return 'timeout'
    if status in (502,503): return 'provider_unavailable'
    reason=(failure or {}).get('reason')
    if reason=='billing': return 'provider_billing_or_quota; subscription exhaustion not independently confirmed'
    if reason in ('auth','auth_permanent'):return 'authentication'
    if reason=='rate_limit':return 'rate_limited_unclassified'
    if reason=='timeout':return 'timeout'
    if reason=='client_timeout':return 'client_timeout; provider outcome unknown'
    return 'unclassified'

class Transitions:
    def __init__(self, path):
        self.path = str(path)
        with self.db() as c:
            c.executescript('''CREATE TABLE IF NOT EXISTS route_state(route TEXT PRIMARY KEY, state TEXT, last_event TEXT);
                CREATE TABLE IF NOT EXISTS observed(id TEXT PRIMARY KEY);
                CREATE TABLE IF NOT EXISTS metadata(key TEXT PRIMARY KEY,value TEXT);
                CREATE TABLE IF NOT EXISTS outbox(id INTEGER PRIMARY KEY, route TEXT, payload TEXT,
                n8n_status TEXT DEFAULT 'pending', gmail_status TEXT DEFAULT 'OAUTH_REQUIRED', created TEXT);''')
    @contextmanager
    def db(self):
        c = sqlite3.connect(self.path, timeout=10)
        try:
            c.execute('PRAGMA journal_mode=WAL')
            with c:
                yield c
        finally:
            c.close()
    def observe(self, event):
        terminal_failure=event.get('event')=='model_failure' and event.get('terminal') is True
        identity={k:event.get(k) for k in ('component','event','request_id')} if event.get('request_id') else event
        fingerprint=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
        if event.get('event')=='model_result':
            with self.db() as c:
                if c.execute('SELECT 1 FROM observed WHERE id=?',(fingerprint,)).fetchone():return None
        if (event.get('event')=='model_failure' or (event.get('event')=='model_result' and event.get('failure'))) and event.get('component') in ('OmniRoute.native.combo','OpenClaw.supported.fallback','SHC.client.transport'):
            with self.db() as c:
                prior=c.execute("SELECT value FROM metadata WHERE key='last_failure'").fetchone()
                if not prior or not self.older(event,json.loads(prior[0])):
                    c.execute('INSERT OR REPLACE INTO metadata VALUES (?,?)',('last_failure',json.dumps(event)))
            if event.get('event')=='model_failure' and not terminal_failure:return None
        if not terminal_failure and (event.get('event') != 'model_result' or not event.get('response_verified')): return None
        if event.get('component') not in ('OmniRoute.native.combo','OpenClaw.supported.fallback','SHC.client.transport'): return None
        route = event.get('combo') or 'openclaw-default'
        with self.db() as c:
            if c.execute('SELECT 1 FROM observed WHERE id=?',(fingerprint,)).fetchone(): return None
            c.execute('INSERT INTO observed VALUES (?)',(fingerprint,))
            row = c.execute('SELECT state,last_event FROM route_state WHERE route=?',(route,)).fetchone()
            if row and self.older(event,json.loads(row[1])):return None
            previous = row[0] if row else 'primary'
            target = ('unverified' if event.get('outcome_unknown') else 'unavailable') if terminal_failure else ('fallback' if event.get('fallback_succeeded') else ('primary' if event.get('primary_verified') else previous))
            c.execute('INSERT OR REPLACE INTO route_state VALUES (?,?,?)',(route,target,json.dumps(event)))
            if target == previous: return None
            payload = {'kind':('ai_request_outcome_unknown' if target=='unverified' else 'provider_failure' if target=='unavailable' else 'provider_fallback' if target=='fallback' else 'provider_recovery'),
                'route':route,'model':event.get('selected_model'),'primary_model':event.get('primary_model'),
                'failure_category':classify(event.get('failure')) if target!='primary' else 'recovered_after_verified_success',
                'fallback_succeeded':bool(event.get('fallback_succeeded')),
                'reset_time':(event.get('failure') or {}).get('reset_time'),
                'simulation':bool(event.get('simulation')), 'component':event['component'],
                'request_id':event.get('request_id')}
            if event.get('outcome_unknown'):payload['fallback_verification']='unverified; do not automatically resubmit'
            if str(event.get('selected_model','')).endswith('/shc-local'):
                payload['backend_model']='shc-gemma4:16k (via authenticated OmniRoute)'
            stamp=dt.datetime.now(dt.timezone.utc).isoformat()
            cur=c.execute('INSERT INTO outbox(route,payload,created) VALUES (?,?,?)',(route,json.dumps(payload),stamp))
            payload['transition_id']=cur.lastrowid
            c.execute('UPDATE outbox SET payload=? WHERE id=?',(json.dumps(payload),cur.lastrowid))
            return payload

    @staticmethod
    def older(event,prior):
        try:
            a=dt.datetime.fromisoformat(event['timestamp']);b=dt.datetime.fromisoformat(prior['timestamp'])
            return a<b
        except (ValueError,TypeError,KeyError):return False
