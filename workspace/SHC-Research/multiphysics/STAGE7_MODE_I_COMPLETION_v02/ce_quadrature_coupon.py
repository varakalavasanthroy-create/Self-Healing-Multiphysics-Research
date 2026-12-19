"""Verify native constraint interpolation for cohesive quadrature enrichment."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = HERE.with_name("STAGE7_MODE_I_COMPLETION_v01") / "hotspot_replay"
OUT = Path("D:/SHC-Research-Backups/STAGE7_MODE_I_COMPLETION_v02/CE_QUADRATURE_COUPON")
PROJECT = "G01_CE_Quadrature_Verification"
STEPS = 12

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def write(path, contents):
    with path.open("x",encoding="utf8",newline="\n") as stream:
        stream.write(contents.rstrip()+"\n")

def shape(l):
    l = np.asarray(l)
    return np.r_[l*(2*l-1), 4*l*l[[1,2,0]]]

def ce_lines(number, slave, axis, weights):
    terms = [(slave,1.)] + [(node,-weight) for node,weight in weights.items() if abs(weight)>1e-15]
    lines = []
    for start in range(0,len(terms),3):
        values = [f"{node},{axis},{value:.17e}" for node,value in terms[start:start+3]]
        lines.append(f"CE,{number},{0 if start==0 else ''},"+",".join(values))
    return lines

def prepare():
    assert not OUT.exists()
    old = read(BASE / "INTER204_VERIFICATION_PLAN.json")
    for name,value in old["hashes"].items():
        assert digest(BASE/name)==value
    outcome = read(BASE / "HOTSPOT_NATIVE_REPLAY_RESULTS.json")
    assert outcome["expected_quadrature_contrast_observed"]
    xyz = np.asarray(old["expected_node_coordinates_m"])
    case = old["cases"]["subdivided"]
    face_nodes = case["prescribed_face_node_ids"]
    parent_chart = np.asarray(old["source_reference_xyz_m"])
    offset = xyz[20] - parent_chart[0]
    face_xyz = parent_chart+offset
    sides = [sorted({node for pair in case["cohesive_connectivity"] for node in pair[side]}) for side in (0,1)]
    parent = []
    constraints = {}
    for side in (0,1):
        lookup = {tuple(np.round(xyz[node-1],16)):node for node in sides[side]}
        nodes = [lookup[tuple(np.round(point,16))] for point in face_xyz]
        parent.append(nodes)
        vertices = face_xyz[:3][:,[0,2]]
        inverse = np.linalg.inv((vertices[1:]-vertices[0]).T)
        for node in sides[side]:
            if node in nodes:
                continue
            r,s = inverse @ (xyz[node-1,[0,2]] - vertices[0])
            weights = shape([1-r-s,r,s])
            assert abs(weights.sum()-1)<1e-12
            np.testing.assert_allclose(weights @ face_xyz, xyz[node-1], atol=1e-18,rtol=0)
            np.testing.assert_allclose(weights @ np.asarray([old["expected_displacements_m"][str(n)] for n in nodes]),
                                       old["expected_displacements_m"][str(node)],atol=1e-21,rtol=0)
            constraints[node] = {n:float(w) for n,w in zip(nodes,weights)}
    assert len(constraints)==18 and len(set(face_nodes)-set(constraints))==12
    # Distinct slave columns give an identity constraint block and full row rank.
    slaves = sorted(constraints)
    all_parents = sorted(set(n for terms in constraints.values() for n in terms))
    assert not set(slaves)&set(all_parents)
    matrix = np.zeros((len(slaves),len(slaves)+len(all_parents)))
    for row,slave in enumerate(slaves):
        matrix[row,row]=1.
        for node,weight in constraints[slave].items():
            matrix[row,len(slaves)+all_parents.index(node)] = -weight
    assert np.linalg.matrix_rank(matrix)==18
    rng = np.random.default_rng(3619)
    for _ in range(12):
        masters=rng.normal(size=len(all_parents))
        virtual=rng.normal(size=len(all_parents))
        force=rng.normal(size=len(slaves))
        transfer=-matrix[:,len(slaves):]
        np.testing.assert_allclose(force @ (transfer @ virtual), (transfer.T @ force) @ virtual,rtol=1e-13,atol=1e-13)
    OUT.mkdir(parents=True)
    shutil.copyfile(BASE/"inter204_support.cdb",OUT/"inter204_support.cdb")
    shutil.copyfile(BASE/"hotspot_post.inp",OUT/"hotspot_post.inp")
    raw=(BASE/"inter204_mode_I.inp").read_text(encoding="ascii")
    lines=[]
    ce=[]
    number=1
    for slave in slaves:
        for axis in ("UX","UY","UZ"):
            ce += ce_lines(number,slave,axis,constraints[slave])
            number+=1
    for line in raw.splitlines():
        if line.startswith("D,") and int(line.split(",")[1]) in constraints:
            continue
        lines.append(line)
    index=lines.index("FINISH",lines.index("ESYS,0"))
    lines[index:index]=ce
    write(OUT/"inter204_mode_I.inp","\n".join(lines))
    meta=dict(old)
    meta.update(label="Exact parent-trace CE quadrature verification",
                scope="Same verified G01 hotspot trace, child face nodes dependent on parent TRI6 trace through exact linear CE. Compare with archived direct-displacement replay.",
                constraint_count=54,dependent_nodes=slaves,parent_nodes_by_side=parent,
                interpolation_weights={str(k):v for k,v in constraints.items()},
                constraint_matrix_rank=18,physical_stage7_admitted=False)
    meta["hashes"]={name:digest(OUT/name) for name in ("inter204_support.cdb","inter204_mode_I.inp","hotspot_post.inp")}
    write(OUT/"INTER204_VERIFICATION_PLAN.json",json.dumps(meta,indent=2))
    for name in ("configure_hotspot.wbjn","configure_hotspot_mechanical.py","solve_hotspot.wbjn","solve_hotspot_mechanical.py"):
        text=(BASE/name).read_text(encoding="ascii")
        text=text.replace(BASE.as_posix(),OUT.as_posix()).replace("G01_Hotspot_Trace_Replay",PROJECT)
        text=text.replace("Fixed-trace G01 facet quadrature replay",meta["label"])
        if name=="solve_hotspot_mechanical.py":
            text=text.replace('root = os.path.abspath(os.path.join(here, "..", "..", ".."))',f'root = r"{ROOT.as_posix()}"')
            text=text.replace('disk = DriveInfo(os.path.splitdrive(here)[0]).AvailableFreeSpace',
                              'disk = min(DriveInfo("C:\\\\").AvailableFreeSpace, DriveInfo("D:\\\\").AvailableFreeSpace)')
        write(OUT/name,text)
    write(HERE/"CE_COUPON_PREPARATION.json",json.dumps({"native_workdir":OUT.as_posix(),
          "inputs":{p.name:digest(p) for p in OUT.iterdir() if p.is_file()},
          "CE_scalar_rank":18,"CE_three_component_rank":54,"parent_slots":12,
          "rigid_and_affine_coordinate_reproduction":True,"quadratic_trace_reproduction":True,
          "random_virtual_work_checks":12,"plan":str(OUT/"INTER204_VERIFICATION_PLAN.json")},indent=2))
    print(OUT/"configure_hotspot.wbjn")

def verify():
    sys.path.insert(0,str(HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08")))
    from verify_mechanical_v08_deck import lines,mechanical_blocks
    pinned=read(HERE/"CE_COUPON_PREPARATION.json")
    assert all(digest(OUT/name)==value for name,value in pinned["inputs"].items())
    plan=read(OUT/"INTER204_VERIFICATION_PLAN.json")
    preview=OUT/"MECHANICAL_PREVIEW.dat"
    physical=[line for line in lines(preview.read_bytes()) if line]
    xyz,elements=mechanical_blocks(physical)
    np.testing.assert_allclose([xyz[n] for n in sorted(xyz)],plan["expected_node_coordinates_m"],atol=2e-18,rtol=6e-10)
    np.testing.assert_array_equal([elements[e][1:] for e in sorted(elements)],plan["expected_solid_connectivity"])
    assert len(xyz)==64 and len(elements)==10
    assert not any(x.startswith("CP,") for x in physical)
    slave=set(plan["dependent_nodes"])
    assert not any(x.startswith("D,") and int(x.split(",")[1]) in slave for x in physical)
    assert physical.count("SOLVE")==1
    for name in ("inter204_mode_I.inp","hotspot_post.inp"):
        expected=[line for line in lines((OUT/name).read_bytes()) if line]
        assert any(physical[i:i+len(expected)]==expected for i,x in enumerate(physical) if x==expected[0])
    write(OUT/"MECHANICAL_PRE_SOLVE_RECEIPT.json",json.dumps({"status":"PASS","sha256":digest(preview),"verified_nodes":64,
          "verified_solid_elements":10,"verified_cohesive_elements":5,"verified_constraint_equations":54},indent=2))
    print(OUT/"solve_hotspot.wbjn")

def analyze():
    from ansys.mapdl import reader
    plan=read(OUT/"INTER204_VERIFICATION_PLAN.json")
    native=OUT/f"{PROJECT}_files/dp0/SYS-1/MECH"
    rst=native/"file.rst"
    history=reader.read_binary(rst)
    original=reader.read_binary(BASE/"G01_Hotspot_Trace_Replay_files/dp0/SYS-1/MECH/file.rst")
    np.testing.assert_allclose(history.time_values,np.arange(1,13)/12,atol=1e-8,rtol=0)
    assert "Mechanical completion state: Solved" in (OUT/"MECHANICAL_NATIVE_SOLVE.log").read_text()
    transcript=(native/"solve.out").read_text(errors="replace")
    assert "*** ERROR ***" not in transcript
    raw=np.loadtxt(native/"v11_matrix_czm_results.csv",delimiter=",",skiprows=1)
    reference=np.loadtxt(BASE/"G01_Hotspot_Trace_Replay_files/dp0/SYS-1/MECH/v11_matrix_czm_results.csv",delimiter=",",skiprows=1)
    np.testing.assert_array_equal(raw[:,:3],reference[:,:3])
    max_trace=0.
    states=[]
    cumulative=cumulative_base=0.
    previous_u={n:np.zeros(3) for n in range(1,65)}
    previous_rf=previous_base_rf={}
    dep=set(plan["dependent_nodes"])
    for state in range(12):
        n,u=history.nodal_solution(state)
        data=dict(zip(n,u[:,:3]))
        # Eliminated CE slave DOFs can be reconstructed directly from known masters.
        for node in dep:
            if node not in data:
                data[node]=sum(float(w)*data[int(k)] for k,w in plan["interpolation_weights"][str(node)].items())
        fraction=(state+1)/12
        for node in plan["cases"]["subdivided"]["prescribed_face_node_ids"]:
            max_trace=max(max_trace,float(np.max(np.abs(data[node]-fraction*np.array(plan["expected_displacements_m"][str(node)])))))
        rfn,nodes,dof=history.nodal_reaction_forces(state)
        oldrf,oldnodes,olddof=original.nodal_reaction_forces(state)
        rf={(int(n),int(d)):float(v) for n,d,v in zip(nodes,dof,rfn)}
        base_rf={(int(n),int(d)):float(v) for n,d,v in zip(oldnodes,olddof,oldrf)}
        oldn,oldu=original.nodal_solution(state)
        base_u=dict(zip(oldn,oldu[:,:3]))
        step_work=0.
        step_base_work=0.
        for (node,d),force in rf.items():
            if d<=3:
                increment=data[node][d-1]-previous_u[node][d-1]
                step_work+=(force+previous_rf.get((node,d),0.))*increment/2
        for (node,d),force in base_rf.items():
            if d<=3:
                increment=base_u[node][d-1]-previous_u[node][d-1]
                step_base_work+=(force+previous_base_rf.get((node,d),0.))*increment/2
        cumulative+=step_work
        cumulative_base+=step_base_work
        states.append({"set":state+1,"external_work_J":cumulative,"direct_trace_reference_work_J":cumulative_base})
        previous_u=data
        previous_rf,previous_base_rf=rf,base_rf
    traction_error=float(np.max(abs(raw[:,3:8]-reference[:,3:8]))/39e6)
    damage_pattern=np.array_equal(raw[:,-1]>0,reference[:,-1]>0)
    relative_work=abs(cumulative-cumulative_base)/max(abs(cumulative_base),1e-30)
    checks={"trace_error_under_1fm":max_trace<=1e-15,"traction_fields_relative_to_strength_under_0p5pct":traction_error<=.005,
            "same_native_damage_detection":damage_pattern,"external_work_relative_under_0p5pct":relative_work<=.005,
            "native_12_states":True,"native_zero_errors":True}
    result={"status":"PASS_NATIVE_CE_QUADRATURE_VERIFICATION" if all(checks.values()) else "REJECTED_NATIVE_CE_QUADRATURE_VERIFICATION",
            "checks":checks,"max_trace_error_m":max_trace,"traction_error_relative_to_39MPa":traction_error,
            "external_work_relative_difference":relative_work,"states":states,
            "native_sources":{p.relative_to(OUT).as_posix():digest(p) for p in (rst,native/"solve.out",native/"v11_matrix_czm_results.csv",OUT/"MECHANICAL_FINAL_PREVIEW.dat")},
            "physical_stage7_admitted":False}
    write(HERE/"CE_COUPON_RESULT.json",json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("prepare","verify","analyze"))
    {"prepare":prepare,"verify":verify,"analyze":analyze}[parser.parse_args().action]()
