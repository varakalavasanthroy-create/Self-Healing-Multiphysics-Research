"""One-shot evidence delivery after the separate native reader completes.

No engineering solver, schedule, service or global setting can be launched here.
Any failed check stops the chain and retains its actual output.
"""
import json
from pathlib import Path
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
RUNTIME=Path('C:/Users/Admin/.cache/codex-runtimes/codex-primary-runtime/dependencies')
SKILL=Path('C:/Users/Admin/.codex/plugins/cache/openai-primary-runtime/spreadsheets/26.1201.11735/skills/spreadsheets/container_tools')
receipt={'engineering_solver_dispatch_available':False,'steps':[]}
def run(name,args):
    start=time.time()
    with (HERE/(name+'.log')).open('x',encoding='utf8') as output:
        result=subprocess.run([str(x) for x in args],cwd=HERE,stdout=output,stderr=subprocess.STDOUT,check=False)
    receipt['steps'].append({'step':name,'exit_code':result.returncode,'elapsed_s':time.time()-start})
    if result.returncode:raise RuntimeError(name+' failed. Retain output for review.')

try:
    deadline=time.monotonic()+3*3600
    state=HERE/'POSTPROCESSING_COMPLETION.json'
    while not state.exists():
        if time.monotonic()>deadline:raise TimeoutError('Bounded wait for native postprocessor expired.')
        time.sleep(60)
    previous=json.loads(state.read_text(encoding='utf8'))
    assert previous['status']=='NATIVE_READBACK_AND_ASSEMBLY_COMPLETE',previous
    run('WRITE_ACTUAL_REPORT',[sys.executable,'-B',HERE/'write_stage7_report.py'])
    run('BUILD_WORKBOOK',[RUNTIME/'node/bin/node.exe',HERE/'build_comparison_workbook.mjs'])
    workbook=HERE/'G01_MATLAB_MECHANICAL_COMPARISON.xlsx'
    roles=['--print-output','Comparison','--print-input','Native states',
           '--print-support','MATLAB Python','--print-output','14 stages']
    run('FORMAT_SAVED_WORKBOOK',[RUNTIME/'python/python.exe',SKILL/'set_default_font.py',workbook,'--middle',*roles])
    titles=[]
    for name,end in [('Comparison','G'),('Native states','K'),('MATLAB Python','G'),('14 stages','D')]:
        titles.extend(['--title',f'{name}!B2:{end}2','--gutter',f'{name}!A'])
    run('CHECK_SAVED_WORKBOOK_STYLE',[RUNTIME/'python/python.exe',SKILL/'check_style.py',workbook,
        '--middle',*roles,*titles,'--result-body','Comparison!C9:F13'])
    run('CHECK_SAVED_WORKBOOK_FORMULAS',[RUNTIME/'python/python.exe',SKILL/'check_formulas.py',workbook])
    run('PACKAGE_AND_VERIFY',[sys.executable,'-B',HERE/'package_stage7.py'])
    receipt['status']='DELIVERY_COMPLETE'
except Exception as e:
    receipt['status']='STOPPED_FOR_REVIEW';receipt['reason']=repr(e)
finally:
    with (HERE/'DELIVERY_COMPLETION.json').open('x',encoding='utf8') as output:
        json.dump(receipt,output,indent=2)
    print(json.dumps(receipt,indent=2),flush=True)
if receipt['status']!='DELIVERY_COMPLETE':sys.exit(1)
