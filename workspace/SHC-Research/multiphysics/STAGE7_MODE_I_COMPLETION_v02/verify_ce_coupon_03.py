"""Bind the native preview and compare CE/direct sixteen-child response."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np
import ce_quadrature_coupon as base

HERE=base.HERE
OUT=base.OUT.with_name("CE_QUADRATURE_COUPON_03")

def write(name,value):
    base.write(HERE/name,json.dumps(value,indent=2,allow_nan=False))

def verify():
    sys.path.insert(0,str(HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08")))
    from verify_mechanical_v08_deck import lines,mechanical_blocks
    prep=base.read(HERE/"CE_COUPON_03_PREPARATION.json")
    assert all(base.digest(OUT/k)==v for k,v in prep["input_sha256"].items())
    plan=base.read(OUT/"INTER204_VERIFICATION_PLAN.json")
    preview=OUT/"MECHANICAL_PREVIEW.dat"
    physical=[s for s in lines(preview.read_bytes()) if s]
    xyz,elements=mechanical_blocks(physical)
    expected=np.array(plan["expected_node_coordinates_m"])
    assert sorted(xyz)==plan["initial_import_node_ids"]
    np.testing.assert_allclose([xyz[n] for n in sorted(xyz)],expected[np.array(sorted(xyz))-1],rtol=6e-10,atol=2e-18)
    np.testing.assert_array_equal([elements[e][1:] for e in sorted(elements)],plan["expected_solid_connectivity"])
    assert not any(x.startswith("CP,") for x in physical)
    assert not any(x.startswith("D,") and int(x.split(",")[1]) in plan["dependent_nodes"] for x in physical)
    assert physical.count("SOLVE")==1
    for name in ("inter204_mode_I.inp","hotspot_post.inp"):
        target=[s for s in lines((OUT/name).read_bytes()) if s]
        assert any(physical[i:i+len(target)]==target for i,x in enumerate(physical) if x==target[0])
    ce={}
    for line in physical:
        if not line.startswith("CE,"):continue
        fields=line.split(",");row=ce.setdefault(int(fields[1]),[])
        for i in range(3,len(fields),3):
            row.append((int(fields[i]),fields[i+1],float(fields[i+2])))
    assert len(ce)==288
    slave=[]
    references=set()
    for row in ce.values():
        assert row[0][2]==1
        slave.append(row[0][:2]);references.update(p[:2] for p in row[1:])
        assert abs(sum(p[2] for p in row))<1e-12
    assert len(set(slave))==288 and not set(slave)&references
    result={"status":"PASS","sha256":base.digest(preview),"exact_scalar_CE_rank":288,
            "initial_native_nodes":len(xyz),"solid_elements":len(elements),"cohesive_elements":37,
            "native_input_file_sha256":plan["hashes"]}
    base.write(OUT/"MECHANICAL_PRE_SOLVE_RECEIPT.json",json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))

def analyze():
    from ansys.mapdl import reader
    plan=base.read(OUT/"INTER204_VERIFICATION_PLAN.json")
    native=OUT/f"{base.PROJECT}_files/dp0/SYS-1/MECH"
    history=reader.read_binary(native/"file.rst")
    transcript=(native/"solve.out").read_text(errors="replace")
    assert "*** ERROR ***" not in transcript
    assert "Mechanical completion state: Solved" in (OUT/"MECHANICAL_NATIVE_SOLVE.log").read_text()
    np.testing.assert_allclose(history.time_values,np.arange(1,13)/12,rtol=0,atol=1e-8)
    raw=np.loadtxt(native/"v11_matrix_czm_results.csv",skiprows=1,delimiter=",")
    assert len(raw)==12*37
    max_trace=0.
    outputs={}
    work={"direct16":0.,"composite16":0.}
    previous_displacement={}
    previous_force={}
    for state in range(12):
        ids,field=history.nodal_solution(state)
        u=dict(zip(ids,field[:,:3]))
        # These are eliminated dependent nodes. Their interpolation is also
        # checked against any recovered native value.
        for node in plan["dependent_nodes"]:
            expected=sum(float(w)*u[int(n)] for n,w in plan["interpolation_weights"][str(node)].items())
            if node in u:np.testing.assert_allclose(u[node],expected,rtol=0,atol=1e-18)
            else:u[node]=expected
        for case in plan["cases"].values():
            for node in case["prescribed_face_node_ids"]:
                expected=(state+1)/12*np.array(plan["expected_displacements_m"][str(node)])
                max_trace=max(max_trace,float(np.max(abs(u[node]-expected))))
        force,nodes,dofs=history.nodal_reaction_forces(state)
        forces={(int(n),int(d)):float(f) for n,d,f in zip(nodes,dofs,force)}
        for name in work:
            lo,hi=plan["cases"][name]["node_range_inclusive"]
            for (n,d),f in forces.items():
                if lo<=n<=hi and d<=3:
                    change=u[n][d-1]-previous_displacement.get(n,np.zeros(3))[d-1]
                    work[name]+=(f+previous_force.get((n,d),0))*change/2
        previous_displacement,previous_force=u,forces
    # Direct and CE16 are equal native discretizations on separated copies.
    direct=raw[np.isin(raw[:,1],plan["cases"]["direct16"]["cohesive_element_ids"])]
    composite=raw[np.isin(raw[:,1],plan["cases"]["composite16"]["cohesive_element_ids"])]
    np.testing.assert_array_equal(direct[:,0],composite[:,0])
    normal_traction_error=float(np.max(abs(direct[:,3:5]-composite[:,3:5]))/39e6)
    separation_error=float(np.max(abs(direct[:,5]-composite[:,5])))
    same_damage=bool(np.array_equal(direct[:,-1]>0,composite[:,-1]>0))
    work_error=float(abs(work["direct16"]-work["composite16"])/abs(work["direct16"]))
    reference=np.loadtxt(base.BASE/"G01_Hotspot_Trace_Replay_files/dp0/SYS-1/MECH/v11_matrix_czm_results.csv",skiprows=1,delimiter=",")
    comparisons={}
    for name in ("original","subdivided"):
        ids=plan["cases"][name]["cohesive_element_ids"]
        old_ids=base.read(base.BASE/"INTER204_VERIFICATION_PLAN.json")["cases"][name]["cohesive_element_ids"]
        current=raw[np.isin(raw[:,1],ids)]
        old=reference[np.isin(reference[:,1],old_ids)]
        comparisons[name]={"normal_traction_relative_to_39MPa":float(np.max(abs(current[:,3:5]-old[:,3:5]))/39e6),
                           "native_damage_pattern_equal":bool(np.array_equal(current[:,-1]>0,old[:,-1]>0))}
    for name,case in plan["cases"].items():
        records=raw[np.isin(raw[:,1],case["cohesive_element_ids"])]
        terminal=records[records[:,0]==12]
        outputs[name]={"terminal_native_damaged_elements":int(np.count_nonzero(terminal[:,-1])),
                       "first_native_damage_set":float(records[records[:,-1]>0,0].min()) if np.any(records[:,-1]>0) else None,
                       "terminal_traction_max_Pa":float(terminal[:,4].max()),"terminal_damage_raw_max":float(terminal[:,-1].max())}
    checks={"native_solved":True,"twelve_saved_substeps":True,"trace_error_1fm":max_trace<1e-15,
            "direct16_CE16_traction_under_0p5pct":normal_traction_error<.005,
            "direct16_CE16_separation_1fm":separation_error<1e-15,
            "direct16_CE16_damage_pattern":same_damage,
            "direct16_CE16_external_work_under_0p5pct":work_error<.005,
            "archived_original4_traction_under_0p5pct":all(s["normal_traction_relative_to_39MPa"]<.005 for s in comparisons.values()),
            "archived_original4_damage_equal":all(s["native_damage_pattern_equal"] for s in comparisons.values())}
    result={"status":"PASS_NATIVE_CE_QUADRATURE_VERIFICATION" if all(checks.values()) else "REJECTED_NATIVE_CE_QUADRATURE_VERIFICATION",
            "checks":checks,"max_trace_error_m":max_trace,"direct16_CE16_traction_error_relative":normal_traction_error,
            "direct16_CE16_separation_max_error_m":separation_error,"external_work_J":work,"external_work_relative_difference":work_error,
            "archived_native_comparisons":comparisons,"cases":outputs,"physical_stage7_admitted":False,
            "source_sha256":{p.as_posix():base.digest(p) for p in (native/"file.rst",native/"solve.out",native/"v11_matrix_czm_results.csv",
                                                                OUT/"MECHANICAL_FINAL_PREVIEW.dat",OUT/"MECHANICAL_NATIVE_SOLVE.log")}}
    write("CE_COUPON_03_RESULT.json",result)
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("verify","analyze"))
    {"verify":verify,"analyze":analyze}[cli.parse_args().action]()
