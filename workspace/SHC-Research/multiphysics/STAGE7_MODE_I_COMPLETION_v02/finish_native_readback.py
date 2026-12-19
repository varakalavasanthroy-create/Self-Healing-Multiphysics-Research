"""One-shot local postprocessor. It cannot start any engineering solve."""
import json
from pathlib import Path
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
WORK=Path('D:/SHC-Research-Backups/STAGE7_MODE_I_COMPLETION_v02/G01_COMPOSITE64')
LOG=WORK/'WORKBENCH_G01_COHESIVE_DISPATCH.log'
ARCHIVE=WORK/'G01_Composite64_Equilibrium.wbpz'
deadline=time.monotonic()+3*3600
receipt={'role':'one-shot postprocessing only','solver_dispatch_available':False,'steps':[]}
try:
    while True:
        text=LOG.read_text(errors='replace') if LOG.exists() else ''
        if 'Traceback' in text:
            raise RuntimeError('Workbench dispatcher failure. Preserve native state for review.')
        if 'Native solved project saved and archive written.' in text and ARCHIVE.is_file():break
        if time.monotonic()>deadline:raise TimeoutError('Native solve/archive not complete within bounded observation window.')
        time.sleep(60)
    # Independent readers bind the actual successful native input and result.
    for script in ['read_composite64_native.py','certify_whole_face_vector_gap.py','assemble_stage7_evidence.py']:
        started=time.time()
        with (HERE/(script+'.log')).open('x',encoding='utf8') as output:
            result=subprocess.run([sys.executable,'-B',str(HERE/script)],cwd=HERE,
                                  stdout=output,stderr=subprocess.STDOUT,check=False)
        receipt['steps'].append({'script':script,'exit_code':result.returncode,'elapsed_s':time.time()-started})
        if result.returncode:raise RuntimeError('Postprocessor stopped: '+script)
    receipt['status']='NATIVE_READBACK_AND_ASSEMBLY_COMPLETE'
except Exception as e:
    receipt['status']='STOPPED_FOR_REVIEW';receipt['reason']=repr(e)
finally:
    with (HERE/'POSTPROCESSING_COMPLETION.json').open('x',encoding='utf8') as output:
        json.dump(receipt,output,indent=2)
    print(json.dumps(receipt,indent=2),flush=True)
if receipt['status']!='NATIVE_READBACK_AND_ASSEMBLY_COMPLETE':sys.exit(1)
