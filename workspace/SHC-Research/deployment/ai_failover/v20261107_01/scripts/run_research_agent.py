"""Supported entry point for eligible read-only SHC agent turns.

OpenClaw alone owns model fallback. This wrapper observes its final executionTrace;
it never retries a turn, transfers a Codex session, or submits engineering work.
"""
import argparse, datetime, json, subprocess, sys, uuid
from common import BASE, PRIVATE, save, protected_transfer
from transition_state import Transitions

def invoke_once(command,deadline_seconds):
    child=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
        text=True,encoding='utf-8',errors='replace')
    try:
        stdout,stderr=child.communicate(timeout=deadline_seconds)
        return subprocess.CompletedProcess(command,child.returncode,stdout,stderr)
    except subprocess.TimeoutExpired:
        child.kill()
        try:child.wait(timeout=3)
        except subprocess.TimeoutExpired:pass
        # Never call communicate() again without a deadline: descendant handles
        # can keep a Windows pipe open after the launcher exits.
        return subprocess.CompletedProcess(command,124,
            json.dumps({'status':'CLIENT_OUTCOME_UNKNOWN','error':{'reason':'client_timeout'}}),
            'Client deadline expired; server outcome must be reconciled before retrying.')

def receipt_event(envelope):
    if envelope.get('status')!='ok':return None
    result=envelope.get('result') or {};meta=result.get('meta') or {}
    trace=meta.get('executionTrace') or {};receipt=(meta.get('agentMeta') or {}).get('terminalReceipt') or {}
    requested=receipt.get('requested') or {};effective=receipt.get('effective') or {}
    if not trace.get('attempts') or not result.get('payloads'):return None
    if trace['attempts'][-1].get('result')!='success':return None
    if (meta.get('completion') or {}).get('finishReason')!='stop':return None
    if not any(p.get('text') for p in result['payloads']):return None
    def ref(p):return '/'.join(str(p.get(k,'')) for k in ('provider','model'))
    winner=ref(effective) if effective else '/'.join(str(trace.get(k,'')) for k in ('winnerProvider','winnerModel'))
    failed=next((a for a in trace['attempts'] if a.get('result')!='success'),{})
    # Preserve reported fields only. Generic rate_limit/billing is never promoted to subscription exhaustion.
    failure={k:failed.get(k) for k in ('status','code','reason','reset_time') if failed.get(k) is not None}
    simulation=requested.get('provider','').startswith('shc-simulator')
    return {'schema_version':1,'component':'OpenClaw.supported.fallback','event':'model_result',
        'timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'request_id':envelope.get('runId'),'combo':'SHC_OPENCLAW_CONTROLLED_SIMULATION' if simulation else 'shc-research',
        'simulation':simulation,
        'primary_model':ref(requested),'selected_model':winner,'response_verified':True,
        'fallback_succeeded':trace.get('fallbackUsed') is True,
        'primary_verified':trace.get('fallbackUsed') is False,'failure':failure or None,
        'evidence':'OpenClaw terminalReceipt + executionTrace; completed text result'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--message-file',required=True);p.add_argument('--timeout',type=int,default=120)
    p.add_argument('--agent',choices=['shc-research','shc-failover-test'],default='shc-research')
    args=p.parse_args()
    # No automatic retry: an ambiguous client timeout requires checking the saved run/session state.
    if not 10<=args.timeout<=600:raise SystemExit('Timeout must be 10–600 seconds.')
    from pathlib import Path
    text=Path(args.message_file).read_text('utf-8')
    if not 1<=len(text)<=4000:raise SystemExit('Eligible local request must be 1–4000 characters.')
    request_id=str(uuid.uuid4())
    private_record=PRIVATE/f'agent-{request_id}.json'
    private_record.write_text(json.dumps({'status':'REQUESTED','session_id':request_id,'agent':args.agent,
        'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}),encoding='utf-8')
    with protected_transfer(text) as prompt:
        command=['openclaw','agent','--agent',args.agent,'--session-id',request_id,
            '--json','--timeout',str(args.timeout),'--message-file',str(prompt)]
        proc=invoke_once(command,args.timeout+30)
    try:result=json.loads(proc.stdout)
    except ValueError:result={'status':'CLIENT_ERROR','exit_code':proc.returncode}
    # Actual research replies belong in the restricted directory, not the public dashboard.
    temporary=private_record.with_suffix('.tmp');temporary.write_text(json.dumps(result,indent=2),encoding='utf-8');temporary.replace(private_record)
    event=receipt_event(result)
    if not event:
        error=result.get('error') or {}
        event={'component':'SHC.client.transport','event':'model_failure','terminal':True,
            'timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),'request_id':request_id,
            'combo':'CONTROLLED_TERMINAL_FAILURE_TEST' if args.agent=='shc-failover-test' else 'shc-research',
            'simulation':args.agent=='shc-failover-test','selected_model':None,'primary_model':None,
            'outcome_unknown':result.get('status')=='CLIENT_OUTCOME_UNKNOWN',
            'fallback_succeeded':False,'failure':{k:error[k] for k in ['status','code','reason','reset_time'] if k in error},
            'evidence':'Terminal CLI outcome without a verified completion; unreported provider classification remains unknown'}
    if event:
        Transitions(PRIVATE/'transitions.sqlite').observe(event)
        with (PRIVATE/'agent-receipts.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(event)+'\n')
    print(json.dumps({'request_id':request_id,'exit_code':proc.returncode,'status':result.get('status'),
        'route':event.get('selected_model') if event else None}))
    raise SystemExit(proc.returncode)

if __name__=='__main__':main()
