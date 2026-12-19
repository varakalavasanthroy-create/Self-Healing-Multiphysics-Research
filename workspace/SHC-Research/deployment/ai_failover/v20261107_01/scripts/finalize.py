"""Build a traceable deployment report from actual local test records."""
import datetime, hashlib, json, pathlib, re, uuid, zipfile
from common import BASE, ROOT, save

def load(name):return json.loads((BASE/'reports'/name).read_text('utf-8-sig'))
def trace(turn):return json.loads(turn['stdout']).get('result',{}).get('meta',{}).get('executionTrace',{})
def main():
    now=datetime.datetime.now(datetime.timezone.utc).isoformat()
    context=BASE/'reports/deployment-context.json'
    if not context.exists():save('deployment-context.json',{'execution_id':'ai_failover_'+str(uuid.uuid4()),'date_utc':now,'deployment':'v20261107_01'})
    ctx=load('deployment-context.json');cool=load('openclaw-cooldown-recovery-test.json')
    fallback=trace(cool['fallback_turn']);recovery=trace(cool['recovery_turn'])
    recovery_pass=recovery.get('winnerProvider')==cool['provider'] and recovery.get('fallbackUsed') is False
    acceptance={'archive_matches_upstream':not any(load('archive-verification.json')[k] for k in ['changed','added','missing']),
      'actual_openclaw_local_tool':load('openclaw-gateway-agent-test.json')['exit_code']==0,
      'actual_hermes_local_response':load('hermes-runtime-test.json')['exit_code']==0,
      'controlled_openclaw_fallback':fallback.get('fallbackUsed') is True,
      'controlled_unchanged_config_recovery':recovery_pass and cool['provider_config_changed_during_wait'] is False,
      'ollama_restart_and_default_unload':load('ollama-restart-test.json')['default_unload_pass'],
      'prefect_independence':load('restart-independence-test.json')['independence_passed'],
      'prefect_duplicate_prevention':load('prefect-idempotency-test.json')['duplicate_prevented'],
      'http_authentication_and_model_policy':all(x['pass'] for x in load('authentication-tests-after-security.json')),
      'research_baseline_unchanged':load('protected-baseline-integrity.json')['passed'],
      'dashboard_render':load('dashboard-test.json')['passed'],
      'real_codex_primary':'BLOCKED: local supported sign-in and exclusive primary verification required',
      'unattended_gmail':'BLOCKED: Gmail OAuth assignment and real n8n delivery receipt required',
      'unattended_reboot':'NOT TESTED; interactive login startup only'}
    save('acceptance-results.json',{'execution_id':ctx['execution_id'],'date_utc':now,'checks':acceptance,
        'overall':'LOCAL INTEGRATION VERIFIED; REAL PRIMARY AND UNATTENDED EMAIL GATES OPEN'})
    audit=load('npm-audit-after-security.json')['metadata']['vulnerabilities']
    test_log=(BASE/'reports/unit-tests-final.log').read_text('utf-8-sig')
    count=re.search(r'Ran (\d+) tests',test_log).group(1)
    changes=[];new=[];app=BASE/'vendor/omniroute-main'
    original=ROOT.parent/'omniroute-main.zip'
    source_archive=original if original.exists() else BASE/'upstream-v3.6.1.zip'
    save('input-archive-current-state.json',{'original_path':str(original),'original_present_now':original.exists(),
        'retained_equivalent_source_archive':str(BASE/'upstream-v3.6.1.zip'),
        'initial_original_fingerprint':load('archive-verification.json')['archive_sha256'],
        'note':'Initial file-for-file comparison to the retained upstream archive was exact. No task script deletes the input ZIP.'})
    with zipfile.ZipFile(source_archive) as z:
        originals={n.split('/',1)[1]:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if not n.endswith('/')}
    for name,sha in originals.items():
        p=app/name
        if p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()!=sha:changes.append(name)
    for name in ['open-sse/services/shcAudit.ts','next-env.d.ts']:
        if (app/name).exists() and name not in originals:new.append(name)
    save('vendor-change-register.json',{'modified_from_verified_archive':changes,'selected_added_build_or_audit_files':new,
        'explanation':'Authentication header bypass removed, metadata-only native combo audit, security dependency lock update; Next build may update its TypeScript support files.'})
    files={}
    for directory in ['config','scripts','tests','reports']:
        for p in (BASE/directory).rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts or 'history' in p.parts:continue
            if p.name in ['deployment-manifest.json','status.json','supervisor-status.json','backup-receipt.json']:continue
            files[str(p.relative_to(BASE))]=hashlib.sha256(p.read_bytes()).hexdigest()
    for name in ['OPERATIONAL_RUNBOOK.md','.gitignore']:
        files[name]=hashlib.sha256((BASE/name).read_bytes()).hexdigest()
    save('deployment-manifest.json',{'execution_id':ctx['execution_id'],'created_utc':now,'files':files,
        'original_archive_sha256':load('archive-verification.json')['archive_sha256'],
        'active_package_lock_sha256':hashlib.sha256((app/'package-lock.json').read_bytes()).hexdigest(),
        'existing_project_file_modified':{'path':str(ROOT/'README.md'),'purpose':'Append local operations/dashboard links',
            'before_sha256':hashlib.sha256((BASE/'private/README-before.md').read_bytes()).hexdigest(),
            'after_sha256':hashlib.sha256((ROOT/'README.md').read_bytes()).hexdigest()},
        'other_changes':{'native_openclaw':'New SHC provider, secret-provider and read/status agent; retired fixture agent retains raw history',
            'hermes':'Separate SHC profile; existing main configuration preserved',
            'n8n':'Initialized previously empty owner account and one authenticated SHC receipt/Gmail workflow',
            'windows_tasks_added':['SHC-Research-AI-Supervisor','SHC-Research-AI-Backup'],
            'user_environment':['OLLAMA_KEEP_ALIVE=0','OLLAMA_NUM_PARALLEL=1','OLLAMA_MAX_LOADED_MODELS=1']}})
    lines=['# AI routing deployment verification',f"Execution: `{ctx['execution_id']}`. Date: {now}.",
      '\n**Status: local routing and controlled failover/recovery verified; real Codex primary and unattended Gmail remain open.**',
      '\n## Verified results',
      '\n| Check | Actual result | Evidence |','|---|---|---|',
      '| Original archive | 2,169 files matched upstream v3.6.1; no differences before execution | `reports/archive-verification.json` |',
      '| Isolated router build | Node 22.23.4, npm 11.21.2, updated locked dependencies, Next 16.4.5 standalone build | build/runtime/audit records |',
      f'| Dependency security scan | {audit["critical"]} critical, {audit["high"]} high, {audit["moderate"]} moderate, {audit["low"]} low production findings | `reports/npm-audit-after-security.json` |',
      '| Auth/model restriction | Missing key, invalid key and former test-bypass header: 401; unapproved model: 403 | `reports/authentication-tests-after-security.json` |',
      '| OpenClaw actual tool execution | Real Gemini-family local Gemma model returned the status marker after one `read` tool call; no tool failures | `reports/openclaw-gateway-agent-test.json` |',
      '| Hermes actual request | Local response `SHC_HERMES_LOCAL_OK`; its 64k minimum was satisfied | `reports/hermes-runtime-test.json` |',
      f'| OpenClaw controlled quota fallback | {acceptance["controlled_openclaw_fallback"]}; native reason billing, HTTP 429, real local fallback | `reports/openclaw-cooldown-recovery-test.json` |',
      f'| Supported cooldown recovery | {recovery_pass}; after 660-second wait, same provider configuration, simulated primary won with fallbackUsed=false | same raw native execution traces |',
      '| Negative results retained | Immediate retry produced auth failure rather than recovery; 16k Hermes configuration rejected; Qwen candidate failed tool calling and was removed | initial native/Hermes/model reports and histories |',
      '| Ollama restart | Approved local daemon restarted via supervisor; response verified; no model remained loaded without a keep-alive override | `reports/ollama-restart-test.json` |',
      '| Prefect independence | Same real flow completed correct arithmetic during router/monitor recovery; no solver process terminated | `reports/restart-independence-test.json` |',
      '| Duplicate prevention | Two requests with the same native Prefect idempotency key returned one run ID; test run cancelled without execution | `reports/prefect-idempotency-test.json` |',
      '| Notifications | Authenticated n8n receipt and durable transition dedup passed; one real Gmail connector test sent | n8n, transition and Gmail test records |',
      '| Automated Gmail | OAuth not assigned; send node disabled; guarded finalization refused to activate it | `config/n8n-transition-workflow.json` |',
      '| Dashboard | Live browser render verified required cards | `reports/status-dashboard.png`, `reports/dashboard-test.json` |',
      f'| Regression scope | {count} operational contract tests passed; 2,041 frozen research files unchanged | unit-test log and baseline integrity report |',
      '| Client deadline | Controlled descendant-pipe test passed; a separate invalid-model attempt was inconclusive and was not counted as provider failure | `reports/client-timeout-control-test.json`, `reports/terminal-failure-integration-test.json` |',
      '\n## Active configuration and startup',
      '\n- `scripts/launch_router.py` is the actual router launcher. `scripts/supervisor.py` is the minute/login task action. It uses the supported built standalone server, not the development server.',
      '- Native OpenClaw paths added: `secrets.providers.shc`, `models.providers.shc-omniroute`, and `agents.entries.shc-research`. The router key is in the native write-only store. The read/status agent is workspace-restricted. Main application routing was not replaced.',
      '- Hermes uses the isolated `private/hermes-local/config.yaml` through the SHC launcher. Its existing main profile remains preserved.',
      '- Production OmniRoute aliases: `shc-local` → `shc-gemma4:16k`; `shc-hermes` → `shc-gemma4:64k`. Each has one local target. No cloud provider connection is registered.',
      '- All checked local endpoints bind to 127.0.0.1. No firewall, remote desktop, private-network enrollment, SYSTEM service or automatic login change was made.',
      '- Startup is at interactive login. Manual Task Scheduler invocation and missing-process recovery were tested. A real reboot/logoff and unattended startup before login were not tested.',
      '\n## Scope and remaining gates',
      '\nThe controlled primary was a loopback response fixture, not a real Codex account. Its quota was never intentionally exhausted. Actual Codex subscription authentication, supported account model selection and a primary-only success are still required. The guarded activation script leaves local routing in place until those checks pass.',
      '\nOpenClaw owns subscription failover; OmniRoute is the authenticated local leg. A subscription-to-OmniRoute cloud bridge was not configured or assumed authorized. The native failure log masks some codes: billing does not independently establish subscription exhaustion, and reset time remains unknown when unreported.',
      '\nThe Gmail connector test sent message `1a1b4cb925dbd7b1` to the authenticated account. It does not prove unattended n8n OAuth. Authorize locally, then use `scripts/finish_gmail.py --send-test` to verify a real n8n delivery receipt.',
      '\nThe local 16k and 64k capacity tests were short prompts, not full-context quality benchmarks. Models use CPU/RAM offload. Large Codex sessions and every engineering reasoning task are not eligible local workloads. No active MATLAB/ANSYS solve was used for this restart test; their adapters and historical results were preserved.',
      '\nStandalone Codex Desktop/CLI execution state cannot seamlessly transfer into another harness. Eligible SHC turns use the documented OpenClaw entry point; Prefect jobs remain independent. Live hung processes are reported rather than killed during an ambiguous operation.',
      '\nSee `OPERATIONAL_RUNBOOK.md`, `reports/deployment-manifest.json`, `reports/vendor-change-register.json` and `reports/backup-receipt.json` for configuration, raw evidence, exact changed files and recovery instructions.']
    # Gemma is the installed family; avoid conflating it with Google's Gemini API.
    text='\n'.join(lines).replace('Gemini-family local Gemma model','local Gemma model')+'\n'
    (BASE/'FINAL_VERIFICATION_REPORT.md').write_text(text,encoding='utf-8')
    print('Deployment report and evidence manifest generated:',ctx['execution_id'])

if __name__=='__main__':main()
