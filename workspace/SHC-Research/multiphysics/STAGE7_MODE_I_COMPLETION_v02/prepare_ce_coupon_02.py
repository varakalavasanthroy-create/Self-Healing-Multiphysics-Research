"""Extend the unexecuted CE fixture to direct and composite 16-child traces."""
import importlib.util
import json
from pathlib import Path
import re
import shutil
import sys

import numpy as np
import ce_quadrature_coupon as base

HERE=base.HERE
OUT=base.OUT.with_name("CE_QUADRATURE_COUPON_03")

def main():
    assert not OUT.exists()
    first=base.read(base.OUT/"INTER204_VERIFICATION_PLAN.json")
    xyz=first["expected_node_coordinates_m"].copy()
    solid=first["expected_solid_connectivity"].copy()
    displacements={int(k):v for k,v in first["expected_displacements_m"].items()}
    constraints={int(k):{int(n):w for n,w in v.items()} for k,v in first["interpolation_weights"].items()}
    cases={name:dict(item) for name,item in first["cases"].items()}
    native=np.array(first["source_terminal_displacement_m"])
    spec=importlib.util.spec_from_file_location("hotspot_source",base.BASE/"hotspot_replay.py")
    prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
    triangles=list(prior.subdivisions(list(prior.subdivisions([np.eye(3)]))))
    parent_points=np.array([[1.,0,0],[0,1.,0],[0,0,1.],[.5,.5,0],[0,.5,.5],[.5,0,.5]])
    for label,is_ce,offset in (("direct16",False,40e-6),("composite16",True,60e-6)):
        start=len(xyz)
        original=np.array(first["expected_node_coordinates_m"][:20])+[offset,0,0]
        xyz.extend(original.tolist())
        for index,value in enumerate(first["expected_solid_connectivity"][:2]):
            solid.append([n+start for n in value])
        for n in range(1,21):
            displacements[n+start]=first["expected_displacements_m"][str(n)]
        parent=np.array(first["cases"]["original"]["cohesive_connectivity"][0])+start
        chart=np.array(xyz)[parent[0]-1]
        lookup=[{tuple(l):int(n) for l,n in zip(parent_points,side)} for side in parent]
        pairs=[]
        for triangle in triangles:
            bary=np.vstack((triangle,(triangle+np.roll(triangle,-1,axis=0))/2))
            faces=[]
            for side in (0,1):
                face=[]
                for l in bary:
                    key=tuple(l)
                    node=lookup[side].get(key)
                    if node is None:
                        node=len(xyz)+1
                        lookup[side][key]=node
                        weights=base.shape(l)
                        xyz.append((weights @ chart).tolist())
                        value=(weights @ native[side]).tolist()
                        displacements[node]=value
                        if is_ce:
                            constraints[node]={int(n):float(w) for n,w in zip(parent[side],weights)}
                    face.append(node)
                faces.append(face)
            pairs.append(faces)
        cases[label]={"cohesive_connectivity":pairs,"prescribed_face_node_ids":sorted(set(n for pair in pairs for side in pair for n in side)),
                      "parent_node_ids":parent.tolist(),"node_range_inclusive":[start+1,len(xyz)]}
    # Existing native cohesive ids must move behind the enlarged solid block.
    next_id=len(solid)+1
    for case in cases.values():
        count=len(case["cohesive_connectivity"])
        case["cohesive_element_ids"]=list(range(next_id,next_id+count))
        next_id+=count
    law=first["unchanged_law_C1_to_C5"]
    solid_nodes=set(n for row in solid for n in row)
    extra_nodes=[n for n in range(1,len(xyz)+1) if n not in solid_nodes]
    commands=["FINISH","/PREP7","ALLSEL,ALL"]
    commands += [f"N,{n},"+",".join(f"{value:.17e}" for value in xyz[n-1]) for n in extra_nodes]
    commands += ["ET,90,INTER204","TB,CZM,90,,,BILI",
              "TBDATA,1,"+",".join(f"{x:.17e}" for x in law),"TYPE,90","MAT,90","REAL,0","ESYS,0"]
    for case in cases.values():
        for eid,(lo,hi) in zip(case["cohesive_element_ids"],case["cohesive_connectivity"]):
            commands+=["EN,"+",".join(map(str,[eid,*lo[:3],lo[2],*hi[:3],hi[2]])),
                       "EMORE,"+",".join(map(str,[lo[3],lo[4],lo[2],lo[5],hi[3],hi[4],hi[2],hi[5]]))]
    for eq,(slave,weights) in enumerate(constraints.items()):
        for d,axis in enumerate(("UX","UY","UZ")):
            commands+=base.ce_lines(3*eq+d+1,slave,axis,weights)
    commands+=["FINISH","/SOLU","ANTYPE,STATIC","NLGEOM,OFF","NROPT,FULL","EQSLV,SPARSE",
               "KBC,0","AUTOTS,OFF","NSUBST,12,12,12","NEQIT,15","OUTRES,ALL,ALL"]
    # The historical single UX-free apex is retained in each support pair.
    old_free={case["free_apex_x_node"] for case in first["cases"].values()}
    for node,values in displacements.items():
        if node in constraints:
            continue
        for d,axis in enumerate(("UX","UY","UZ")):
            if not (axis=="UX" and node in old_free):
                commands.append(f"D,{node},{axis},{values[d]:.17e}")
    commands+=["ALLSEL,ALL","TIME,1.0"]
    OUT.mkdir(parents=True)
    all_cdb=prior.cdb_text(xyz,solid).splitlines()
    nblock=next(i for i,line in enumerate(all_cdb) if line.startswith("NBLOCK,"))
    stop=next(i for i,line in enumerate(all_cdb[nblock+2:],nblock+2) if line.startswith("N,UNBL"))
    all_cdb[nblock]=f"NBLOCK,6,SOLID,{max(solid_nodes):9d},{len(solid_nodes):9d}"
    all_cdb[nblock+2:stop]=[line for line in all_cdb[nblock+2:stop] if int(line[:9]) in solid_nodes]
    base.write(OUT/"inter204_support.cdb","\n".join(all_cdb))
    base.write(OUT/"inter204_mode_I.inp","\n".join(commands))
    post=(base.OUT/"hotspot_post.inp").read_text()
    post=re.sub(r"\*DO,v11e,\d+,\d+",f"*DO,v11e,{len(solid)+1},{next_id-1}",post)
    base.write(OUT/"hotspot_post.inp",post)
    meta=dict(first)
    meta.update(label="Composite quadrature trace 4 and 16 verification",cases=cases,
                expected_node_coordinates_m=xyz,expected_solid_connectivity=solid,expected_displacements_m=displacements,
                dependent_nodes=sorted(constraints),interpolation_weights=constraints,constraint_count=3*len(constraints),
                native_baseline_original4=base.BASE.as_posix(),initial_import_node_count=len(solid_nodes),
                initial_import_node_ids=sorted(solid_nodes),auxiliary_nodes_in_commands=extra_nodes)
    meta["hashes"]={n:base.digest(OUT/n) for n in ("inter204_support.cdb","inter204_mode_I.inp","hotspot_post.inp")}
    base.write(OUT/"INTER204_VERIFICATION_PLAN.json",json.dumps(meta,indent=2))
    for name in ("configure_hotspot.wbjn","configure_hotspot_mechanical.py","solve_hotspot.wbjn","solve_hotspot_mechanical.py"):
        raw=(base.OUT/name).read_text()
        raw=raw.replace(base.OUT.as_posix(),OUT.as_posix()).replace(first["label"],meta["label"])
        if name=="configure_hotspot_mechanical.py":
            raw=raw.replace("== 64 and int(mesh.ElementCount) == 10",f"== {len(solid_nodes)} and int(mesh.ElementCount) == {len(solid)}")
        base.write(OUT/name,raw)
    # All dependent rows have unique slave identity columns and reference only
    # prescribed parent nodes, giving algebraic full row rank.
    assert not set(constraints)&set(n for w in constraints.values() for n,c in w.items() if c)
    info={"native_workdir":OUT.as_posix(),"dependent_nodes":len(constraints),"scalar_equations":3*len(constraints),
          "rank":3*len(constraints),"solid_elements":len(solid),"cohesive_elements":next_id-1-len(solid),
          "input_sha256":{p.name:base.digest(p) for p in OUT.iterdir() if p.is_file()}}
    base.write(HERE/"CE_COUPON_03_PREPARATION.json",json.dumps(info,indent=2))
    print(json.dumps(info,indent=2))

if __name__=="__main__":
    main()
