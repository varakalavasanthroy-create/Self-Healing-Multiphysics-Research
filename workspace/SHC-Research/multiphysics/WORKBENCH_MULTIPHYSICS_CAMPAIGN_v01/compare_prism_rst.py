"""Compare the new N-mm Mechanical terminal solution against the H3 reference."""
import csv
import hashlib
import json
from pathlib import Path
import re

from ansys.mapdl import reader
import numpy as np

here = Path(__file__).resolve().parent
old = here.parent/"v20261118_06C6/NATIVE/PRISM_H3_OPEN"
wb = here.parent/"v20261118_06C7_Workbench/Stage6_Mechanical_files/dp0/SYS-3/MECH"
native = wb/"file.rst"
output = (wb/"solve.out").read_text(errors="replace")
if "RUN COMPLETED" not in output or "*** ERROR ***" in output:
    raise ValueError("Mechanical solver did not complete")
raw = reader.read_binary(native)
if not np.isclose(raw.time_values[-1],3.,rtol=0,atol=1e-12):
    raise ValueError("Mechanical result has the wrong terminal time")
index = raw.nsets-1
node_ids, u = raw.nodal_solution(index)
displacement = dict(zip(node_ids,u))
deck = (wb/"ds.dat").read_text(errors="replace")
section = deck.split("type,2\n",1)[1].split("eblock,",1)[0]
cid = {int(n):int(e) for e,n in re.findall(r"(?im)^en,(\d+),(\d+)\s*$",section)}

def records(kind):
    ids, values, _ = raw.element_solution_data(index,kind)
    return {int(e):a for e,a in zip(ids,values) if a is not None}

try:
    emn, ems = records("EMN"), records("EMS")
    missing_misc = None
except ValueError as exc:
    emn, ems = {}, {}
    missing_misc = str(exc)
rows = []
for row in csv.DictReader((old/"PAIR_FIELDS.csv").open()):
    lo, hi = int(row["lower"]), int(row["upper"])
    eid = cid[lo]
    active = int(emn[eid][0]) if eid in emn else None
    if active is not None and active>=2 and eid not in ems:
        raise ValueError("Active contact has no native force record")
    opened = (displacement[hi]-displacement[lo])*1e6
    rows.append(dict(lower=lo,upper=hi,contact_element=eid,x_mm=float(row["x_mm"]),
                z_mm=float(row["z_mm"]),area_m2=float(row["node_area_m2"]),
                native_status=active,normal_force_N=float(ems[eid][0]) if eid in ems else (0 if active is not None else None),
                native_signed_penetration_nm=float(emn[eid][8])*1e6 if eid in emn else None,
                opening_nm=float(opened[1]),sliding_nm=float(opened[0]),tearing_nm=float(opened[2]),
                reference_open_nm=float(row["reference_open_nm"]),old_native_open_nm=float(row["matched_open_nm"])))

def vec(name):
    return np.array([r[name] for r in rows])

weights, exact, got = vec("area_m2"), vec("reference_open_nm"), vec("opening_nm")
def relative(error, ref):
    return float(np.sqrt(np.dot(weights,error**2)/np.dot(weights,ref**2)))

force = vec("normal_force_N")
cfg = json.loads((old/"INPUT.json").read_text())
reactions, nodes, dofs = raw.nodal_reaction_forces(index)
fixed = {tuple(x) for x in cfg["support_DOFS"]}
reaction = np.zeros(3)
for r, n, d in zip(reactions, nodes, dofs):
    if (int(n),int(d)-1) in fixed:
        reaction[int(d)-1] += r
applied = np.array(cfg["applied_forces_N_by_time"])[-1].sum(axis=0)
result = dict(
    provenance="Solved in interactive Mechanical, native RST; reconstructed paired jumps",
    native_result=native.relative_to(here.parent.parent).as_posix(),
    sha256=hashlib.sha256(native.read_bytes()).hexdigest(),
    time=float(raw.time_values[-1]),saved_result_sets=raw.nsets,pairs=len(rows),
    opening_relative_L2=relative(got-exact,exact),
    opening_relative_L2_difference_from_old_result=relative(got-vec("old_native_open_nm"),vec("old_native_open_nm")),
    maximum_opening_nm=float(got.max()), closed_points=int(sum(vec("native_status")>=2)) if emn else None,
    contact_force_N=float(force.sum()) if emn else None,
    positive_reference_gap_contact_force_N=float(force[exact>1e-7].sum()) if emn else None,
    maximum_native_penetration_nm=float(max(0.,max(vec("native_signed_penetration_nm")))) if emn else None,
    support_reaction_N=reaction.tolist(), applied_force_N=applied.tolist(),
    equilibrium_norm_N=float(np.linalg.norm(reaction+applied)),
    warning_banner_count=output.count("*** WARNING ***"),
    residual_force_limit_N=1e-5, opening_relative_L2_limit=0.20,
    residual_force_pass=float(force.sum())<=1e-5 if emn else None,
    missing_contact_record=missing_misc, experimental_validation="NONE",
)
with (here/"PRISM_MECHANICAL_CONTACT_PAIRS.csv").open("x",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
with (here/"PRISM_MECHANICAL_RESULTS.json").open("x") as f:
    json.dump(result,f,indent=2)
print(json.dumps(result,indent=2))
