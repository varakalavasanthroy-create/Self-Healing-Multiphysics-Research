"""Verify the complete composite-quadrature native Mechanical input before solving."""
import argparse
import json
from pathlib import Path
import re
import sys

import numpy as np
import ce_quadrature_coupon as common
from prepare_composite_g01 import HERE, OLD, OUT, SOURCE


def normalized(path):
    return [s.split("!",1)[0].strip().upper() for s in path.read_text(encoding="utf-8-sig").splitlines()
            if s.split("!",1)[0].strip() and not s.startswith("/TITLE,")]


def verify(half_stiffness=False):
    global OUT
    if half_stiffness:
        OUT=OUT.with_name("G01_COMPOSITE16_HALF_STIFFNESS")
    sys.path.insert(0,str(HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08")))
    from verify_mechanical_v08_deck import lines, mechanical_blocks
    preparation_name="G01_COMPOSITE16_HALF_STIFFNESS_PREPARATION.json" if half_stiffness else "G01_COMPOSITE16_PREPARATION.json"
    pin=common.read(HERE/preparation_name)
    assert all(common.digest(OUT/k)==v for k,v in pin["input_sha256"].items())
    plan=common.read(OUT/"G01_COHESIVE_WORKBENCH_PLAN.json")
    original=common.read(OLD/"G01_COHESIVE_WORKBENCH_PLAN.json")
    expected_law=original["law_C1_to_C5"].copy()
    if half_stiffness:
        expected_law[-1]=5e-5
    assert plan["law_C1_to_C5"]==expected_law
    if half_stiffness:
        full=OUT.with_name("G01_COMPOSITE16")
        reference=(OUT/"g01_v11_cz_reference.inp").read_text(encoding="ascii")
        modified="TBDATA,1,"+",".join(f"{v:.17e}" for v in expected_law)
        previous="TBDATA,1,"+",".join(f"{v:.17e}" for v in original["law_C1_to_C5"])
        assert reference.count(modified)==1
        assert reference.replace(modified,previous)==(full/"g01_v11_cz_reference.inp").read_text(encoding="ascii")
        for name in ("g01_v11_cz_load.inp","g01_v11_cz_post.inp","COMPOSITE_CHILD_ELEMENT_MAP.csv","COMPOSITE_DEPENDENT_NODES.json"):
            assert common.digest(OUT/name)==common.digest(full/name)
    preview=OUT/"G01_V11_MECHANICAL_PREVIEW.dat"
    physical=[s for s in lines(preview.read_bytes()) if s]
    baseline=[s for s in lines((OLD/"G01_V11_MECHANICAL_PREVIEW.dat").read_bytes()) if s]
    xyz,tets=mechanical_blocks(physical)
    oldxyz,oldtets=mechanical_blocks(baseline)
    assert xyz==oldxyz and tets==oldtets
    assert len(xyz)==284479 and len(tets)==196982
    materials=[s for s in physical if s.startswith(("MP,","MPDATA,","MPTEMP,")) and not s.startswith("MP,UVID,")]
    oldmaterial=[s for s in baseline if s.startswith(("MP,","MPDATA,","MPTEMP,")) and not s.startswith("MP,UVID,")]
    assert materials==oldmaterial
    assert [s for s in physical if s.startswith("D,")]==[s for s in baseline if s.startswith("D,")]
    assert [s for s in physical if s.startswith("TBPT,,")]==[s for s in baseline if s.startswith("TBPT,,")]
    assert physical.count("SOLVE")==2 and physical.count("CECHECK,ALL")==1
    assert physical.count("DSPOPTION,,OUTOFCORE")==1
    assert not any(s.startswith("CP,") for s in physical)
    for name,value in plan["input_sha256"].items():
        assert common.digest(OUT/name)==value
        target=[s for s in lines((OUT/name).read_bytes()) if s]
        assert any(physical[i:i+len(target)]==target for i,s in enumerate(physical) if s==target[0]),name
    ce={}
    newpoints={}
    en={}
    for line in physical:
        if line.startswith("CE,"):
            f=line.split(",")
            eq=ce.setdefault(int(f[1]),[])
            assert not f[2] or float(f[2])==0
            for i in range(3,len(f),3):
                eq.append((int(f[i]),f[i+1],float(f[i+2])))
        elif line.startswith("N,"):
            f=line.split(",")
            newpoints[int(f[1])]=np.array(list(map(float,f[2:5])))
        elif line.startswith("EN,"):
            f=line.split(",");eid=int(f[1]);en[eid]=list(map(int,f[2:]))
        elif line.startswith("EMORE,"):
            en[eid]+=list(map(int,line.split(",")[1:]))
    assert len(ce)==plan["native_constraint_equations"]
    slaves=set()
    refs=set()
    for terms in ce.values():
        assert terms[0][2]==1.
        assert abs(sum(t[2] for t in terms))<1e-13
        slave=terms[0][:2]
        assert slave not in slaves
        slaves.add(slave);refs.update(t[:2] for t in terms[1:])
    assert not slaves&refs
    prescribed={(int(s.split(",")[1]),s.split(",")[2]) for s in physical if s.startswith("D,")}
    assert not slaves&prescribed
    metadata=common.read(OUT/"COMPOSITE_DEPENDENT_NODES.json")
    assert len(metadata["interpolation_weights"])==plan["added_dependent_trace_nodes"]
    names=tuple(("UX","UY","UZ"))
    for node_str,weights in metadata["interpolation_weights"].items():
        node=int(node_str)
        assert node in newpoints
        assert all((node,axis) in slaves for axis in names)
        assert abs(sum(weights.values())-1)<1e-13
    data=np.loadtxt(OUT/"COMPOSITE_CHILD_ELEMENT_MAP.csv",delimiter=",",skiprows=1).astype(int)
    assert len(data)==14096
    assert np.array_equal(data[:,2],np.arange(plan["cohesive_first_element"],plan["cohesive_first_element"]+14096))
    assert len(en)==14096
    for row in data:
        lower,upper=row[3:9],row[9:15]
        expected=[*lower[:3],lower[2],*upper[:3],upper[2],lower[3],lower[4],lower[2],lower[5],upper[3],upper[4],upper[2],upper[5]]
        assert en[row[2]]==expected
    assert np.all(np.unique(data[:,0],return_counts=True)[1]==16)
    # The source solid split is applied inside the verified command object,
    # after Workbench has serialized the unchanged imported mesh.
    modifiers=[s for s in physical if s.startswith("EMODIF,")]
    assert modifiers==[s for s in baseline if s.startswith("EMODIF,")]
    remapped={n:list(tet) for n,tet in tets.items()}
    for line in modifiers:
        values=line.split(",")
        element,start=int(values[1]),abs(int(values[2]))
        replacement=list(map(int,values[3:]))
        remapped[element][start:start+len(replacement)]=replacement
    matrix_nodes=set(remapped[n][i] for n in remapped for i in range(1,11))
    interface_nodes=set(data[:,3:].ravel())
    represented_nodes=matrix_nodes|interface_nodes
    assert all(n in represented_nodes for n,_ in slaves|refs)
    fixture=Path(plan["fixture_path_absolute"])
    assert common.digest(fixture)==plan["parent_fixture_sha256"]
    assert common.read(fixture)["status"]=="PASS_NATIVE_ELEMENT_CONSTITUTIVE_FIXTURE"
    if half_stiffness:
        fixture_plan=common.read(fixture.with_name("INTER204_VERIFICATION_PLAN.json"))
        assert fixture_plan["initial_to_final_opening_ratio"]==5e-5
        assert fixture_plan["conditional_normal_traction_Pa"]==39e6
    assert common.read(HERE/"CE_COUPON_03_RESULT.json")["status"]=="PASS_NATIVE_CE_QUADRATURE_VERIFICATION"
    certificate={
        "status":"PASS","deck":preview.name,"mechanical_deck_sha256":common.digest(preview),
        "verified_constitutive":True,"fixture_path_absolute":fixture.as_posix(),
        "fixture_verification_sha256":plan["parent_fixture_sha256"],
        "exact_ordered_solid_mesh_equal_to_original":True,"same_physical_materials_supports_and_PV_dataset":True,
        "native_CE_row_rank":len(ce),"all_slave_pivots_unique_and_uncoupled":True,
        "no_slave_prescribed_displacement":True,"cohesive_element_count":14096,
        "explicit_native_CECHECK_before_SOLU":True,
        "native_CE_coupon_result_sha256":common.digest(HERE/"CE_COUPON_03_RESULT.json"),
        "independent_gram_and_force_mapping":str(HERE/"verification/COMPOSITE_TRACE_ALGEBRA.json"),
        "numerical_cohesive_initial_stiffness_factor":.5 if half_stiffness else 1.,
    }
    common.write(OUT/"G01_MECHANICAL_PRE_SOLVE_RECEIPT.json",json.dumps(certificate,indent=2))
    receipt_name="G01_COMPOSITE16_HALF_STIFFNESS_MECHANICAL_PRE_SOLVE_RECEIPT.json" if half_stiffness else "G01_COMPOSITE16_MECHANICAL_PRE_SOLVE_RECEIPT.json"
    common.write(HERE/receipt_name,json.dumps(certificate,indent=2))
    print(json.dumps(certificate,indent=2))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--half-stiffness",action="store_true")
    verify(parser.parse_args().half_stiffness)
