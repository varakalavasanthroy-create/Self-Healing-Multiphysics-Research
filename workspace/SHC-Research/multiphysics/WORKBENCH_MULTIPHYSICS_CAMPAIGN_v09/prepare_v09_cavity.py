
"""Pin the archived linear native structural compliance inputs for MATLAB."""
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np

here=Path(__file__).resolve().parent
base=here.parent
v08=base/"WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08"
native=base/"v20261115_02"
spec=importlib.util.spec_from_file_location("archived_l2",v08/"g01_l2_local_fracture.py")
import sys
sys.path.insert(0,str(v08))
worker=importlib.util.module_from_spec(spec)
spec.loader.exec_module(worker)
mesh=native/"meshes/L0/mesh.npz"
source=worker.file_record(mesh)
with np.load(mesh) as data, np.load(native/"condensed_results/L0_A01/solution.npz") as saved:
    volume=float(data["volume_core"])
    b=data["cavity_b"]
    d,dr,_,_,_,_=worker.read_basis(0,"displacement",source["sha256"],len(b),saved)
    p,pr,_,_,p0,_=worker.read_basis(0,"pressure",source["sha256"],len(b),saved)
    a=float(np.sum(b*d)/volume)
    c=float(np.sum(b*p)/(volume*p0))
    assert a>0 and c>0
result={"source_records":[source,*dr.values(),*pr.values()],
        "volume_m3":volume,"reference_uy_separation_m":1e-8,
        "free_volume_increment_over_V0_at_ref_load":a,
        "structure_volume_compliance_over_V0_per_Pa":c,
        "bulk_modulus_Pa":1.5e9,
        "case":"G01_C01_M1",
        "model_scope":"Original unpropagated L0 fixed-crack mesh and native solid displacement and cavity-pressure basis. Phase fractions, pressure and thermal assumptions are sensitivity parameters."}
with (here/"CAVITY_INPUTS.json").open("x",encoding="utf-8") as out:
    json.dump(result,out,indent=2)
print(json.dumps({k:v for k,v in result.items() if k!="source_records"},indent=2))
