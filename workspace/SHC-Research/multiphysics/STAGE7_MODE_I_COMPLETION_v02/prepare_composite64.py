"""Prepare exact structural-trace composite cohesive quadrature for G01."""
import argparse
import csv
import json
from pathlib import Path
import re
import sys

import numpy as np
import ce_quadrature_coupon as common

HERE=common.HERE
ROOT=common.ROOT
SOURCE=HERE.with_name("STAGE7_MODE_I_COMPLETION_v01")/"refined"
OLD=Path("D:/SHC-Research-Backups/STAGE7_MODE_I_COMPLETION_v01/REFINED_NATIVE")
PROJECT="G01_Composite64_Equilibrium"
OUT=Path("D:/SHC-Research-Backups/STAGE7_MODE_I_COMPLETION_v02/G01_COMPOSITE64")
PARENT=OLD/"G01_Mode_I_Matched_Refinement_files/dp0/SYS-1/MECH/file.rst"

def children(level):
    triangles=[np.eye(3)]
    for _ in range(level):
        new=[]
        for a,b,c in triangles:
            ab,bc,ca=(a+b)/2,(b+c)/2,(c+a)/2
            new.extend(((a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca)))
        triangles=np.asarray(new)
    return triangles

def prepare():
    from ansys.mapdl import reader
    assert not OUT.exists()
    assert common.read(HERE/"CE_COUPON_03_RESULT.json")["status"]=="PASS_NATIVE_CE_QUADRATURE_VERIFICATION"
    prior=common.read(SOURCE/"G01_COHESIVE_WORKBENCH_PLAN.json")
    readback=common.read(SOURCE/"REFINED_NATIVE_READBACK.json")
    pinned=next(p for p in readback["sources"] if Path(p["path"])==PARENT)
    assert common.digest(PARENT)==pinned["sha256"]
    raw=(SOURCE/"g01_v11_cz_reference.inp").read_text(encoding="ascii")
    assert common.digest(SOURCE/"g01_v11_cz_reference.inp")==prior["input_sha256"]["g01_v11_cz_reference.inp"]
    oldraw=(OLD/"g01_v11_cz_reference.inp").read_text(encoding="ascii")
    assert oldraw.replace("DSPOPTION,,OUTOFCORE\n","")==raw
    rst=reader.read_binary(PARENT)
    xyz={int(n):p for n,p in zip(rst.mesh.nnum,rst.mesh.nodes)}
    facets=np.loadtxt(SOURCE/"G01_COHESIVE_FACETS.csv",delimiter=",",skiprows=1)
    assert len(facets)==881
    rim={}
    for line in raw.splitlines():
        if line.startswith("CP,NEXT,UY,"):
            f=line.split(",");rim[int(f[4])]=int(f[3])
    assert len(rim)==455
    # The physical rim equality becomes an explicit single slave equation.
    # Child trace equations substitute each rim slave to its primary node.
    equations=[]
    for upper,lower in sorted(rim.items()):
        for axis in ("UX","UY","UZ"):
            equations.append((upper,axis,{lower:1.}))
    parent_end=max(xyz)
    next_node=parent_end+1
    auxiliary={}
    evaluations={}
    new_xyz={}
    connect=[]
    child_map=[]
    node_evaluations=[]
    bary_children=children(3)
    shapes=[]
    for tri in bary_children:
        bary=np.vstack((tri,(tri+np.roll(tri,-1,axis=0))/2))
        shapes.append(np.asarray([common.shape(l) for l in bary]))
    def lookup(parents,shape):
        nonlocal next_node
        weights={}
        for n,w in zip(parents,shape):
            if abs(w)>1e-14:
                n=rim.get(int(n),int(n))
                weights[n]=weights.get(n,0.)+float(w)
        weights={n:w for n,w in weights.items() if abs(w)>1e-14}
        if len(weights)==1 and next(iter(weights.values()))==1.:
            return next(iter(weights))
        key=tuple(sorted(weights.items()))
        if key in auxiliary:return auxiliary[key]
        node=next_node;next_node+=1
        auxiliary[key]=node;evaluations[node]=weights
        point=sum(w*xyz[n] for n,w in key)
        new_xyz[node]=point
        for axis in ("UX","UY","UZ"):equations.append((node,axis,weights))
        return node
    first=int(prior["cohesive_first_element"])
    for parent in facets:
        lower,upper=parent[4:10].astype(int),parent[10:16].astype(int)
        for local,shape in enumerate(shapes):
            lo=[lookup(lower,s) for s in shape]
            hi=[lookup(upper,s) for s in shape]
            eid=first+len(connect)
            connect.append((lo,hi))
            child_map.append([int(parent[0]),local+1,eid,*lo,*hi])
    assert len(connect)==64*881
    slaves={(n,a) for n,a,_ in equations}
    assert len(slaves)==len(equations)
    references={(n,a) for _,a,w in equations for n in w}
    assert not slaves&references
    all_elements_nodes=set(n for pair in connect for side in pair for n in side)
    assert set(new_xyz)<=all_elements_nodes
    pre,tail=raw.split("ET,90,INTER204\n")
    pre="\n".join(line for line in pre.splitlines() if not line.startswith("CP,NEXT,"))+"\n"
    _,post=tail.split("ESEL,S,TYPE,,90\n",1)
    post=post.replace("*IF,v11czm,NE,881,THEN",f"*IF,v11czm,NE,{len(connect)},THEN")
    generated=[pre.rstrip()]
    generated += [f"N,{n},"+",".join(f"{v:.17e}" for v in point) for n,point in new_xyz.items()]
    for eq,(node,axis,w) in enumerate(equations,1):generated+=common.ce_lines(eq,node,axis,w)
    generated+=["ET,90,INTER204","TB,CZM,90,,,BILI","TBDATA,1,"+",".join(f"{v:.17e}" for v in prior["law_C1_to_C5"]),
                "TYPE,90","MAT,90","REAL,0","ESYS,0"]
    for eid,(lo,hi) in enumerate(connect,first):
        generated+=["EN,"+",".join(map(str,[eid,*lo[:3],lo[2],*hi[:3],hi[2]])),
                    "EMORE,"+",".join(map(str,[lo[3],lo[4],lo[2],lo[5],hi[3],hi[4],hi[2],hi[5]]))]
    generated+=["ALLSEL,ALL","CECHECK,ALL","ESEL,S,TYPE,,90",post.rstrip()]
    reference="\n".join(generated)+"\n"
    reference=reference.replace("EQSLV,SPARSE\n","EQSLV,SPARSE\nDSPOPTION,,OUTOFCORE\n")
    assert reference.count("DSPOPTION,,OUTOFCORE")==1
    assert "CP," not in reference
    OUT.mkdir(parents=True)
    common.write(OUT/"g01_v11_cz_reference.inp",reference)
    common.write(OUT/"g01_v11_cz_load.inp",(SOURCE/"g01_v11_cz_load.inp").read_text(encoding="ascii"))
    postread=(SOURCE/"g01_v11_cz_post.inp").read_text(encoding="ascii")
    postread=re.sub(r"\*DO,v11e,\d+,\d+",f"*DO,v11e,{first},{first+len(connect)-1}",postread)
    common.write(OUT/"g01_v11_cz_post.inp",postread)
    with (OUT/"COMPOSITE_CHILD_ELEMENT_MAP.csv").open("x",encoding="utf8",newline="") as f:
        writer=csv.writer(f);writer.writerow(["parent_element","local_child","new_element",*[f"lower{i}" for i in range(6)],*[f"upper{i}" for i in range(6)]])
        writer.writerows(child_map)
    mapname="COMPOSITE_DEPENDENT_NODES.json"
    common.write(OUT/mapname,json.dumps({"rim_primary_substitution":rim,"interpolation_weights":evaluations,
          "auxiliary_coordinates":{n:p.tolist() for n,p in new_xyz.items()}},indent=2))
    plan=common.read(OLD/"G01_COHESIVE_WORKBENCH_PLAN.json")
    plan["cohesive_elements"]=len(connect)
    plan["new_ties"]=0
    plan["explicit_rim_equalities"]=len(rim)*3
    plan["native_constraint_equations"]=len(equations)
    plan["added_dependent_trace_nodes"]=len(new_xyz)
    plan["composite_quadrature_children_per_parent"]=64
    plan["effective_structural_trial_space_unchanged"]=True
    plan["cohesive_trace_integration_change"]="Conforming dependent-node quadratic trace evaluations on 64 child triangles; standard native INTER204."
    plan["input_sha256"]={name:common.digest(OUT/name) for name in ("g01_v11_cz_reference.inp","g01_v11_cz_load.inp","g01_v11_cz_post.inp")}
    plan["independent_verification"]=common.read(HERE/"verification/COMPOSITE_TRACE_ALGEBRA.json")
    plan["parent_native_RST_sha256"]=pinned["sha256"]
    plan["frozen_comparison_checks"]["whole_face_virgin_pass_required_for_no_initiation_interpretation"]=True
    common.write(OUT/"G01_COHESIVE_WORKBENCH_PLAN.json",json.dumps(plan,indent=2))
    for name in ("configure_g01_refined.wbjn","configure_g01_cohesive_mechanical.py","solve_g01_refined.wbjn","solve_g01_cohesive_mechanical.py"):
        text=(OLD/name).read_text(encoding="ascii")
        text=text.replace(OLD.as_posix(),OUT.as_posix()).replace("G01_Mode_I_Matched_Refinement",PROJECT)
        text=text.replace("G01 matched Mode I refinement","G01 exact-trace composite64 equilibrium")
        text=text.replace("Exact V11 cohesive footprint refinement","Original G01 solids and exact cohesive footprint")
        common.write(OUT/name,text)
    report={"status":"PREPARED_FOR_NATIVE_PREVIEW_ONLY","working_directory":OUT.as_posix(),
            "cohesive_elements":len(connect),"native_CE_equations":len(equations),"new_dependent_nodes":len(new_xyz),
            "structural_mesh_nodes":prior["solid_nodes"],"structural_elements":prior["solid_elements"],
            "maximum_loading_m":50e-9,"native_equilibrium_executed":False,"physical_stage7_admitted":False,
            "input_sha256":{p.name:common.digest(p) for p in OUT.iterdir() if p.is_file()}}
    common.write(HERE/"G01_COMPOSITE64_PREPARATION.json",json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    prepare()
