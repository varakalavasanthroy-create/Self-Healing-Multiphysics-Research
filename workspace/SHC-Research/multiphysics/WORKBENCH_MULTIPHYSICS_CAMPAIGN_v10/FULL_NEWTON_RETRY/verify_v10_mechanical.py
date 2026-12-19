
"""Verify the exact generated solver deck before the actual V10 Mechanical dispatch."""
import importlib.util
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
V08=HERE.parent.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08")
spec=importlib.util.spec_from_file_location("v08_deck_check",V08/"verify_mechanical_v08_deck.py")
old=importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
preview=HERE/"MECHANICAL_V10_PREVIEW.dat"
data=preview.read_bytes()
try:
    config=json.loads((HERE/"MECHANICAL_GUI_CONFIGURATION.json").read_text())
except json.JSONDecodeError:
    metadata_status="Partial IronPython JSON receipt. Native preview independently verified."
else:
    assert old.sha(data)==config["native_preview_sha256"]
    metadata_status="Native preview SHA-256 matched Mechanical export receipt."
normalized=old.lines(data)
archived=old.lines(old.SOURCE.read_bytes())
n,e=old.mechanical_blocks(normalized)
n0,e0=old.original_model(archived)
assert n.keys()==n0.keys()-{155242} and len(n)==155241 and e==e0 and len(e)==105591
assert max(abs(a-b) for k in n for a,b in zip(n[k],n0[k]))<2e-13
assert any(unit in normalized for unit in ("/UNITS,SI","/UNITS,MKS"))
assert not any(x.startswith(("CE,","CP,","CERIG,","F,","SF,","SFE,","IC,")) for x in normalized)
for mat,E,nu in [(1,3.4e9,0.35),(2,2.386e9,0.37)]:
    assert any(x.split(",")[:3]==["MP","EX",str(mat)] and float(x.split(",")[3])==E for x in normalized)
    assert any(x.split(",")[:3]==["MP","NUXY",str(mat)] and float(x.split(",")[3])==nu for x in normalized)
solves=[i for i,l in enumerate(normalized) if l=="SOLVE"]
assert len(solves)==2
first=normalized[:solves[0]]
second=normalized[solves[0]+1:solves[1]]
post=normalized[solves[1]+1:]
assert "TB,FLUID,3,1,82,PVDATA" in first
assert "R,3,101325" in first and "REAL,3" in first
assert first.count("ESURF,155242")==1 and any(l.startswith("*IF,V08FLUID,NE,3702") for l in first)
assert "NROPT,FULL" in first and "NSUBST,1,1,1" in first and "NSUBST,4,4,4" in second
assert any(x.startswith("*GET,V09P,NODE,155242,HDSP") for x in post)
assert all(any(x.startswith("ETABLE,"+name+",NMISC,"+index) for x in post)
           for name,index in [("V09VOL","3"),("V09MASS","4"),("V09ORIG","6")])
def supports(lines):
    return {tuple(line.split(",")[1:3]):float(line.split(",")[3]) for line in lines if line.startswith("D,")}
prior=supports(archived)
s1,s2=supports(first),supports(second)
assert s1.keys()==s2.keys()==prior.keys() and len(s1)==20586
assert all(val==0 for val in s1.values())
assert all(s2[k]==5*val for k,val in prior.items())
assert len([line for line in first if line.startswith("TBPT,,")])==82
receipt={"status":"PASS","deck":preview.name,"mechanical_deck_sha256":old.sha(data),
         "solid_topology":"IDENTICAL","pressure_volumes_points":82,"HSFLD242_expected":3702,
         "solver_load_steps":2,"zero_reference_supports":len(s1),"loaded_supports":len(s2),
         "postprocessing_extracts_native_HDSP":True,"gui_metadata_status":metadata_status}
with (HERE/"MECHANICAL_V10_PRE_SOLVE_RECEIPT.json").open("x",encoding="utf-8") as f:
    json.dump(receipt,f,indent=2)
print(json.dumps(receipt,indent=2))
