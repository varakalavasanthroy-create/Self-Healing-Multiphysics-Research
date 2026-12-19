
"""Compare the generated Mechanical deck against the historical coupled model before solving."""
import argparse
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
V04 = HERE.parent / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04"
SOURCE = V04 / "coupled_g01_mode_i.inp"
SOURCE_HASH = "ad94c3681a3ecb12abfbd685db77f0c6333fdadbf6cbf3fd58e9f275da555193"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def lines(data):
    return [line.split("!", 1)[0].strip().upper() for line in data.decode("utf-8-sig").splitlines()]

def original_model(raw):
    nodes, solids = {}, {}
    material = 1
    for line in raw:
        args = line.split(",")
        if args[0] == "N":
            nodes[int(args[1])] = tuple(map(float, args[2:5]))
        elif args[0] == "MAT":
            material = int(args[1])
        elif args[0] == "EN":
            el = int(args[1])
            solids[el] = (material,) + tuple(map(int, args[2:]))
        elif args[0] == "EMORE":
            solids[el] += tuple(map(int, args[1:]))
    return nodes, solids

def mechanical_blocks(raw):
    nodes, solids = {}, {}
    material = 0
    i = 0
    while i < len(raw):
        line = raw[i]
        if line.startswith("MAT,") and "$" in line:
            material = int(line.split("$", 1)[0].split(",")[1])
        if line.startswith(("NBLOCK,", "EBLOCK,")):
            reference = nodes if line.startswith("NBLOCK,") else solids
            i += 2
            while raw[i] != "-1":
                values = raw[i].split()
                identifier = int(values[0])
                assert identifier not in reference
                reference[identifier] = (tuple(map(float, values[1:])) if reference is nodes
                                         else (material,) + tuple(map(int, values[1:])))
                i += 1
        i += 1
    return nodes, solids

def displacement(raw):
    return [line.replace("-0.0000000000000000E+00", "0.0000000000000000E+00")
            for line in raw if line.startswith("D,")]

def verify(preview):
    source = SOURCE.read_bytes()
    data = preview.read_bytes()
    assert sha(source) == SOURCE_HASH
    old, new = lines(source), lines(data)
    n0, e0 = original_model(old)
    n1, e1 = mechanical_blocks(new)
    assert len(n1) == 155241 and n1.keys() == (n0.keys() - {155242})
    assert len(e1) == 105591 and e1 == e0
    assert any(text in new for text in ("/UNITS,SI","/UNITS,MKS"))
    max_difference = max(abs(a-b) for k in n1 for a,b in zip(n1[k], n0[k]))
    assert max_difference < 2e-13
    props = {}
    for line in new:
        if line.startswith(("MP,EX,", "MP,NUXY,")):
            args = line.split(",")
            props[(args[1],int(args[2]))] = float(args[3])
    assert props == {("EX",1):3.4e9, ("EX",2):3.12e9, ("NUXY",1):0.35, ("NUXY",2):0.37}
    mandatory = ("ET,20001,HSFLD242", "TB,FLUID,20001,,,,LIQUID", "TBDATA,1,1.5E9,0,970",
                 "ESEL,S,MAT,,2", "N,155242,0,0,0", "ESURF,155242",
                 "*IF,V08FLUID,NE,3702,THEN", "EQSLV,SPARSE", "NROPT,MODI",
                 "OUTRES,ALL,ALL", "KBC,0", "AUTOTS,OFF", "NSUBST,4,4,4")
    assert all(new.count(line)==1 for line in mandatory)
    assert not any(x.startswith(("CE,","CP,","CERIG,","F,","SF,","SFE,","IC,")) for x in new)
    assert displacement(new) == displacement(old) and len(displacement(new)) == 20586
    source_start = old.index("ESEL,S,MAT,,2")
    old_inner = old[old.index("NSEL,NONE",source_start)+1:old.index("TYPE,2",source_start)]
    begin = new.index("ESEL,S,MAT,,2")
    new_inner = new[new.index("NSEL,NONE",begin)+1:new.index("TYPE,20001",begin)]
    assert new_inner == old_inner and len(new_inner) == 7406
    assert new.count("SOLVE") == 1 and new.index("SOLVE") > new.index("NSUBST,4,4,4")
    return {"status":"PASS","native_source_sha256":sha(source),"mechanical_deck_sha256":sha(data),
            "deck":preview.name,"node_count":len(n1),"element_count":len(e1),
            "same_ordered_solid_connectivity_and_material_ids":True, "max_coordinate_difference_m":max_difference,
            "inner_surface_nodes":len(new_inner),"normal_and_tangential_constraints":len(displacement(new)),
            "pressure_node":155242, "expected_hsfld242_elements":3702,
            "scope":"Pre-solve deck verification. Actual creation and pressure are verified from native output."}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preview",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    record=verify(args.preview)
    with args.output.open("x",encoding="utf-8") as stream:
        json.dump(record,stream,indent=2)
    print(json.dumps(record,indent=2))
