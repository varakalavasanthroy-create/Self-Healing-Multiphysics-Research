
"""Prepare the bounded native Mechanical P-V candidate from the archived G01 mesh and MATLAB EOS."""
import csv
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
V08=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08")
ARCHIVE=V08/"G01_Mode_I_V08.wbpz"
SOURCE=V08/"mechanical_cavity_template.inp"

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def save(path, data):
    with path.open("x",encoding="utf-8",newline="\n") as f:
        f.write(data)

index={x["path"]:x["sha256"] for x in load(V08/"NATIVE_MANIFEST.json")["files"]}
for f in (ARCHIVE,V08/"G01_L0_native_solids.cdb"):
    assert digest(f)==index[f.relative_to(HERE.parents[1]).as_posix()]
with ZipFile(V08/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip") as z:
    hashes=json.loads(z.read("PACKAGE_SHA256.json"))
    assert digest(SOURCE)==hashes[SOURCE.name]
with ZipFile(ARCHIVE) as z:
    target,= [name for name in z.namelist() if name.endswith("/G01_L0_native_solids.cdb")]
    raw=z.read(target)
mesh=HERE/"G01_L0_native_solids.cdb"
assert hashlib.sha256(raw).hexdigest()==digest(V08/mesh.name)
if mesh.exists():
    assert mesh.read_bytes()==raw
else:
    with mesh.open("xb") as out:
        out.write(raw)
oracle=load(HERE/"MATLAB_V09_CAVITY_RESULTS.json")
v0=oracle["volume_m3"]
p0=oracle["native_candidate_initial_absolute_Pa"]
native=oracle["native_candidate_rows_u_Pabs_dP_VoverV0"]
assert p0==101325 and len(native)==5 and native[-1][0]>49.99e-9
with (HERE/"MATLAB_PVDATA.csv").open(newline="") as f:
    table=[(float(a["absolute_pressure_Pa"]),float(a["total_volume_m3"])) for a in csv.DictReader(f)]
assert len(table)<=100 and all(p1<p2 and v1>v2 for (p1,v1),(p2,v2) in zip(table,table[1:]))
assert any(p==p0 and abs(v/v0-1)<1e-13 for p,v in table)
base=SOURCE.read_text().replace("! @V08_SHELL_SCOPE@","ESEL,S,MAT,,2")
base=base.replace("! V08 Coupled liquid cavity. Mechanical adds the solve command.","! V09 conditional homogeneous pressure-volume law. Action and readback in native Mechanical.")
base=base.replace("ET,20001,HSFLD242","ET,3,HSFLD242")
base=base.replace("TB,FLUID,20001,,,,LIQUID\nTBDATA,1,1.5E9,0,970",
    "\n".join([f"TB,FLUID,3,1,{len(table)},PVDATA","TBTEMP,22"] +
              [f"TBPT,,{p:.16e},{v:.16e}" for p,v in table] +
              [f"MP,DENS,3,{oracle['native_candidate_density_kg_m3']:.12g}",
               "MP,REFT,3,22",f"R,3,{p0:.12g}"]))
base=base.replace("TYPE,20001\nMAT,20001","TYPE,3\nMAT,3\nREAL,3")
base=base.replace("ESEL,S,TYPE,,20001","ESEL,S,TYPE,,3")
base=base.replace("NROPT,MODI","NROPT,FULL")
assert "PVDATA" in base and "ET,20001," not in base and "TB,FLUID,20001," not in base and "TB,FLUID,3,1" in base
pre,loads=base.split("\nD,",1)
support=[line for line in ("D,"+loads).splitlines() if line.startswith("D,")]
assert len(support)==20586
def displacement(line, reference):
    cmd,nid,dof,val=line.split(",")
    amp=float(val)*(5 if not reference else 0)
    return f"{cmd},{nid},{dof},{amp:.17e}"
controls=[f"CNVTOL,DVOL,{v0:.16e},5e-7,2,1e-22",
          f"CNVTOL,HDSP,{p0:.10g},1e-6,2,1", "CNVTOL,F,.05,1e-5,2,1e-12","LNSRCH,ON"]
control_tail=["KBC,0","AUTOTS,OFF"]
prefix="\n".join([pre,"BF,155242,TEMP,22",*controls])
first="\n".join([prefix,*[displacement(s,True) for s in support],*control_tail,"NSUBST,1,1,1",""])
last="\n".join(["! 50 nm prescribed separation; isolated reference state is previous load step.",
    *[displacement(s,False) for s in support],*control_tail,"NSUBST,4,4,4","OUTRES,ALL,ALL",""])
post="""
FINISH
/POST1
FILE,file,rst
ALLSEL,ALL
SET,FIRST
*GET,v09count,ACTIVE,0,SET,NSET
ESEL,S,TYPE,,3
*GET,v09eid,ELEM,0,NUM,MIN
*CFOPEN,v09_hydro_readback,csv
*VWRITE
('set,time,hdsp_Pa,current_volume_m3,original_volume_m3,fluid_mass_kg')
*DO,v09i,1,v09count
*IF,v09i,GT,1,THEN
SET,NEXT
*ENDIF
ETABLE,ERAS
ETABLE,v09vol,NMISC,3
ETABLE,v09mass,NMISC,4
ETABLE,v09orig,NMISC,6
*GET,v09t,ACTIVE,0,SET,TIME
*GET,v09p,NODE,155242,HDSP
*GET,v09v,ELEM,v09eid,ETAB,v09vol
*GET,v09vr,ELEM,v09eid,ETAB,v09orig
*GET,v09m,ELEM,v09eid,ETAB,v09mass
*VWRITE,v09i,v09t,v09p,v09v,v09vr,v09m
(F5.0,5(',',ES22.14))
*ENDDO
*CFCLOS
ALLSEL,ALL
SET,LAST
FINISH
"""
for name,value in [("g01_v09_pv_reference.inp",first),("g01_v09_pv_load.inp",last),("g01_v09_hydro_post.inp",post)]:
    save(HERE/name,value)
result={"geometry_id":"G01_C01_M1","model_id":"G01_L0_PV_100PPM_ISOTHERMAL",
        "absolute_initial_pressure_Pa":p0,"isothermal_temperature_C":22,
        "conditional_initial_gas_volume_fraction":1e-4,
        "surface_tension_scope":"Common mean pressure approximation ignoring meniscus curvature, dissolution and gas exchange.",
        "assumed_reference_stress":"Matched atmospheric fluid and external reference at geometry start. Structural traction treats the increment only.",
        "native_nominal_total_volume_m3":v0,"table_points":len(table),
        "steps":{"step_1_time_s":0.1,"step_1_support_separation_m":0,
                 "step_2_end_time_s":1.0,"step_2_support_separation_m":5e-8,"step_2_substeps":4},
        "predeclared_acceptance":{"initial_hdsp_absolute_max_Pa":100,
                 "native_minus_matlab_delta_pressure_abs_max_Pa":150,
                 "relative_cavity_volume_increment_error_max":0.01,
                 "relative_fluid_inventory_error_max":1e-6,
                 "gap":"Saved crack faces pass continuous signed projected bounds.",
                 "relative_external_work_energy_max":0.005,
                 "actual_positive_pressure_screen_min_Pa":30000},
        "scope":"Numerical constitutive transfer and fixed-crack response only. No fracture growth or cavitation.",
        "verified_source_archive_sha256":digest(ARCHIVE),
        "required_original_cdb_sha256":digest(mesh),
        "snippet_sha256":{f.name:digest(f) for f in HERE.glob("g01_v09_*.inp")},
        "matlab_results_sha256":digest(HERE/"MATLAB_V09_CAVITY_RESULTS.json")}
save(HERE/"MECHANICAL_V09_PLAN.json",json.dumps(result,indent=2)+"\n")
