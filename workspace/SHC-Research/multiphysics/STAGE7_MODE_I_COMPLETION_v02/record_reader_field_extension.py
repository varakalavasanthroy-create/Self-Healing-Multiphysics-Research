"""Record the reviewed coordinate-only extension before native result reading."""
import ast
import hashlib
import json
from pathlib import Path
here=Path(__file__).resolve().parent
old=json.loads((here/'COMPOSITE64_READER_DERIVATION.json').read_text(encoding='utf8'))
files=['read_composite64_native.py','assemble_stage7_evidence.py','write_stage7_report.py',
       'finish_delivery.py','package_stage7.py','verify_evidence_package.py']
hashes={}
for name in files:
    p=here/name;ast.parse(p.read_text(encoding='utf8'),filename=name)
    with p.open('rb') as f:hashes[name]=hashlib.file_digest(f,'sha256').hexdigest()
receipt={'status':'PASS_CURRENT_WORKER_SYNTAX','original_derived_reader_sha256':old['derived_sha256'],
         'current_worker_sha256':hashes,
         'reader_extension':'Append actual reference and deformed midplane Gauss coordinates to terminal CSV only.',
         'scientific_acceptance_criteria_changed':False,'native_input_or_results_changed':False,
         'native_solver_dispatched':False}
with (here/'COMPOSITE64_READER_FIELD_EXTENSION.json').open('x',encoding='utf8') as f:json.dump(receipt,f,indent=2)
print(json.dumps(receipt,indent=2))
