"""Verify supported subscription auth and a primary-only result before enabling SHC fallback.
Only the new shc-research agent is changed. Failed probes restore its previous model.
"""
import argparse, datetime, json, subprocess, uuid
from common import save

def cli(args):
    p=subprocess.run(['openclaw']+args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=150)
    if p.returncode:raise RuntimeError(p.stderr[-800:] or p.stdout[-800:])
    return p.stdout

def main():
    p=argparse.ArgumentParser();p.add_argument('--model',required=True,help='Current account-supported openai/<model> reference')
    model=p.parse_args().model
    if not model.startswith('openai/') or 'REQUIRED' in model:raise SystemExit('Use an account-supported openai/<model> reference.')
    # The supported login is scoped to this research agent, not the main agent.
    status=json.loads(cli(['models','status','--agent','shc-research','--json']))
    oauth=status.get('auth',{}).get('providersWithOAuth',[])
    if not any((x if isinstance(x,str) else x.get('provider','')).startswith(('openai','codex')) for x in oauth):
        raise SystemExit('No OpenClaw OAuth profile found. Complete supported local sign-in; no model setting was changed.')
    path='agents.entries.shc-research.model';before=json.loads(cli(['config','get',path,'--json']))
    verified=False
    committed=False
    try:
        cli(['config','set',path,json.dumps({'primary':model,'fallbacks':[]}),'--strict-json'])
        raw=cli(['agent','--agent','shc-research','--session-id',str(uuid.uuid4()),'--json','--timeout','120',
            '--message','Reply SHC_PRIMARY_VERIFIED only. Do not use tools.'])
        result=json.loads(raw);meta=result.get('result',{}).get('meta',{});trace=meta.get('executionTrace',{})
        texts=[p.get('text') for p in result.get('result',{}).get('payloads',[])]
        verified=result.get('status')=='ok' and trace.get('fallbackUsed') is False and trace.get('winnerProvider')=='openai' and 'SHC_PRIMARY_VERIFIED' in texts
        save('primary-probe.json',{'model':model,'verified':verified,'native_result':result})
        if not verified:raise RuntimeError('Primary-only completion was not verified.')
        cli(['config','set',path,json.dumps({'primary':model,'fallbacks':['shc-omniroute/shc-local']}),'--strict-json'])
        save('primary-readiness.json',{'model':model,'verified_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'status':'PRIMARY VERIFIED AT ACTIVATION; later recovery requires another successful completed primary turn',
            'failover_owner':'OpenClaw; OmniRoute local routes have one target each'})
        committed=True
        print('Verified primary and enabled supported OpenClaw fallback for shc-research. Main agent unchanged.')
    finally:
        if not committed:cli(['config','set',path,json.dumps(before),'--strict-json'])

if __name__=='__main__':main()
