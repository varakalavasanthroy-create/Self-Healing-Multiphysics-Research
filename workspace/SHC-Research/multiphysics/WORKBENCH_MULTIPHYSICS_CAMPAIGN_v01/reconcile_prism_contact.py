"""Recover point-contact status and projected force from ECT and ENF records."""
import csv
import json
from pathlib import Path

from ansys.mapdl import reader
import numpy as np

here = Path(__file__).resolve().parent
old = here.parent/"v20261118_06C6/NATIVE/PRISM_H3_OPEN"
wb = here.parent/"v20261118_06C7_Workbench/Stage6_Mechanical_files/dp0/SYS-3/MECH"

def native_records(path,kind):
    rst = reader.read_binary(path)
    if rst.time_values[-1] != 3.0:
        raise ValueError("Wrong terminal result time")
    ids, arrays, nodes = rst.element_solution_data(rst.nsets-1,kind)
    return {int(e):(a,n) for e,a,n in zip(ids,arrays,nodes) if a is not None}

def contact_id_by_node(records, first, last):
    matches = [(int(n[0]),(e,a)) for e,(a,n) in records.items() if first<=e<=last and len(n)==1]
    if len(matches)!=342 or len(dict(matches))!=342:
        raise ValueError("Incomplete or ambiguous point contact")
    return dict(matches)

ect_old = contact_id_by_node(native_records(old/"case.rst","ECT"),15877,16218)
ect_new = contact_id_by_node(native_records(wb/"file.rst","ECT"),20089,20430)
enf_old = native_records(old/"case.rst","ENF")
enf_new = native_records(wb/"file.rst","ENF")
rows = []
with (old/"PAIR_FIELDS.csv").open() as f:
    for baseline in csv.DictReader(f):
        node = int(baseline["lower"])
        e0, contact0 = ect_old[node]
        e1, contact1 = ect_new[node]
        sign = float(baseline["native_pene_nm"])
        status0 = int(baseline["native_state"])
        if int(contact0[0]) != status0 or not np.isclose(contact0[6]*1e9,sign,atol=1e-9,rtol=1e-8):
            raise ValueError("ECT slots do not reproduce the native reference")
        # The independently verified point-contact force is almost along +Y.
        # ENF first node has a negative Y force on the lower body.
        expected = float(baseline["native_nodal_force_N"])
        old_projected = float(-enf_old[e0][0][1]*1e6) if e0 in enf_old else 0.
        new_projected = float(-enf_new[e1][0][1]) if e1 in enf_new else 0.
        if abs(old_projected-expected) > max(1e-12,1e-4*abs(expected)):
            raise ValueError("ENF normal projection does not match archived EMS")
        status1=int(contact1[0])
        if status0 != status1 or (status1>=2 and e1 not in enf_new):
            raise ValueError("Point contact active sets differ or active ENF is missing")
        rows.append(dict(lower=node,upper=int(baseline["upper"]),x_mm=float(baseline["x_mm"]),
              z_mm=float(baseline["z_mm"]),mechanical_contact_element=e1,status=status1,
              new_signed_penetration_nm=float(contact1[6]*1e6),old_signed_penetration_nm=sign,
              reference_gap_nm=float(baseline["reference_open_nm"]),
              archived_EMS_force_N=expected,archived_ENF_minus_y_N=old_projected,
              new_ENF_minus_y_N=new_projected,
              reconstructed_nodal_basis_pressure_Pa=new_projected/float(baseline["node_area_m2"])))

result = {
    "new_native_closed_contact_points":sum(r["status"]>=2 for r in rows),
    "new_projected_contact_force_N":sum(r["new_ENF_minus_y_N"] for r in rows),
    "archived_projected_contact_force_N":sum(r["archived_ENF_minus_y_N"] for r in rows),
    "archived_native_EMS_normal_force_N":sum(r["archived_EMS_force_N"] for r in rows),
    "new_projected_force_on_positive_reference_gap_N":sum(r["new_ENF_minus_y_N"] for r in rows if r["reference_gap_nm"]>1e-7),
    "max_open_signed_penetration_nm":max(0.,max(r["new_signed_penetration_nm"] for r in rows)),
    "max_native_match_signed_penetration_difference_nm":max(abs(r["new_signed_penetration_nm"]-r["old_signed_penetration_nm"]) for r in rows),
    "maximum_native_signed_gap_nm":-min(r["new_signed_penetration_nm"] for r in rows),
    "threshold_total_remaining_force_N":1e-5,
    "scope":"Same H3 terminal state. ECT status and signed penetration reconciled to old EMN. ENF global -Y contact projection qualified against old EMS. Reconstructed nodal force per basis area is not a continuous pressure.",
}
result["perimeter_residual_screen"]="REJECTED" if result["new_projected_contact_force_N"]>1e-5 else "PASS"
with (here/"PRISM_NATIVE_TERMINAL_CONTACT.csv").open("x",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
with (here/"PRISM_NATIVE_TERMINAL_CONTACT.json").open("x") as f:
    json.dump(result,f,indent=2)
print(json.dumps(result,indent=2))
