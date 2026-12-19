"""Create a bounded local evidence ZIP after actual result assembly."""
import hashlib
import json
import os
from pathlib import Path
import zipfile
from verify_evidence_package import verify

HERE=Path(__file__).resolve().parent
def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

if __name__=='__main__':
    required=['STAGE7_ADMISSION.json','NATIVE_EXECUTION_MANIFEST.json','NATIVE_INTEGRATION_COMPARISON.csv',
              'G01_MATLAB_MECHANICAL_COMPARISON.xlsx','PRESERVED_240_CASE_REGISTRY.csv','EXECUTION_AND_FINDINGS.md']
    assert all((HERE/p).is_file() for p in required)
    target=HERE/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip'
    assert not target.exists()
    utilization={
      'actual_MCP_calls':{
        'MATLAB':'matlab/MATLAB_COMPOSITE_TRACE_MCP_02.json',
        'Mechanical_installation_and_detached_status_only':'tool_use/MECHANICAL_MCP_READ_ONLY_STATUS.json',
        'shc_evidence':'tool_use/SHC_EVIDENCE_MCP_READ.json',
        'shc_local_scientific_agents':'tool_use/SHC_LOCAL_SCIENTIFIC_AGENTS_MCP_READ.json',
        'Headroom_statistics_only':'tool_use/COORDINATOR_TOOL_OBSERVATIONS.json'},
      'actual_native_execution':'Workbench journals, Mechanical Solution.Solve(True), supporting APDL command objects',
      'mechanical_MCP_model_backend':'NOT_CONNECTED',
      'Fluent_execution_this_increment':False,
      'scientific_database_MCP_mutation_requested':False,
      'Prefect_heavy_worker_dispatch':'DISABLED_AUTHENTICATION_UNQUALIFIED',
      'external_plugins_invoked_this_increment':[],
      'token_tools':{'RTK':'tool_use/RTK_EXECUTION.json',
                    'detached_token_optimizer':'tool_use/TOKEN_OPTIMIZER_EXECUTION.json',
                    'Axiom_immutable_graph_read':'tool_use/AXIOM_READ_ONLY_REVERIFICATION.json'},
      'reviewed_procedures':'tool_use/REVIEWED_PROCEDURE_READBACK.json',
      'spreadsheet_skill':'All required scientific creation guides read; actual artifact-tool workbook and saved checks completed.',
      'all_discovered_tools_used_claim':False,
      'account_usage_limit_increased_claim':False,
      'security_settings_or_credentials_changed':False,
      'actual_Windows_GUI_reopen':'GUI_REOPEN_READBACK.json',
      'corrected_latest_completion':'CORRECTED_ANALYSIS_COMPLETION.json',
    }
    for p in utilization['actual_MCP_calls'].values():assert (HERE/p).is_file()
    with (HERE/'MCP_PLUGIN_SKILL_UTILIZATION.json').open('x',encoding='utf8') as f:json.dump(utilization,f,indent=2)
    files=[]
    for directory,dirs,names in os.walk(HERE,topdown=True,followlinks=False):
        dirs[:]=[d for d in dirs if d not in ('node_modules','__pycache__','.git','workbook_previews')]
        for name in names:
            p=Path(directory)/name
            if p.suffix.lower() not in ('.py','.m','.mjs','.json','.csv','.md','.png','.xlsx','.log','.txt'):continue
            if p.suffix.lower()=='.xlsx' and p!=HERE/'G01_MATLAB_MECHANICAL_COMPARISON.xlsx':continue
            if name in ('SHA256_MANIFEST.json','PACKAGE_VERIFICATION.json','PACKAGE_AND_VERIFY.log','DELIVERY_COMPLETION.json'):continue
            if '_WATCHER.' in name:continue
            assert p.stat().st_size<100*2**20, f'Unnecessary large package input: {p}'
            files.append({'path':p.relative_to(HERE).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)})
    manifest={'scope':'Portable evidence, workers and source manifests. Large native files remain indexed on D:.',
              'credentials_included':False,'files':sorted(files,key=lambda x:x['path'])}
    with (HERE/'SHA256_MANIFEST.json').open('x',encoding='utf8') as f:json.dump(manifest,f,indent=2)
    with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for row in manifest['files']:z.write(HERE/row['path'],row['path'])
        z.write(HERE/'SHA256_MANIFEST.json','SHA256_MANIFEST.json')
    result=verify(target)
    with (HERE/'PACKAGE_VERIFICATION.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2))
