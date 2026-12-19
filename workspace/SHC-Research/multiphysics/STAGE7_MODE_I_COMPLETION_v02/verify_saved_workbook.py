"""Format the new workbook and independently check its saved scientific data."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
RUNTIME=Path('C:/Users/Admin/.cache/codex-runtimes/codex-primary-runtime/dependencies')
SKILL=Path('C:/Users/Admin/.codex/plugins/cache/openai-primary-runtime/spreadsheets/26.1205.12249/skills/spreadsheets/container_tools')
WORKBOOK=HERE/'G01_MATLAB_MECHANICAL_COMPARISON.xlsx'
PYTHON=RUNTIME/'python/python.exe'

def run(label,args):
    with (HERE/(label+'.log')).open('x',encoding='utf8') as output:
        result=subprocess.run([str(x) for x in args],cwd=HERE,stdout=output,stderr=subprocess.STDOUT,check=False)
    return {'check':label,'exit_code':result.returncode,'log':label+'.log'}

if __name__=='__main__':
    roles=['--print-output','Comparison','--print-input','Native states',
           '--print-support','MATLAB Python','--print-output','14 stages']
    formatter=run('WORKBOOK_FORMAT_AGENT_03',[PYTHON,HERE/'run_windows_sheet_formatter.py',WORKBOOK,'--middle',*roles])
    assert formatter['exit_code']==0,formatter
    titles=[]
    for name,end in [('Comparison','G'),('Native states','K'),('MATLAB Python','G'),('14 stages','D')]:
        titles.extend(['--title',f'{name}!B2:{end}2','--gutter',f'{name}!A'])
    commands=[
      ('WORKBOOK_STYLE_AGENT',[PYTHON,SKILL/'check_style.py',WORKBOOK,'--middle',*roles,*titles,
        '--result-body','Comparison!C9:F13','--center-value','Comparison!C5',
        '--neutral-header','Comparison!B8:G8','--neutral-header','Native states!B5:K5',
        '--neutral-header','MATLAB Python!B5:G5','--neutral-header','14 stages!B5:D5']),
      ('WORKBOOK_FORMULAS_AGENT',[PYTHON,SKILL/'check_formulas.py',WORKBOOK,
        '--direct-link','Comparison!C11:D13']),
      ('WORKBOOK_SOURCES_AGENT',[sys.executable,'-B',HERE/'check_workbook_sources.py']),
      ('WORKBOOK_XML_ORDER_AGENT',[PYTHON,SKILL/'check_worksheet_order.py',WORKBOOK]),
    ]
    with ThreadPoolExecutor(max_workers=4) as pool:
        checks=list(pool.map(lambda pair:run(*pair),commands))
    with WORKBOOK.open('rb') as f:hash_value=hashlib.file_digest(f,'sha256').hexdigest()
    result={'status':'PASS' if all(x['exit_code']==0 for x in checks) else 'STOPPED_FOR_REVIEW',
            'formatter':formatter,'checks':checks,'workbook_sha256':hash_value,
            'native_Excel_application_used':False,
            'formatter_compatibility':'Process-only Windows writable-flag check for missing os.fchmod; bundled helper unchanged.',
            'print_name_canonicalization':'A second unmodified formatter pass stabilizes the helper generated Print_Area/Print_Titles ordering.'}
    with (HERE/'WORKBOOK_SAVED_CHECKS.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2))
    if result['status']!='PASS':sys.exit(1)
