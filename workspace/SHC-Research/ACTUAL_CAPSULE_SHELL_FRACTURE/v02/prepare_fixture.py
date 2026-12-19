"""Freeze the native Mechanical fixed-topology cavity benchmark."""

from collections import Counter
import hashlib
import json
import math
from pathlib import Path
from shutil import copyfile

import numpy as np


HERE = Path(__file__).resolve().parent
V01 = HERE.with_name("v01")
COUPON = V01 / "05_cohesive_verification/PMMA_MODE_I_COUPON"
V11 = HERE.parents[1] / "multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11"
IDS = list(range(101, 121))
Q = 121
W = 200e-6
L = 6e-6
P0 = 101325.
GAS = 1e-4
K = 1.5e9
GAP = .2e-6
V0 = 100e-6*140e-6*W + L*W*GAP
STROKES = [(0., 0.), (.1, 0.), (.4, 30e-9), (.6, 0.), (.8, -20e-9), (1., 0.)]


def sw(path, text):
    with (HERE / path).open("x", encoding="ascii", newline="\n") as stream:
        stream.write(text)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def volume(surface, coordinates):
    return sum(np.dot(coordinates[a], np.cross(coordinates[b], coordinates[c]))/6
               for face in surface for a,b,c in (face[:3], (face[0], face[2], face[3])))


def shell_surface():
    cross_microns = [(-100.,-70.), (0.,-70.), (0.,-.1), (6.,-.1), (6.,.1),
                     (0.,.1), (0.,70.), (-100.,70.), (-100.,-.1), (-100.,.1)]
    outline = (0,1,2,3,4,5,6,7,9,8)
    cap = [(0,1,2,8), (8,2,5,9), (9,5,6,7), (2,3,4,5)]
    faces = [tuple(reversed(s)) for s in cap]
    faces += [tuple(i+10 for i in s) for s in cap]
    faces += [(a,b,b+10,a+10) for a,b in zip(outline,outline[1:]+outline[:1])]
    xyz = np.array([(x,y,z) for z in (-100.,100.) for x,y in cross_microns])*1e-6
    directed = Counter((a,b) for face in faces for a,b in zip(face,face[1:]+face[:1]))
    assert len(faces) == 18 and max(directed.values()) == 1
    assert set(directed) == {(b,a) for a,b in directed}
    assert math.isclose(volume(faces, xyz), V0, rel_tol=1e-14)
    moved = xyz.copy()
    moved[[4,14],1] += STROKES[2][1]
    assert math.isclose(volume(faces, moved)-V0, W*L*STROKES[2][1]/2, rel_tol=1e-9)
    return faces, xyz


def write_control(faces, xyz):
    lines = ["FINISH", "/PREP7", "ALLSEL,ALL", "ET,242,HSFLD242", "TB,FLUID,242,1,81,PVDATA", "TBTEMP,22"]
    for p in range(81325,121326,500):
        dv = (1-GAS)*math.expm1(-(p-P0)/K) - GAS*(p-P0)/p
        lines.append(f"TBPT,,{p},{V0*(1+dv):.16e}")
    lines.extend(("R,242,101325", f"N,{Q},-5e-5,0,0", "TYPE,242", "MAT,242", "REAL,242"))
    lines += [f"N,{i},{x:.16e},{y:.16e},{z:.16e}" for i,(x,y,z) in zip(IDS, xyz)]
    for f in faces:
        record = ",".join(str(IDS[i]) for i in f)
        lines.extend((f"E,{record},", f"EMORE,{Q}"))
    lines.extend(("FINISH", "/SOLU", "ANTYPE,STATIC", "NLGEOM,ON", "NROPT,FULL", "EQSLV,SPARSE", "KBC,0",
                  "AUTOTS,OFF", "NSUBST,40,40,40", "NEQIT,15", "OUTRES,ALL,ALL",
                  f"BF,{Q},TEMP,22", f"CNVTOL,DVOL,{V0:.16e},1e-8,2,1e-23",
                  "CNVTOL,HDSP,101325,1e-8,2,0.1", "CNVTOL,F,0.001,1e-6,2,1e-12"))
    lines.append(f"*DIM,SLITMOVE,TABLE,{len(STROKES)},1,1,TIME")
    for i, (time, stroke) in enumerate(STROKES,1):
        lines.extend((f"SLITMOVE({i},0)={time:.16e}",f"SLITMOVE({i},1)={stroke:.16e}"))
    lines.extend(("NSEL,S,NODE,,1,20", "D,ALL,ALL,0", "NSEL,S,NODE,,101,120", "D,ALL,ALL,0", "ALLSEL,ALL"))
    lines.extend(("D,105,UY,%SLITMOVE%", "D,115,UY,%SLITMOVE%", "TIME,1.0"))
    sw("SEALED_SLIT_COMMAND.inp", "\n".join(lines)+"\n")


