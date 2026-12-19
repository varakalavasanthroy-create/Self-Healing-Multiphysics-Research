"""Read the re-equilibrated G01 area difference and check that both cracks stay open."""
import json

import numpy as np
from ansys.dpf import core as dpf
from ansys.mapdl import reader

from gap_common_projection import BASE, CASE, HERE, Trace, sha


def main():
    plan = json.loads((HERE / "G01_NATIVE_AREA_PLAN.json").read_text())
    jf = json.loads((HERE / "G01_LOCAL_DOMAIN_J.json").read_text())
    j0 = next(row["J_order7_J_m2"] for row in jf["z0_25um_profiles"]
              if row["mesh_level"] == 0 and row["radial_support_um"] == 5.25)
    virtual = np.genfromtxt(HERE / "G01_VIRTUAL_CRACK_AREA.csv", delimiter=",", names=True)
    fixed_g = float(virtual[(virtual["mesh_level"] == 0) &
                           (virtual["advance_amplitude_m"] == 2e-7)]["negative_energy_derivative_J_m2"][0])
    trace = Trace(BASE / CASE[0], 0)
    projected = np.loadtxt(HERE / "G01_PHYSICAL_GAP_L0_PROJECTION.csv", delimiter=",", skiprows=1, usecols=(0, 1))
    projected = projected[projected[:, 0] < trace.front_x - .23e-6]
    source_volume = json.loads((HERE / "MATLAB_V04_RESULTS.json").read_text())[
        "G01_native_geometry_cavity_checks"][0]["initial_volume_m3"]
    server = dpf.start_local_server(ansys_path=r"C:\Program Files\ANSYS Inc\v261",
                                    config=dpf.AvailableServerConfigs.InProcessServer, as_global=False)
    rows = []
    native_project = HERE / "G01_V04_Energy_Check_files" / "dp0"
    for variant in plan["cases"]:
        staged, = native_project.rglob(variant["deck"])
        assert sha(staged) == variant["sha256"]
        folder = staged.parent
        native = folder / f"g01_{variant['label']}.rst"
        out = folder / "workbench_main.out"
        monitor = folder / f"g01_{variant['label']}.mntr"
        log = out.read_text(errors="replace")
        assert "*** ERROR ***" not in log and "RUN COMPLETED" in log and "SOLUTION CONVERGED AFTER" in log
        rst = reader.read_binary(native)
        assert np.array_equal(rst.time_values, [1.])
        assert np.array_equal(rst.mesh.ekey, [[1,187], [2,242]])
        model = dpf.Model(str(native), server=server)
        dpf_field = model.results.displacement.on_time_scoping([1]).eval()[0]
        u = np.full((len(trace.xyz)+2,3),np.nan)
        u[dpf_field.scoping.ids] = dpf_field.data
        coords = np.full_like(u, np.nan)
        coords[rst.mesh.nnum] = rst.mesh.nodes
        total_displacement = u[1:-1] + coords[1:-1] - trace.xyz
        assert np.isfinite(total_displacement).all()
        gap, _, _ = trace.state(total_displacement, projected, 1.)
        assert gap["continuum_guarded_nonnegative"] and gap["physical_sample_negative_count"] == 0
        f, n, dof = rst.nodal_reaction_forces(0)
        axial = dof == 2
        work = float(np.dot(f[axial], u[n[axial], 1])) / 2
        energy = np.genfromtxt(folder / "area_energy.csv", delimiter=",", names=True)
        fluid = source_volume * float(energy["pressure_Pa"])**2 / (2*1.5e9)
        combined = float(energy["solid_energy_J"]) + fluid
        rows.append({**variant, "native_solid_energy_J": float(energy["solid_energy_J"]),
                     "core_pressure_increment_Pa": float(energy["pressure_Pa"]),
                     "core_elastic_energy_J": fluid, "total_energy_J": combined,
                     "reaction_half_work_J": work, "relative_work_energy_difference": abs(work-combined)/combined,
                     "native_open_gap_certificate": gap, "arrays": {
                         path.relative_to(HERE).as_posix(): sha(path) for path in (native,out,monitor)},
                     "warnings_count": log.count("*** WARNING ***")})
    less, more = rows
    area = more["one_face_crack_area_m2"] - less["one_face_crack_area_m2"]
    g = (less["total_energy_J"] - more["total_energy_J"]) / area
    work_g = (less["reaction_half_work_J"] - more["reaction_half_work_J"]) / area
    match = abs(g/fixed_g - 1)
    result = {
        "cases": rows, "delta_crack_area_m2": area, "re_equilibrated_native_G_J_m2": g,
        "reaction_half_work_G_J_m2": work_g, "fixed_field_FEM_G_J_m2": fixed_g,
        "volume_domain_J_J_m2": j0, "native_vs_fixed_field_relative": match,
        "native_vs_half_work_relative": abs(g-work_g)/abs(g),
        "frozen_internal_diagnostic_outcome": "PASS" if match <= .05 else "REJECTED",
        "scientific_scope": ("One central amplitude on the coarse mesh. This is a window-weighted stationary "
                             "energy derivative under fixed prescribed displacement. It does not identify a local "
                             "stress intensity factor, physical crack response or calibration."),
    }
    with (HERE / "G01_NATIVE_AREA_CROSSCHECK.json").open("x", encoding="utf8") as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
