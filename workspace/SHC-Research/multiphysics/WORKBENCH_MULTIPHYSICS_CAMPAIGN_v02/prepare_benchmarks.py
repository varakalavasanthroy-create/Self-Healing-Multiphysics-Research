"""Audit the H3 contact perimeter and manufacture a positive-opening load."""
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

HERE = Path(__file__).resolve().parent
V01 = HERE.parent/"WORKBENCH_MULTIPHYSICS_CAMPAIGN_v01"
C6 = HERE.parent/"v20261118_06C6"
H3 = C6/"NATIVE/PRISM_H3_OPEN"
HZ = C6/"NATIVE/HERTZ_AL_N08"

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(name, value):
    write_once(name,json.dumps(value,indent=2))

def write_once(name, contents):
    path = HERE/name
    if path.exists():
        if path.read_text(encoding="utf8").splitlines() != contents.splitlines():
            raise FileExistsError(path)
        return
    with path.open("x", encoding="utf8") as f:
        f.write(contents)

def table(name, rows):
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf,fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)
    write_once(name,buf.getvalue().replace("\r\n","\n"))

def main():
    meta = json.loads((H3/"INPUT.json").read_text())
    positions = {int(k):np.array(v) for k,v in meta["xyz_m"].items()}
    loads = np.array(meta["applied_forces_N_by_time"][-1])
    supports = {tuple(x) for x in meta["support_DOFS"]}
    rows = list(csv.DictReader((V01/"PRISM_NATIVE_TERMINAL_CONTACT.csv").open()))
    old = {(int(x["lower"]),int(x["upper"])):x for x in csv.DictReader((H3/"PAIR_FIELDS.csv").open())}
    faceids = {}
    for face in meta["faces"]:
        ids = face["upper"]
        points = np.array([positions[n] for n in ids])
        normal = np.cross(points[1]-points[0],points[3]-points[0])
        normal /= np.linalg.norm(normal)
        if not np.allclose(normal,[0,-1,0]):
            raise ValueError("Unexpected target-facet orientation")
        for n in ids:
            faceids.setdefault(n,[]).append(face["target_element"])
    selected = []
    for row in rows:
        if int(row["status"])<2:
            continue
        low, up = int(row["lower"]), int(row["upper"])
        archived = old[(low,up)]
        x,y,z = positions[low]
        if low == up or not np.array_equal(positions[low],positions[up]) or float(row["reference_gap_nm"]) != 0:
            raise ValueError("A selected point is not one of the zero-reference-gap duplicate pairs")
        selected.append(dict(x_mm=x*1000,y_mm=y*1000,z_mm=z*1000,lower=low,upper=up,
            shared_crack_front=False,lower_target_facets=" ".join(map(str,faceids[up])),
            target_selection_source="Reference topology. Solver active target ID not exposed.",
            prescribed_lower_xyz=[(low,d) in supports for d in range(3)],
            prescribed_upper_xyz=[(up,d) in supports for d in range(3)],
            target_normal_xyz=[0,-1,0],gap_lower_to_upper_direction=[0,1,0],
            signed_native_ect_gap_nm=-float(row["new_signed_penetration_nm"]),
            archived_deformed_matched_nodal_gap_nm=float(archived["matched_open_nm"]),
            archived_native_force_N=float(row["archived_EMS_force_N"]),
            workbench_projected_force_N=float(row["new_ENF_minus_y_N"]),
            derived_force_per_basis_area_Pa=float(row["reconstructed_nodal_basis_pressure_Pa"]),
            native_point_pressure="No continuum pressure for this nodal force formulation",
            archived_applied_y_lower_N=loads[low,1],archived_applied_y_upper_N=loads[up,1],
            prescribed_support_reaction_at_pair="None, both nodes are free"))
    assert len(selected)==11
    table("H3_ARCHIVED_ACTIVE_PERIMETER.csv",selected)
    sys.path.insert(0,str(C6))
    from prism_deck import legacy
    maker,_ = legacy()
    L,H,W = meta["lengths"]
    amplitude = 5e-7
    E,nu = 3.4e9,.35
    mu = E/(2*(1+nu))
    lam = E*nu/((1+nu)*(1-2*nu))

    def opening_field(points, side, lengths, unused):
        x,y,z = np.asarray(points).T
        q = np.minimum(x,0.)
        f = (q/L)**2
        fx = 2*q/L**2
        fxx = 2*(x<0)/L**2
        c = amplitude*side/2
        u = c*np.stack((-y*fx,f,np.zeros_like(z)),axis=1)
        # Symmetric displacement gradients cancel XY shear identically.
        # The square profile vanishes with its slope on the bonded front.
        exx = -c*y*fxx
        s = lam*exx[:,None,None]*np.eye(3)
        s[:,0,0] += 2*mu*exx
        return u,s

    maker.field = opening_field
    # By construction each element is fully on one side of y=0.
    solid = [(1 if np.mean([positions[n][1] for n in ids])>0 else -1,ids)
             for ids in meta["all_solid_elements"]]
    counts = np.bincount([s+1 for s,_ in solid],minlength=3)
    assert counts[0] == counts[2] == 7776
    weak = maker.loads_and_energy(solid,positions,(L,H,W),(0.,amplitude,0,0),[],order=3)
    if np.max(np.abs(weak.sum(axis=0)))>1e-10:
        raise ValueError("Weak load equilibrium failed")
    assert all(np.allclose(opening_field(np.array([positions[r["lower"]] for r in selected]),s,(L,H,W),None)[1][:,:,1],0)
               for s in (-1,1))
    commands = ["! H3 positive-opening load variant; original coordinates and element topology",
                "! Coordinates have no initial gap. Weak loads from the elastic stress field.",
                "ALLSEL,ALL","DDELE,ALL,ALL","FDELE,ALL,ALL"]
    axes = "XYZ"
    for node,dof in meta["support_DOFS"]:
        u,_ = opening_field(positions[node][None,:],-1,(L,H,W),None)
        weak[node,dof] = 0
        commands.append(f"D,{node},U{axes[dof]},{u[0,dof]*1000:.16g}")
    for n, f in enumerate(weak):
        for i,value in enumerate(f):
            if abs(value)>1e-14:
                commands.append(f"F,{n},F{axes[i]},{value:.16g}")
    commands.extend(["KBC,0","OUTRES,MISC,ALL","OUTRES,NLOAD,ALL"])
    write_once("PRISM_POSITIVE_OPEN_LOADS.apdl","\n".join(commands)+"\n")
    reference=[]
    for pair in meta["contact_pairs"]:
        low,up=pair["lower"],pair["upper"]
        x,y,z=positions[low]
        ref=amplitude*max(-x/L,0.)**2
        if pair["shared_front"] != (ref==0):
            raise ValueError("Manufactured opening did not preserve the shared front")
        reference.append(dict(x_mm=x*1000,z_mm=z*1000,lower=low,upper=up,
                              reference_gap_nm=ref*1e9,area_m2=pair["basis_area_m2"]))
    table("PRISM_POSITIVE_OPEN_REFERENCE.csv",reference)
    save("PRISM_VARIANT_PREFLIGHT.json",dict(source_inputs_sha256=sha(H3/"INPUT.json"),
         opening_amp_nm=amplitude*1e9,benchmarks_unchanged=True,
         prescribed_geometry_initial_gap_m=0,solid_count=len(solid),paired_count=len(reference),
         independent_count=int(sum(r["reference_gap_nm"]>0 for r in reference)),
         min_reference_separable_opening_nm=min(r["reference_gap_nm"] for r in reference if r["lower"]!=r["upper"]),
         shared_front=sum(r["lower"]==r["upper"] for r in reference),
         original_h3_contact_force_N=sum(r["workbench_projected_force_N"] for r in selected),
         residual_limit_N=1e-5,opening_relative_l2_limit=.2,
         scope="Separate continuum manufactured opening load, no change to the stress-free mesh or ligament",
         apdl_sha256=sha(HERE/"PRISM_POSITIVE_OPEN_LOADS.apdl")))
    source=(HZ/"case.inp").read_text().splitlines()
    start=source.index(next(s for s in source if s.startswith("N,1577,")))
    end=source.index("FINISH")
    commands=["! Exact saved N08 axisymmetric unilateral interaction", "FINISH","/PREP7",
        "ALLSEL,ALL","ETCONTROL,OFF","KEYOPT,1,3,1","ET,101,TARGE169","ET,102,CONTA172",
        "KEYOPT,102,12,0","KEYOPT,102,15,1","KEYOPT,102,2,0","KEYOPT,102,4,0",
        "MP,MU,1,0","R,101,,,1,-5e-7","MAT,1"]
    for line in source[start:end]:
        if line=="REAL,1": line="REAL,101"
        if line=="TYPE,2": line="TYPE,101"
        if line=="TYPE,3": line="TYPE,102"
        commands.append(line)
    commands+=["FINISH","/SOLU","EQSLV,SPARSE","NROPT,FULL","LNSRCH,ON",
        "CNVTOL,F,0.041329534662868,1e-4,2,1e-10",
        "CNVTOL,M,0.041329534662868,1e-4,2,1e-10",
        "CNVTOL,U,0.0004,1e-4,0,1e-10",
        "AUTOTS,ON","NSUBST,16,512,8","NEQIT,40","TIME,1","OUTRES,ALL,ALL"]
    with (HERE/"HERTZ_N08_RIGID_ARC.apdl").open("x") as f:
        f.write("\n".join(commands)+"\n")

if __name__=="__main__":
    main()
