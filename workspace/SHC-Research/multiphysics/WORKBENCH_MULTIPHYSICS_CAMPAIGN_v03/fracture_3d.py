"""Matched 3D straight-front elastic finite crack extensions with dead loads."""
import argparse
from collections import defaultdict
import csv
import hashlib
import json
import math
import msvcrt
from pathlib import Path
import re
import shutil
import subprocess
import sys

import numpy as np
import psutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent/"v20261118_06C6"))
from hertz_deck import quarter_square, quality

FOLDER = HERE/"FRACTURE_3D_OPEN_REFERENCE"


def mesh(n, a):
    q, connectivity, *_ = quarter_square(n, 20.0, 1.4)
    ids, points, quads = {}, [], []
    for sx in (-1,1):
        for sy in (-1,1):
            local = []
            for rawx, rawy in q:
                x, y = round(rawx*sx, 12), round(rawy*sy, 12)
                duplicate = y == 0 and abs(x)<a-1e-12 and sy == 1
                key = (x, y, duplicate)
                if key not in ids:
                    ids[key] = len(points)+1
                    points.append(key[:2])
                local.append(ids[key])
            for cell in connectivity-1:
                quads.append([local[k] for k in (cell if sx*sy==1 else cell[::-1])])
    assert all((x,0.,False) in ids for x in (-a,a))
    return np.array(points),np.array(quads),ids


def make_case(dest, n, a):
    xy, faces, ids = mesh(n,a)
    lengths = np.linalg.norm(xy[faces-1]-xy[np.roll(faces,1,axis=1)-1],axis=2)
    aspect, shape = quality(xy,faces)
    assert aspect <= 4., shape
    assert shape > .7
    plane = len(xy)
    thickness, z_count = 1.,3
    zs=np.linspace(0,thickness,z_count)
    z_step=zs[1]-zs[0]
    name=f"N{n}_A{round(a*100):03d}"
    path=dest/name
    path.mkdir()
    lines=["/BATCH","/PREP7","/UNITS,MPA","ET,1,SOLID185","KEYOPT,1,2,0",
           "MP,EX,1,3400","MP,PRXY,1,.35","MAT,1","TYPE,1","/NOPR"]
    for layer,z in enumerate(zs):
        lines.extend(f"N,{layer*plane+i},{x:.12g},{y:.12g},{z:.12g}" for i,(x,y) in enumerate(xy,1))
    solid_count=len(faces)*(z_count-1)
    for j in range(z_count-1):
        for k,quad in enumerate(faces,1):
            hexnodes=np.r_[quad+j*plane,quad+(j+1)*plane]
            lines.append(f"EN,{j*len(faces)+k},"+",".join(map(str,hexnodes)))
    # A uniform three-dimensional plane-strain reference. Both z end planes
    # have zero normal displacement and are traction-free tangentially.
    for j in [0,z_count-1]:
        lines.extend(f"D,{j*plane+i},UZ,0" for i in range(1,plane+1))
    force=defaultdict(float)
    for j in range(z_count):
        lines.extend([f"D,{j*plane+ids[(-20.,-20.,False)]},UX,0",
                      f"D,{j*plane+ids[(-20.,-20.,False)]},UY,0",
                      f"D,{j*plane+ids[(20.,-20.,False)]},UY,0"])
    for side in [-1,1]:
        bd=np.where(xy[:,1]==side*20.)[0]
        bd=bd[np.argsort(xy[bd,0])]
        for i,k in zip(bd[:-1],bd[1:],strict=True):
            force_face=side*2.*(xy[k,0]-xy[i,0])*z_step
            for j in range(z_count-1):
                for nid in (j*plane+i+1,j*plane+k+1,(j+1)*plane+i+1,(j+1)*plane+k+1):
                    force[nid]+=force_face/4
    assert abs(sum(force.values())) < 1e-10
    lines+=["FINISH","/SOLU","ANTYPE,STATIC","NLGEOM,OFF","EQSLV,SPARSE","OUTRES,ALL,LAST"]
    lines.extend(f"F,{nid},FY,{f:.16g}" for nid,f in sorted(force.items()))
    lines+=["/GOPR","SOLVE","FINISH","/POST1","SET,LAST","ETABLE,eg,SENE","SSUM",
            "*GET,ue,SSUM,0,ITEM,eg","fdu=0","/NOPR"]
    for nid,f in sorted(force.items()):
        lines+=[f"*GET,dy,NODE,{nid},U,Y",f"fdu=fdu+dy*({f:.16g})"]
    gap_ids = [[ids[(x,0.,True)] + j*plane, ids[(x,0.,False)] + j*plane]
               for x,y,dup in ids if y==0 and dup for j in range(z_count)]
    lines+=["gmin=1.e9","gmax=-1.e9"]
    for top,bottom in gap_ids:
        lines += [f"*GET,ut,NODE,{top},U,Y",f"*GET,ub,NODE,{bottom},U,Y",
                  "gmin=MIN(gmin,ut-ub)","gmax=MAX(gmax,ut-ub)"]
    lines += ["*CFOPEN,result,csv","*VWRITE,ue,fdu,gmin,gmax","(E24.16,3(',',E24.16))",
              "*CFCLOS","/GOPR","FINISH","/EXIT,NOSAVE"]
    deck=path/"fracture.inp"
    deck.write_text("\n".join(lines)+"\n",encoding="ascii")
    assert sum(line=="SOLVE" for line in lines)==1
    return dict(name=name, n=n, a_mm=a, area_m2=2*a*thickness*1e-6,t_mm=thickness,
                nodes=z_count*plane, solids=solid_count, inplane_max_aspect_ratio=aspect,
                positive_3d_scaled_jacobian_lower_bound=shape,
                axis_edge_ratio_bound=max(aspect,z_step/lengths.min(),lengths.max()/z_step),
                deck_sha256=hashlib.sha256(deck.read_bytes()).hexdigest())