def write_post():
    lines = ["FINISH", "/POST1", "FILE,file,rst", "ALLSEL,ALL", "SET,FIRST", "*GET,nsets,ACTIVE,0,SET,NSET",
             "ESEL,S,TYPE,,242", "*GET,firstfluid,ELEM,0,NUM,MIN", "*CFOPEN,sealed_slit_native,csv", "*VWRITE",
             "('set,time,pressure_gauge_pa,volume_m3,volume0_m3,mass_kg,stroke_m,tip_reaction_N,mass_flow_kg_s')",
             "*DO,j,1,nsets", "*IF,j,GT,1,THEN", "SET,NEXT", "*ENDIF", "ETABLE,ERAS", "ETABLE,fv,NMISC,3",
             "ETABLE,fmass,NMISC,4", "ETABLE,fmflo,NMISC,5", "ETABLE,fvo,NMISC,6", "*GET,t,ACTIVE,0,SET,TIME",
             "*GET,p,NODE,121,HDSP", "*GET,v,ELEM,firstfluid,ETAB,fv", "*GET,vb,ELEM,firstfluid,ETAB,fvo",
             "*GET,m,ELEM,firstfluid,ETAB,fmass", "*GET,mf,ELEM,firstfluid,ETAB,fmflo", "*GET,uy,NODE,105,U,Y",
             "*GET,fy1,NODE,105,RF,FY", "*GET,fy2,NODE,115,RF,FY", "fy=fy1+fy2",
             "*VWRITE,j,t,p,v,vb,m,uy,fy,mf", "(F5.0,8(',',ES22.14))", "*ENDDO", "*CFCLOS", "ALLSEL,ALL", "SET,LAST", "FINISH"]
    sw("SEALED_SLIT_READBACK.inp", "\n".join(lines)+"\n")


def main():
    assert not (HERE / "FROZEN_NATIVE_ACCEPTANCE.json").exists()
    parent = json.loads((V11 / "MATERIAL_FRACTURE_TRACEABILITY.json").read_text(encoding="utf8"))
    core = parent["liquid_core_evidence"]
    assert (core["conditional_model_initial_pressure_Pa"], core["conditional_model_gas_volume_fraction"],
            parent["retained_model_assignments"]["core_compressibility_bulk_modulus_Pa"]) == (P0,GAS,K)
    source = COUPON / "inter204_support.cdb"
    prior = json.loads((COUPON / "INTER204_VERIFICATION_PLAN.json").read_text(encoding="utf8"))
    assert prior["hashes"][source.name] == digest(source)
    copyfile(source, HERE / "fixture_import.cdb")
    faces, xyz = shell_surface()
    write_control(faces, xyz)
    write_post()
    plan = {"status":"FROZEN_BEFORE_NATIVE_RESULTS", "label":"Manufactured sealed blind slit pressure and work",
            "gate_scope":"Uniform-pressure fixed-topology closed cavity with prescribed walls and a finite starting slit. No fracture, physical wetting or G01 production admission.",
            "fixture":{"reservoir_m":[100e-6,140e-6,W],"slit_length_m":L,"slit_width_m":W,"initial_aperture_m":GAP,
                       "reference_volume_m3":V0,"face_count":len(faces),"tip_dV_dStroke_m2":W*L/2.,
                       "tip_nodes":[105,115],"hydrostatic_pressure_node":Q, "oriented_surface_face_nodes":[[IDS[i] for i in f] for f in faces]},
            "eos":{"absolute_reference_pressure_Pa":P0,"isothermal_initial_gas_volume_fraction":GAS,"liquid_bulk_modulus_Pa":K,
                   "source_sha256":digest(V11 / "MATERIAL_FRACTURE_TRACEABILITY.json")},
            "states":{"substeps":40,"stroke_path_time_nm":[[t,u*1e9] for t,u in STROKES]},
            "limits":{"zero_flow_abs_max_kg_s":1e-18,"relative_native_mass_drift":1e-8,
                      "reference_native_volume_relative_error":1e-6,"delta_volume_relative_error_vs_exact_max_abs_delta":1e-4,
                      "pressure_max_absolute_EOS_error_Pa":10.,"reaction_relative_max_error_vs_peak_gauge_force":.01,
                      "work_branch_relative_error_vs_gauge_potential":.015,"closed_cycle_work_relative_to_peak_gauge_potential":.01,
                      "max_native_solver_errors":0},
            "hashes":{name:digest(HERE/name) for name in ("fixture_import.cdb","SEALED_SLIT_COMMAND.inp","SEALED_SLIT_READBACK.inp")}}
    sw("FROZEN_NATIVE_ACCEPTANCE.json", json.dumps(plan,indent=2)+"\n")


if __name__ == "__main__":
    main()
