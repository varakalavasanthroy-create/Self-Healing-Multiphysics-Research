"""Verify the native L1 equilibria and compare energy, half-work and mesh sensitivity."""
import argparse
import csv
import json

import numpy as np
from ansys.dpf import core as dpf
from ansys.mapdl import reader

from prepare_area_v05 import BASE, CASE, HERE, V04, Trace, digest


def pair(case_less, case_more, fixed, plan):
    area = case_more["measured_one_face_area_m2"] - case_less["measured_one_face_area_m2"]
    assert area > 0
    native_G = (case_less["total_energy_J"] - case_more["total_energy_J"]) / area
    work_G = (case_less["reaction_half_work_J"] - case_more["reaction_half_work_J"]) / area
    difference = abs(native_G-work_G)/abs(native_G)
    agreement = abs(native_G-fixed)/abs(fixed)
    finest_to_coarse = abs(native_G-plan["L0_native_reference_J_m2"])/abs(native_G)
    return {"advance_nm": abs(case_more["amplitude_m"])*1e9, "one_face_delta_area_m2": area,
            "native_stationary_window_G_J_m2": native_G,
            "reaction_half_work_G_J_m2": work_G, "fixed_field_G_J_m2": fixed,
            "native_vs_half_work_relative": difference, "native_vs_fixed_field_relative": agreement,
            "native_finest_to_L0_200nm_relative": finest_to_coarse,
            "same_amplitude_mesh_comparison": np.isclose(abs(case_more["amplitude_m"]), .2e-6, rtol=0., atol=1e-15).item()}


def main(primary_only):
    plan = json.loads((HERE/"G01_L1_AREA_PLAN.json").read_text())
    trace = Trace(BASE/CASE[1], 1)
    native_project = HERE/"G01_Mode_I_V05_files"/"dp0"
    matched = np.loadtxt(V04/"G01_PHYSICAL_GAP_L1_PROJECTION.csv", delimiter=",",
                         skiprows=1, usecols=(0,1))
    matched = matched[matched[:,0] < trace.front_x-.23e-6]
    server = dpf.start_local_server(ansys_path=r"C:\Program Files\ANSYS Inc\v261",
                                    config=dpf.AvailableServerConfigs.InProcessServer, as_global=False)
    rows = []
    cases = plan["cases"][:2] if primary_only else plan["cases"]
    for case in cases:
        staged, = native_project.rglob(case["deck"])
        assert digest(staged) == case["sha256"]
        site = staged.parent
        native = site/(case["job"]+".rst")
        doc = site/"workbench_main.out"
        out = doc.read_text(errors="replace")
        assert "*** ERROR ***" not in out and "RUN COMPLETED" in out and "SOLUTION CONVERGED AFTER" in out
        assert "out-of-core memory mode" in out.lower()
        rst = reader.read_binary(native)
        assert np.array_equal(rst.time_values, [1.])
        assert np.array_equal(rst.mesh.ekey, [[1,187],[2,242]])
        assert np.array_equal(np.sort(rst.mesh.nnum),np.arange(1,plan["solid_node_count"]+2))
        model = dpf.Model(str(native),server=server)
        field = model.results.displacement.on_time_scoping([1]).eval()[0]
        u = np.full((plan["solid_node_count"]+2,3), np.nan)
        u[field.scoping.ids] = field.data
        x = np.full_like(u,np.nan)
        x[rst.mesh.nnum] = rst.mesh.nodes
        combined = u[1:-1]+x[1:-1]-trace.xyz
        assert np.isfinite(combined).all()
        gap, _, _ = trace.state(combined, matched, 1.)
        assert gap["continuum_guarded_nonnegative"] and gap["physical_sample_negative_count"] == 0
        rf, ids, dof = rst.nodal_reaction_forces(0)
        axial = dof == 2
        bcs = u[ids[axial],1]
        assert np.all((abs(bcs) < 2e-15) | (abs(abs(bcs)-5e-9) < 2e-15))
        w = float(np.dot(rf[axial],bcs))/2
        energy = np.genfromtxt(site/"area_energy.csv", delimiter=",", names=True)
        pressure = float(energy["pressure_Pa"])
        solid = float(energy["solid_energy_J"])
        fluid = plan["core_volume_m3"]*pressure**2/(2*plan["core_bulk_modulus_Pa"])
        total = solid+fluid
        artifacts = (native, doc, site/"area_energy.csv", site/(case["job"]+".mntr"))
        rows.append({**case, "terminal_opening": gap, "native_solid_energy_J": solid,
                     "native_core_pressure_Pa": pressure, "cavity_energy_J": fluid,
                     "total_energy_J": total, "reaction_half_work_J": w, "net_axial_force_N": float(sum(rf[axial])),
                     "elastic_storage_half_work_relative": abs(total-w)/total,
                     "native_warnings": out.count("*** WARNING ***"),
                     "sha256": {f.relative_to(HERE).as_posix(): digest(f) for f in artifacts}})
        del field, model, rst
    assert len(rows) in (2,4)
    with (V04/"G01_VIRTUAL_CRACK_AREA.csv").open(encoding="utf8",newline="") as stream:
        older = list(csv.DictReader(stream))
    checks = []
    for i in range(0,len(rows),2):
        a,b = rows[i:i+2]
        fixed = next(float(row["negative_energy_derivative_J_m2"]) for row in older
                     if row["mesh_level"]=="1" and float(row["advance_amplitude_m"])==b["amplitude_m"])
        checks.append(pair(a,b,fixed,plan))
    finite = None
    if len(checks)==2:
        finite = abs(checks[1]["native_stationary_window_G_J_m2"]-checks[0]["native_stationary_window_G_J_m2"]) / abs(checks[1]["native_stationary_window_G_J_m2"])
    small_values = [item[key] for item in checks for key in ("native_vs_half_work_relative", "native_vs_fixed_field_relative")]
    small_values.append(checks[0]["native_finest_to_L0_200nm_relative"])
    if finite is not None:
        small_values.append(finite)
    result = {"frozen_relative_limit": plan["frozen_diagnostics"]["relative_limit"],
              "stationary_window_diagnostic": ("PASS" if max(small_values) <= plan["frozen_diagnostics"]["relative_limit"] else "REJECTED"),
              "matches":checks, "mesh_reference_L0_J_m2":plan["L0_native_reference_J_m2"],
              "amplitude_relative_difference":finite, "cases":rows,
              "scope": "Epoxy-only crack-front weighting with 25 µm axial half-width at center. Fixed imposed boundary displacements and sealed coupled cavity. Reaction half-work is an independent low-nonlinearity check.",
              "limitations": "Two native mesh levels, a single stationary window, and no constitutive propagation calibration."}
    output = "G01_L1_NATIVE_AREA_PRIMARY" if primary_only else "G01_L1_NATIVE_AREA"
    with (HERE/(output+".json")).open("x",encoding="utf8") as stream:
        json.dump(result,stream,indent=2)
    with (HERE/(output+".csv")).open("x",encoding="utf8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(checks[0]))
        writer.writeheader()
        writer.writerows(checks)
    print(json.dumps({key: value for key,value in result.items() if key!="cases"},indent=2))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--primary-only",action="store_true")
    main(parser.parse_args().primary_only)
