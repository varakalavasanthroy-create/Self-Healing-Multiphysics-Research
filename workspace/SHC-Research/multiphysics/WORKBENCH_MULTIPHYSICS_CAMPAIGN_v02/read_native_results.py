"""Reduce native V02 RST fields and verify the declared numerical screens."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re

from ansys.mapdl import reader
import numpy as np

here=Path(__file__).resolve().parent
project=here/"Stage6_Workbench_V02_files/dp0"
base=here.parent/"v20261118_06C6/NATIVE"

def record(r,k):
    ids,values,nodes=r.element_solution_data(r.nsets-1,k)
    return {int(e):(v,n) for e,v,n in zip(ids,values,nodes) if v is not None}

def sha(f):
    with f.open("rb") as h:
        return hashlib.file_digest(h,"sha256").hexdigest()

def csv_out(name,rows):
    with (here/name).open("x",newline="",encoding="utf8") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

def source(case):
    native=project/("SYS-4" if case=="prism" else "SYS-1")/"MECH"
    log=(native/"solve.out").read_text(errors="replace")
    rst=native/"file.rst"
    result=reader.read_binary(rst)
    expected=3 if case=="prism" else 1
    if "RUN COMPLETED" not in log or "*** ERROR ***" in log or not np.isclose(result.time_values[-1],expected):
        raise ValueError("Native solver did not reach the selected terminal state")
    evidence={"rst_sha256":sha(rst),"time":float(result.time_values[-1]),
        "native_sets":result.nsets,"warnings":log.count("*** WARNING ***"),
        "rst":rst.relative_to(here).as_posix(),"solver_log":(native/"solve.out").relative_to(here).as_posix()}
    return result,evidence

def reaction_dict(r):
    v,n,d=r.nodal_reaction_forces(r.nsets-1)
    return {(int(i),int(j)):float(x) for x,i,j in zip(v,n,d)}

def hertz():
    r, note=source("hertz")
    original=reader.read_binary(base/"HERTZ_AL_N08/case.rst")
    read=json.loads((here/"MATLAB_REFERENCE_RESULTS.json").read_text())["hertz"]
    nf=reaction_dict(r)
    pilot=abs(nf[(1580,2)])
    geometry={int(n):x for n,x in zip(r.mesh.nnum,r.mesh.nodes)}
    # DPF handles the mixed translational and pilot ROTZ nodal records.
    from ansys.dpf import core as dpf
    server=dpf.start_local_server(ansys_path=r"C:\Program Files\ANSYS Inc\v261",
        config=dpf.AvailableServerConfigs.InProcessServer,as_global=False)
    ds=dpf.Model(str(here/note["rst"]),server=server)
    fields=ds.results.displacement.on_time_scoping([r.nsets]).eval()
    field=fields[0]
    u={int(n):np.asarray(x,dtype=float) for n,x in zip(field.scoping.ids,field.data)}
    if abs(u[1580][1]+4e-4)>1e-12 or any(not np.isfinite(u[n][:2]).all() for n in geometry if n<=1576):
        raise ValueError("DPF displacement failed the pilot or finite field check")
    substrate=sum(v for (n,d),v in nf.items() if d==2 and n<=1576)
    ids=range(1507,1562)
    enf=record(r,"ENF")
    axial=-sum(v[1]+v[3] for e,(v,n) in enf.items() if e in ids)
    old_p=np.loadtxt(base/"HERTZ_AL_N08/surface_contact.csv",delimiter=",")
    ems0,emn0=record(original,"EMS"),record(original,"EMN")
    pslots=[0,1]  # Verified below against archived ETABLE SMISC,1/2.
    slots=[4,5]  # Verified below against archived ETABLE NMISC,5/6.
    for row in old_p:
        e=int(row[0])
        p0=ems0[e][0][pslots] if e in ems0 else np.zeros(2)
        if not np.allclose(p0,row[1:3],rtol=0,atol=1e-7):
            raise ValueError("Unable to validate the native pressure slots")
        p_for_check=emn0[e][0][slots] if e in emn0 else np.zeros(2)
        if not np.allclose(p_for_check,row[5:],rtol=0,atol=1e-13):
            raise ValueError("Unable to validate native penetration slots")
    ems,emn=record(r,"EMS"),record(r,"EMN")
    pressure=[]; pene=[]; active=[]; gp_rows=[]
    gp=np.array([-1.,1.])/np.sqrt(3)
    conn={int(e):(int(a),int(b)) for e,a,b in re.findall(r"(?m)^EN,(\d+),(\d+),(\d+)$",
         (base/"HERTZ_AL_N08/case.inp").read_text())}
    for e in ids:
        p=ems[e][0][pslots] if e in ems else np.zeros(2)
        penetration=emn[e][0][slots] if e in emn else np.zeros(2)
        nodes=conn[e]
        x=np.array([geometry[int(n)][:2]+u[int(n)][:2] for n in nodes])
        mid=x.mean(axis=0)
        xy=mid+gp[:,None]*(x[1]-x[0])/2
        area=2*np.pi*xy[:,0]*abs(x[1,0]-x[0,0])/2
        for i,v in enumerate(p):
            target=1-np.sqrt(1-xy[i,0]**2)+u[1580][1] if xy[i,0]<np.sqrt(3)/2 else None
            gp_rows.append(dict(element=e,r_mm=float(xy[i,0]),pressure_MPa=float(v),
                projected_area_mm2=float(area[i]),native_signed_penetration_mm=float(penetration[i]),
                geometric_vertical_gap_mm=float(target-xy[i,1]) if target is not None else None))
            if v>0:
                active.append(float(xy[i,0]))
        pressure.extend(p)
        pene.extend(penetration)
    peak=float(max(pressure))
    radius=read["axisym_radius_m"]*1e3
    p0=read["peak_Pa"]*1e-6
    for row in gp_rows:
        row["reference_pressure_MPa"]=p0*np.sqrt(max(0.,1-(row["r_mm"]/radius)**2))
    area=np.array([x["projected_area_mm2"] for x in gp_rows])
    pref=np.array([x["reference_pressure_MPa"] for x in gp_rows])
    profile=float(np.sqrt(np.dot(area,(np.array(pressure)-pref)**2)/np.dot(area,pref**2)))
    csv_out("HERTZ_NATIVE_CONTACT_TRACE.csv",gp_rows)
    return dict(**note,pilot_force_N=pilot,substrate_force_N=substrate,contact_ENF_force_N=axial,
        integrated_pressure_force_N=float(np.dot(area,pressure)),
        force_balance_relative_reference=max(abs(pilot-substrate),abs(pilot-axial))/read["force_N"],
        force_vs_matlab_relative=abs(pilot/read["force_N"]-1),peak_pressure_MPa=peak,
        pressure_vs_reference_weighted_L2=profile,
        active_outer_radius_sample_mm=max(active),native_final_penetration_nm=float(max(pene)*1e6))

def prism():
    r,note=source("prism")
    original=json.loads((base/"PRISM_H3_OPEN/INPUT.json").read_text())
    nf=reaction_dict(r)
    reaction=np.array([sum(nf.get((n,d+1),0) for n,d in original["support_DOFS"] if d==a) for a in range(3)])
    u={int(n):p for n,p in zip(*r.nodal_solution(r.nsets-1))}
    ect=record(r,"ECT"); enf=record(r,"ENF")
    mesh_pair={int(n[0]):e for e,(v,n) in ect.items() if len(n)==1 and 20089<=e<=20430}
    if len(mesh_pair)!=342:
        raise ValueError("Unexpected point-contact layout")
    rows=[]
    t=[]
    for row in csv.DictReader((here/"PRISM_POSITIVE_OPEN_REFERENCE.csv").open()):
        lo,hi=int(row["lower"]),int(row["upper"])
        if lo==hi: continue
        contact=mesh_pair[lo]
        val=ect[contact][0]
        gap=float((u[hi][1]-u[lo][1])*1e6)
        force=float(-enf[contact][0][1]) if contact in enf else 0.
        rows.append(dict(lower=lo,upper=hi,x_mm=float(row["x_mm"]),z_mm=float(row["z_mm"]),
            ref_nm=float(row["reference_gap_nm"]),paired_nm=gap,force_N=force,
            projected_gap_nm=float(-val[6]*1e6),status=int(val[0]),support_area_m2=float(row["area_m2"])))
    csv_out("PRISM_POSITIVE_NATIVE_CONTACT.csv",rows)
    ref=np.array([x["ref_nm"] for x in rows]); actual=np.array([x["paired_nm"] for x in rows])
    area=np.array([x["support_area_m2"] for x in rows])
    force=float(sum(x["force_N"] for x in rows))
    deck=(here/"PRISM_POSITIVE_OPEN_LOADS.apdl").read_text()
    f=np.zeros(3)
    for axis,value in re.findall(r"(?m)^F,\d+,F([XYZ]),([-+\d.eE]+)$",deck):
        f["XYZ".index(axis)]+=float(value)
    strain_energy=sum(float(v[1]) for eid,(v,n) in record(r,"ENG").items() if eid<=15552)*1e-3
    return dict(**note,max_opening_nm=float(actual.max()),min_opening_nm=float(actual.min()),
        opening_error_relative=float(np.sqrt(np.dot(area,(ref-actual)**2)/np.dot(area,ref**2))),
        native_closed=sum(x["status"]>=2 for x in rows),contact_total_N=force,
        max_native_penetration_nm=max(0.,max(-x["projected_gap_nm"] for x in rows)),
        reaction_residual_norm_N=float(np.linalg.norm(f+reaction)),
        strain_energy_J=strain_energy,required_force_limit_N=1e-5,force_pass=force<=1e-5)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("case",choices=("prism","hertz"))
    a=p.parse_args()
    result=hertz() if a.case=="hertz" else prism()
    with (here/(a.case.upper()+"_V02_NUMERICAL_RESULTS.json")).open("x") as f:
        json.dump(result,f,indent=2,default=float)
    print(json.dumps(result,indent=2))