def prepared():
    FOLDER.mkdir()
    cases=[make_case(FOLDER,n,a) for n,values in
           ((7,(.90,1.,1.10)),(14,(.90,.95,1.,1.05,1.10))) for a in values]
    plan=dict(method="OPEN_3D_EXTRUSION_FIXED_DEAD_TRACTION",geometry="40 x 40 x 1 mm",
              area_definition="Actual released face area 2*a*t; one geometric surface, both fronts",
              material=dict(E_MPa=3400,nu=.35),sigma_yy_MPa=2.,cases=cases,
              criteria=dict(reference_error_max=.05,mesh_change_max=.03,perturbation_change_max=.03,
                            energy_work_rel_max=1e-6,open_gap_tolerance_mm=1e-11))
    (FOLDER/"PREDECLARED_PLAN.json").write_text(json.dumps(plan,indent=2))
    print([(v["name"],v["solids"]) for v in cases],flush=True)


def execute():
    executable=r"C:\Program Files\ANSYS Inc\v261\ansys\bin\win64\ANSYS261.exe"
    executable=str(Path("C:/Program Files/ANSYS Inc/v261/ansys/bin/winx64/ANSYS261.exe"))
    plan=json.loads((FOLDER/"PREDECLARED_PLAN.json").read_text())
    records=[]
    with (ROOT/"logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try:
            active=[p.info["name"] for p in psutil.process_iter(["name"])
                    if re.match(r"^(ansys(?:[0-9]|\.exe)|mapdl|matlab|fluent|cortex|cx2610|fl2610)",p.info["name"] or "",re.I)]
            ram=psutil.virtual_memory().available
            free=shutil.disk_usage(HERE).free
            if active or ram < 8*2**30 or free < 20*2**30:
                raise RuntimeError(f"Shared solver resource guard blocked: {active}, RAM {ram}, disk {free}")
            for case in plan["cases"]:
                path=FOLDER/case["name"]
                prior_result=path/"EXECUTION_RESULT_CHECKED.json"
                def read_native_state():
                    native_text=(path/"solve.out").read_text(errors="replace")
                    assert "*** ERROR ***" not in native_text
                    u,w,raw_min,raw_max=np.loadtxt(path/"result.csv",delimiter=",")
                    # quarter_square uses y<=0.  The doubled (sy=+1) nodes
                    # therefore belong to the physical lower face.  The
                    # archived deck prints lower minus upper; reverse sign.
                    gmin,gmax=-raw_max,-raw_min
                    energy_error=abs(w-2*u)/abs(w)
                    assert gmin>=-plan["criteria"]["open_gap_tolerance_mm"] and energy_error<plan["criteria"]["energy_work_rel_max"]
                    return dict(**case,U_J=float(u*1e-3),FdotU_J=float(w*1e-3),potential_J=float((u-w)*1e-3),
                                min_gap_nm=float(gmin*1e6),max_gap_nm=float(gmax*1e6),
                                balance_relative=float(energy_error),warnings=native_text.count("*** WARNING ***"),
                                rst_sha256=hashlib.sha256((path/"fracture.rst").read_bytes()).hexdigest())

                deck=path/"fracture.inp"
                assert hashlib.sha256(deck.read_bytes()).hexdigest()==case["deck_sha256"]
                assert Path(executable).is_file(), repr(executable)
                command=[executable,"-b","-smp","-np","2","-m","1024","-j","fracture","-i",deck.name,"-o","solve.out"]
                if prior_result.is_file():
                    completed=json.loads(prior_result.read_text())
                    assert hashlib.sha256((path/"fracture.rst").read_bytes()).hexdigest()==completed["rst_sha256"]
                    records.append(completed)
                    continue
                if (path/"solve.out").exists():
                    if not (path/"EXECUTION_RESULT.json").is_file():
                        raise FileExistsError(f"Preserve the unaccepted native attempt in {path}")
                    result=read_native_state()
                    prior_result.write_text(json.dumps(result,indent=2))
                    records.append(result)
                    continue
                attempt=1+len(list(path.glob("EXECUTION_START*.json")))
                with (path/f"EXECUTION_START_{attempt:02d}.json").open("x") as file:
                    json.dump(dict(command=command,available_ram=ram,free_disk=free),file)
                rc=subprocess.run(command,executable=executable,cwd=str(path),creationflags=subprocess.CREATE_NO_WINDOW).returncode
                native_text=(path/"solve.out").read_text(errors="replace")
                if rc or "*** ERROR ***" in native_text or not (path/"fracture.rst").is_file():
                    raise RuntimeError(f"Native fracture solve did not complete: {path}")
                result=read_native_state()
                records.append(result)
                prior_result.write_text(json.dumps(result,indent=2))
                print(case["name"],result["potential_J"], result["min_gap_nm"], flush=True)
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
    reference=json.loads((HERE/"MATLAB_MODE_I.json").read_text())["homogeneous_center_crack"]["G_J_m2"]

    def secant(n, a, b):
        lo, hi=(next(r for r in records if r["n"]==n and r["a_mm"]==x) for x in (a,b))
        return -(hi["potential_J"]-lo["potential_J"])/(hi["area_m2"]-lo["area_m2"])
    coarse=secant(7,.9,1.1)
    fine=secant(14,.9,1.1)
    smaller=secant(14,.95,1.05)
    left=secant(14,.95,1.)
    right=secant(14,1.,1.05)
    errors=dict(reference_error=abs(smaller/reference-1),mesh_change=abs(coarse/fine-1),
                perturbation_change=abs(smaller/fine-1))
    gate=all(v<plan["criteria"][k+"_max"] for k,v in errors.items())
    result=dict(global_G_J_m2=dict(coarse=coarse,fine=fine,fine_smaller_step=smaller,
                fine_one_sided_left=left,fine_one_sided_right=right,independent_matlab=reference),
                differences=errors,open_benchmark_checks_pass=gate,
                scope="Uniform-thickness extrusion, open frictionless faces by inactive contact, global energy. Three-dimensional arbitrary fronts and active contact unqualified.")
    (FOLDER/"SUMMARY.json").write_text(json.dumps(result,indent=2))
    with (FOLDER/"MATCHED_AREA_AND_ENERGY.csv").open("x",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["prepare","solve"])
    (prepared if p.parse_args().action=="prepare" else execute)()
