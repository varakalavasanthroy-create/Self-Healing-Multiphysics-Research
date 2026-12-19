"""Independently bind every child trace node to the retained G01 parent polynomial."""

import csv
import json
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
STAGE=HERE.parent
sys.path.insert(0,str(STAGE))
from read_composite_native import NATIVE, OLD_NATIVE, SOURCE, PLAN, sha, source_geometry, read_json
from check_composite_trace import children, shape, PARENT_NODES, VERTICES


def main():
    parent=read_json(SOURCE/PLAN)
    _,lo,hi,_,_,area=source_geometry(parent)
    plan=read_json(NATIVE/PLAN)
    dependency_path=NATIVE/"COMPOSITE_DEPENDENT_NODES.json"
    child_path=NATIVE/"COMPOSITE_CHILD_ELEMENT_MAP.csv"
    dependency=read_json(dependency_path)
    rim={int(key):int(value) for key,value in dependency["rim_primary_substitution"].items()}
    interpolation={int(key):{int(n):v for n,v in value.items()}
                   for key,value in dependency["interpolation_weights"].items()}
    assert len(rim)==455 and len(interpolation)==54060
    slaves=set(rim)|set(interpolation)
    assert len(slaves)==455+54060
    assert all(not set(weights)&slaves for weights in interpolation.values())
    assert not set(rim.values())&slaves
    child=np.loadtxt(child_path,delimiter=",",skiprows=1,dtype=int)
    triangles=children(children(VERTICES[None]))
    nodes=np.einsum("gn,fnk->fgk",PARENT_NODES,triangles)
    transforms=shape(nodes)
    assert transforms.shape==(16,6,6)
    checked=0
    for facet in range(len(lo)):
        block=child[16*facet:16*(facet+1)]
        np.testing.assert_array_equal(block[:,0],parent["cohesive_first_element"]+facet)
        for local,row in enumerate(block):
            assert row[1]==local+1
            for parents,actual in ((lo[facet],row[3:9]),(hi[facet],row[9:15])):
                for weights,node in zip(transforms[local],actual):
                    expected={}
                    for original,value in zip(parents,weights):
                        master=rim.get(int(original),int(original))
                        if abs(value)>1e-14:
                            expected[master]=expected.get(master,0.)+float(value)
                    expected={n:w for n,w in expected.items() if abs(w)>1e-14}
                    observed=interpolation[int(node)] if node in interpolation else {int(node):1.}
                    assert expected==observed,(facet,local,node,expected,observed)
                    checked+=1
    assert checked==881*16*12
    raw=(NATIVE/"g01_v11_cz_reference.inp").read_text(encoding="ascii")
    assert "CP," not in raw and "CECHECK,ALL" in raw
    rows={}
    for line in raw.splitlines():
        if not line.startswith("CE,"):continue
        fields=line.split(",")
        index=int(fields[1])
        assert not fields[2] or float(fields[2])==0
        terms=rows.setdefault(index,[])
        for offset in range(3,len(fields),3):
            assert fields[offset+1] in ("UX","UY","UZ")
            terms.append((int(fields[offset]),fields[offset+1],float(fields[offset+2])))
    assert len(rows)==plan["native_constraint_equations"]==163545
    found=set()
    for terms in rows.values():
        node,axis,value=terms[0]
        assert value==1 and (node,axis) not in found
        found.add((node,axis))
        expected=interpolation[node] if node in interpolation else {rim[node]:1.}
        actual={}
        for primary,same_axis,coefficient in terms[1:]:
            assert same_axis==axis and primary not in slaves
            actual[primary]=actual.get(primary,0.)-coefficient
        assert expected==actual
    assert len(found)==3*len(slaves)
    result={
        "status":"PASS_INDEPENDENT_EXACT_PARENT_CHILD_CONSTRAINT_MAP",
        "parent_facets":881,"child_facets":14096,"checked_face_node_evaluations":checked,
        "scalar_constraint_rows":len(rows),"scalar_constraint_rank_from_unique_identity_slave_block":len(rows),
        "auxiliary_nodes":len(interpolation),"rim_slave_nodes":len(rim),
        "no_slave_references_in_constraint_right_side":True,"no_native_CP_relations":True,
        "whole_quadratic_parent_trace_reproduced_on_both_sides":True,
        "sources":{path.as_posix():sha(path) for path in (
            SOURCE/PLAN,SOURCE/"G01_COHESIVE_FACETS.csv",NATIVE/PLAN,
            dependency_path,child_path,NATIVE/"g01_v11_cz_reference.inp")},
        "scope":"Prepared input algebra and map only. The native preview and actual solved field residuals remain separate.",
    }
    target=HERE/"COMPOSITE_MAP_PRECHECK.json"
    with target.open("x",encoding="utf8") as stream:
        json.dump(result,stream,indent=2);stream.write("\n")
    print(json.dumps({key:value for key,value in result.items() if key!="sources"},indent=2))


if __name__=="__main__":
    main()
