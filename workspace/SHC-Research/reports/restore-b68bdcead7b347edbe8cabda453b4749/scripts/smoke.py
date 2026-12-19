import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from shc.core import ElasticCase,output_dir,register,resources,validate_displacement,save_json
from shc.adapters import mapdl_bar,dpf_probe

case=ElasticCase.model_validate_json((ROOT/'cases/elastic-test.json').read_text())
out=output_dir(register(case)); save_json(out/'input.json',case.model_dump())
try:
    resources(out); value=mapdl_bar(case,out); validate_displacement(value,case)
    fields=dpf_probe(out/'elastic.rst')
    result={'status':'WORKING','scope':'Synthetic MAPDL elastic bar and DPF extraction only','path':str(out),'displacement_mm':value,'analytical_mm':case.expected(),'dpf':fields}
except Exception as exc:
    result={'status':'BLOCKED','error_type':type(exc).__name__,'error':str(exc)[:2500],'path':str(out)}
save_json(out/'smoke.json',result); save_json(ROOT/'reports/solver-smoke.json',result)
print(json.dumps(result))
