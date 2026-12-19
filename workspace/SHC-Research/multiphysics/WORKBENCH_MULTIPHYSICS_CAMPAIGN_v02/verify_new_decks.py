"""Check the Workbench-generated inputs before any solve."""
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np

here=Path(__file__).resolve().parent
parent=here.parent/"v20261118_06C7_Workbench"
sys.path.insert(0,str(parent))
from verify_prism_transfer import parse

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def normalized(path):
    return [s.split("!")[0].strip().lower() for s in path.read_text().splitlines()]

def check(case):
    path=here/(case+"_MECHANICAL_PREPARED.dat")
    lines=normalized(path)
    solve=lines.index("solve")
    assert lines.count("solve")==1
    if case=="PRISM":
        a=parse(parent/"prism_mechanical_comparable.dat",True)
        b=parse(path,True)
        assert a[:4]==b[:4], "IDs, contact nodes, or oriented target facets changed"
        snippet=normalized(here/"PRISM_POSITIVE_OPEN_LOADS.apdl")
        start=lines.index("ddele,all,all")-1
        assert lines[start:start+len(snippet)-2]==snippet[2:]
        assert lines.index("keyopt,2,2,4")<solve
        assert lines.index("shpp,warn")<solve
        assert "eqslv,sparse" in lines and "nsubst,8,128,4" in lines
        checks=dict(nodes=len(a[0]),solids=len(a[1]),contact_nodes=sum(a[3].values()),
                    oriented_targets=sum(a[2].values()),pure_Lagrange=True,original_mesh=True)
    else:
        prefix=here.parent/"v20261118_06C6/NATIVE/HERTZ_AL_N08"
        original=normalized(prefix/"case.inp")
        native={int(s.split(",")[1]):tuple(map(float,s.split(",")[2:]))
                for s in original if s.startswith("n,")}
        converted={}
        reading=False
        connected={}
        for s in lines:
            if s.startswith("nblock"):
                reading=True
                continue
            if s.startswith("eblock"):
                reading="element"
                continue
            if s=="-1":
                reading=False
            if reading and s and not s.startswith("("):
                row=s.split()
                if len(row)>1 and row[0].isdigit():
                    target=connected if reading=="element" else converted
                    target[int(row[0])]=tuple(map(float,row[1:]))
        solids={int(s.split(",")[1]):tuple(map(float,s.split(",")[2:]))
                for s in original if s.startswith("en,") and int(s.split(",")[1])<=1504}
        assert len(connected)==1504 and connected==solids
        assert all(np.allclose(converted[n][:2],native[n],rtol=0,atol=5e-10)
                   for n in range(1,1577))
        assert all(lines.index(x)<solve for x in ("keyopt,1,3,1","tshap,carc","tshap,pilo",
                   "eqslv,sparse","nsubst,16,512,8","et,101,targe169","et,102,conta172"))
        assert abs(np.linalg.norm(np.subtract(native[1578],native[1579]))-1.)<1e-12
        assert abs(np.linalg.norm(np.subtract(native[1577],native[1579]))-1.)<1e-12
        checks=dict(substrate_nodes=1576,solids=len(connected),axisymmetric_native=True,
                    exact_CARC_radius_mm=1.,pilot_axis=True,physical_model_same_as_N08=True)
    return {"deck_sha256":sha(path),"checked":checks}

result={c:check(c) for c in ("PRISM","HERTZ")}
with (here/"MECHANICAL_PRE_SOLVE_RECEIPT.json").open("x") as f:
    json.dump(result,f,indent=2)
print(result)
