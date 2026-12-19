"""Read A02 saved Fluent HDF5 state and report field ranges with solver-source hashes."""
import hashlib
import json
from pathlib import Path

import h5py
import numpy as np

here = Path(__file__).resolve().parent
case_dir = here.parent.parent/"MICROCAPSULE_REAL_ANSYS_SIMULATION/08_fluent_cases/CFD01_L1_A02"

def data_fields(path):
    fields = {}
    with h5py.File(path, "r") as db:
        def collect(name, obj):
            if isinstance(obj, h5py.Dataset) and any("/"+field+"/" in name for field in
                    ("SV_VOF","SV_U","SV_V","SV_P")):
                fields[name] = np.asarray(obj[:], dtype=float).ravel()
        db.visititems(collect)
    return fields

def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

data = case_dir/"final.dat.h5"
case = case_dir/"final.cas.h5"
fields = data_fields(data)
if not fields or not any("SV_VOF" in x for x in fields):
    raise ValueError("Saved native phase field is unavailable")
summary = {}
for path, f in fields.items():
    if not len(f) or not np.isfinite(f).all():
        raise ValueError("Nonfinite or empty saved field: " + path)
    summary[path] = dict(count=len(f), minimum=float(f.min()),maximum=float(f.max()))
result = dict(solver="Fluent 2026 R1 saved native CFD01_L1_A02",
              scope="Prescribed opening benchmark, independent HDF5 read; no field advance",
              native_files={p.name:{"bytes":p.stat().st_size,"sha256":sha(p)} for p in (case,data)},
              datasets=summary)
with (here/"FLUENT_NATIVE_CHECKPOINT_READBACK.json").open("x") as f:
    json.dump(result, f, indent=2)
print(json.dumps(result, indent=2))
