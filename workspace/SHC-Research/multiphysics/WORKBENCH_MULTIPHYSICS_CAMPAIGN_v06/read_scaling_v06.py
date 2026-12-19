"""Read guarded Workbench results and test window-energy scaling."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
from ansys.dpf import core as dpf
from ansys.mapdl import reader

HERE = Path(__file__).resolve().parent
V04 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04")
sys.path.insert(0, str(V04))
from gap_common_projection import BASE, CASE, Trace, sha


def main():
    plan = json.loads((HERE / "G01_SCALING_PLAN.json").read_text())
    trace = Trace(BASE / CASE[0], 0)
    xy = np.loadtxt(V04 / "G01_PHYSICAL_GAP_L0_PROJECTION.csv", delimiter=",",
                    skiprows=1, usecols=(0, 1))
    xy = xy[xy[:, 0] < trace.front_x - .23e-6]
    volume = json.loads((V04 / "MATLAB_V04_RESULTS.json").read_text())[
        "G01_native_geometry_cavity_checks"][0]["initial_volume_m3"]
    server = dpf.start_local_server(ansys_path=r"C:\Program Files\ANSYS Inc\v261",
                                    config=dpf.AvailableServerConfigs.InProcessServer, as_global=False)
    project = HERE / "G01_Mode_I_V06_files" / "dp0"
    cases = {}
    for case in plan["cases"]:
        deck, = project.rglob(case["deck"])
        assert sha(deck) == case["sha256"]
        native = deck.parent / (case["job"] + ".rst")
        energy = deck.parent / "scaled_energy.csv"
        output = deck.parent / "workbench_main.out"
        monitor = deck.parent / (case["job"] + ".mntr")
        log = output.read_text(errors="replace")
        assert "*** ERROR ***" not in log and "RUN COMPLETED" in log
        assert log.count("SOLUTION CONVERGED AFTER") >= 2
        rst = reader.read_binary(native)
        assert np.array_equal(rst.time_values, [.5, 1.])
        assert np.array_equal(rst.mesh.ekey, [[1, 187], [2, 242]])
        model = dpf.Model(str(native), server=server)
        x = np.full((len(trace.xyz) + 2, 3), np.nan)
        x[rst.mesh.nnum] = rst.mesh.nodes
        fields = np.genfromtxt(energy, delimiter=",", names=True)
        assert len(fields) == 2 and np.array_equal(fields["time"], rst.time_values)
        states = []
        for i, (t, data) in enumerate(zip(rst.time_values, fields)):
            u = np.full_like(x, np.nan)
            field = model.results.displacement.on_time_scoping([i+1]).eval()[0]
            u[field.scoping.ids] = field.data
            delta = u[1:-1] + x[1:-1] - trace.xyz
            assert np.isfinite(delta).all()
            gap, _, _ = trace.state(delta, xy, t)
            rf, ids, dof = rst.nodal_reaction_forces(i)
            axial = dof == 2
            bc = u[ids[axial], 1]
            assert np.all((abs(bc) < 2e-15) | (abs(abs(bc) - 2.5e-9*t) < 2e-15))
            half_work = float(np.dot(rf[axial], bc)) / 2
            p = float(data["pressure_Pa"])
            solid = float(data["solid_energy_J"])
            cavity = volume*p*p/(2*1.5e9)
            stored = solid+cavity
            states.append(dict(time=float(t), support_separation_nm=float(5*t),
                               pressure_increment_Pa=p, solid_energy_J=solid,
                               cavity_energy_J=cavity, energy_J=stored, half_work_J=half_work,
                               axial_residual_N=float(rf[axial].sum()),
                               axial_reaction_absolute_N=float(abs(rf[axial]).sum()),
                               half_work_relative_error=abs(half_work-stored)/stored, gap=gap))
        cases[case["label"]] = {"states": states, "warnings": log.count("*** WARNING ***"),
                               "warning_headers": [line.strip() for line in log.splitlines()
                                                   if "WARNING" in line][:24],
                               "source_files": {p.relative_to(HERE).as_posix(): sha(p)
                                                for p in (deck, native, output, energy, monitor)}}
        del model, rst, field
    rows = []
    for less, more in zip(cases["less"]["states"], cases["more"]["states"]):
        area = plan["one_face_delta_area_m2"]
        g = (less["energy_J"]-more["energy_J"])/area
        work = (less["half_work_J"]-more["half_work_J"])/area
        ideal = plan["reference_G_10nm_J_m2"]*(less["support_separation_nm"]/10)**2
        rows.append(dict(support_separation_nm=less["support_separation_nm"], native_G_J_m2=g,
                         support_half_work_G_J_m2=work, quadratic_G_J_m2=ideal,
                         relative_quadratic_error=abs(g/ideal-1),
                         relative_half_work_G_error=abs(work/g-1),
                         both_nonnegative=all(s["gap"]["continuum_guarded_nonnegative"]
                            and s["gap"]["physical_sample_negative_count"] == 0 for s in (less, more))))
    limit = plan["frozen_relative_G_quadratic_mismatch"]
    passed = all(row["relative_quadratic_error"] <= limit and
                 row["relative_half_work_G_error"] <= limit and row["both_nonnegative"] for row in rows)
    result = {"coarse_stationary_diagnostic": "PASS" if passed else "REJECTED",
              "scope": "Reduced-load L0 stationary window check with paired prescribed virtual geometries and sealed coupled cavity.",
              "frozen_relative_limit": limit, "V04_G_10nm_J_m2": plan["reference_G_10nm_J_m2"],
              "one_face_delta_area_m2": plan["one_face_delta_area_m2"], "cases": cases, "results": rows}
    with (HERE / "G01_V06_SCALING.json").open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
    with (HERE / "G01_V06_SCALING.csv").open("x", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
