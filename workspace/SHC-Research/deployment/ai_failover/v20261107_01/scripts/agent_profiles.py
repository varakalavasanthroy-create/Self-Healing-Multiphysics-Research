"""Generate isolated research clients. Never replace either application's global settings."""
import json, os, subprocess, sys, uuid
from pathlib import Path
from common import BASE, PRIVATE, secrets, save

def create():
    # The MSIX OpenClaw runtime uses its own Windows identity and cannot read Admin's desktop.
    # This shared area contains ONLY synthetic fixtures and secret-free configuration.
    shared=Path('C:/Users/Public/SHC-Research-AI');shared.mkdir(exist_ok=True)
    workspace=shared/'workspace';workspace.mkdir(exist_ok=True)
    if not (workspace/'STATUS.txt').exists():
        (workspace/'STATUS.txt').write_text('SHC_PROFILE_TOOL_READ_OK\nNo engineering job was submitted.\n')
    provider={'baseUrl':'http://127.0.0.1:20128/v1','apiKey':{'source':'store','provider':'shc','id':'SHC_ROUTER_API_KEY'},
        'api':'openai-completions','models':[{'id':'shc-local','name':'SHC local Ollama via OmniRoute',
        'contextWindow':16384,'maxTokens':512,'reasoning':False,'input':['text'],
        'cost':{'input':0,'output':0,'cacheRead':0,'cacheWrite':0}}]}
    config={'secrets':{'providers':{'shc':{'source':'store'}}},'models':{'mode':'merge','providers':{'shc-omniroute':provider}},
        'agents':{'defaults':{'workspace':str(workspace),'model':{'primary':'shc-omniroute/shc-local','fallbacks':[]},
            'maxConcurrent':1}},
        'tools':{'allow':['read','session_status'],'fs':{'workspaceOnly':True},'deny':['exec','write','edit','browser','process','nodes','cron','sessions_spawn']}}
    (BASE/'config/openclaw-local.json').write_text(json.dumps(config,indent=2))
    (shared/'openclaw-local.json').write_text(json.dumps(config,indent=2))
    candidate=json.loads(json.dumps(config));candidate['agents']['defaults']['model']={
        'primary':'openai/ACCOUNT_VERIFIED_MODEL_REQUIRED','fallbacks':['shc-omniroute/shc-local']}
    (BASE/'config/openclaw-codex-primary.CANDIDATE.json').write_text(json.dumps(candidate,indent=2))
    # A candidate name is not a claim of current account model availability. Activation requires discovery + probe.
    hermes=PRIVATE/'hermes-local';hermes.mkdir(exist_ok=True)
    data={'model':{'provider':'custom','default':'shc-hermes','base_url':'http://127.0.0.1:20128/v1',
        'context_length':65536,'ollama_num_ctx':65536,'key_env':'OPENAI_API_KEY',
        'extra_body':{'keep_alive':0,'think':False,'max_tokens':256}},
        'fallback_model':[], 'agent':{'max_turns':3,'reasoning_effort':'none'},
        'memory':{'memory_enabled':False,'user_profile_enabled':False},'compression':{'enabled':False},
        'platform_toolsets':{'cli':[]},'streaming':{'enabled':False},'display':{'streaming':False},
        'auth':{'adopt_external_logins':False},'telemetry':{'shared_metrics':{'enabled':False,'send':False}}}
    import yaml
    (hermes/'config.yaml').write_text(yaml.safe_dump(data,sort_keys=False))
    return workspace

def run(which):
    workspace=create();env=os.environ.copy();s=secrets()
    if which=='openclaw-provision-secret':
        # MSIX CLI does not forward piped stdin. Use a short-lived, explicitly restricted
        # transfer file for the app's identified Windows identity, then remove it.
        transfer=Path('C:/Users/Public')/('SHC-Key-Transfer-'+uuid.uuid4().hex)
        transfer.mkdir()
        user=os.environ['USERDOMAIN']+'\\'+os.environ['USERNAME']
        app_user=os.environ['USERDOMAIN']+'\\Z3-F9'
        tokenfile=transfer/'router-token.once'
        try:
            subprocess.run(['icacls',str(transfer),'/inheritance:r','/grant:r',user+':(OI)(CI)F',
                'SYSTEM:(OI)(CI)F',app_user+':(OI)(CI)RX'],check=True,capture_output=True)
            tokenfile.write_text(s['ROUTER_API_KEY'])
            provision=subprocess.run(['openclaw','secrets','store','set','SHC_ROUTER_API_KEY','--kind','secret',
                '--value-file',str(tokenfile),'--allow-host','127.0.0.1'],capture_output=True,
                text=True,encoding='utf-8',errors='replace',timeout=60)
        finally:
            tokenfile.unlink(missing_ok=True);transfer.rmdir()
        if provision.returncode:
            save('openclaw-secret-provisioning.json',{'exit_code':provision.returncode,'stdout':provision.stdout,'stderr':provision.stderr})
            raise RuntimeError('Native write-only secret provisioning failed; no plaintext workaround attempted.')
        print('Router key provisioned into the app native write-only store, bound to 127.0.0.1.');return
    if which=='openclaw':
        args=['openclaw','agent','--agent','shc-research','--model','shc-omniroute/shc-local',
            '--session-id',str(uuid.uuid4()),'--thinking','off','--timeout','180','--json',
            '--message','Read STATUS.txt with the read tool and return the marker in it. Do not use any other tool.']
    elif which=='hermes':
        env.update(HERMES_HOME=str(PRIVATE/'hermes-local'),OPENAI_API_KEY=s['ROUTER_API_KEY'],
            OPENAI_BASE_URL='http://127.0.0.1:20128/v1')
        args=['hermes','chat','--provider','custom','--base-url','http://127.0.0.1:20128/v1',
            '--model','shc-hermes','--oneshot','--quiet','--reasoning','none','--max-turns','2',
            '--run-budget','180','--in',str(workspace),'-q','Reply SHC_HERMES_LOCAL_OK only. Do not use tools.']
    else:raise ValueError('Choose openclaw, hermes, or openclaw-provision-secret.')
    proc=subprocess.run(args,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=240)
    # Test prompts and responses contain no research data. Never persist the process environment.
    save(which+'-runtime-test.json',{'exit_code':proc.returncode,'stdout':proc.stdout,'stderr':proc.stderr,
        'config_scope':'isolated SHC local profile; global settings preserved'})
    print(which,'exit',proc.returncode,proc.stdout[-1200:],proc.stderr[-1200:])

if __name__=='__main__':
    if len(sys.argv)>1:run(sys.argv[1])
    else:create();print('Isolated client configurations created.')
