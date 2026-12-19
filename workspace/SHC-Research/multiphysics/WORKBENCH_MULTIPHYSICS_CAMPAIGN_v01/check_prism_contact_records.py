"""Inspect independently accessible result types without assigning unverified slots."""
import json
from pathlib import Path

from ansys.mapdl import reader

here = Path(__file__).resolve().parent
sources = {
    "Mechanical":here.parent/"v20261118_06C7_Workbench/Stage6_Mechanical_files/dp0/SYS-3/MECH/file.rst",
    "Stage6C6":here.parent/"v20261118_06C6/NATIVE/PRISM_H3_OPEN/case.rst",
}
report = {}
for name,path in sources.items():
    result = reader.read_binary(path)
    lines = report[name] = {}
    for kind in ("ECT","EMN","EMS","ENF"):
        try:
            element, val, nodes = result.element_solution_data(result.nsets-1,kind)
            minimum_id = 20089 if name=="Mechanical" else 15877
            active = [(int(e),v.tolist(),n.tolist()) for e,v,n in zip(element,val,nodes)
                      if e>=minimum_id and v is not None and len(n)==1]
            lines[kind] = dict(contact_records=len(active),examples=active[:3])
        except ValueError as exc:
            lines[kind] = dict(error=str(exc))
with (here/"PRISM_NATIVE_CONTACT_RECORD_DIAGNOSTIC.json").open("x") as f:
    json.dump(report,f,indent=2)
print(json.dumps(report,indent=2))
