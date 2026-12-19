"""Read the Workbench-native coupled result and check reaction work and gap fields."""
import csv
import argparse
import hashlib
import json
from pathlib import Path

from ansys.dpf import core as dpf
from ansys.mapdl import reader
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
NATIVE = HERE / "G01_Mode_I_V04_files/dp0/APDL/ANSYS"
RST = NATIVE / "g01v04.rst"


def main(suffix):
    result = reader.read_binary(RST)
    assert np.array_equal(result.time_values, [.25, .5, .75, 1.])
    assert np.array_equal(result.mesh.ekey, [[1, 187], [2, 242]])
    native_sets = np.genfromtxt(NATIVE / "path_state.csv", delimiter=",", names=True)
    gap = np.loadtxt(NATIVE / "gap_history.csv", delimiter=",", skiprows=1)
    volume = json.loads((HERE / "MATLAB_V04_RESULTS.json").read_text())[
        "G01_native_geometry_cavity_checks"][0]["initial_volume_m3"]
    bulk = 1.5e9
    server = dpf.start_local_server(ansys_path=r"C:\Program Files\ANSYS Inc\v261",
                                    config=dpf.AvailableServerConfigs.InProcessServer, as_global=False)
    model = dpf.Model(str(RST), server=server)
    node = result.mesh.nnum
    # From the verified native N,155242 pressure-node record. DPF can expose
    # a pseudo-displacement there, so it is outside the physical field scope.
    solid_node = node[node != 155242]
    xyz = np.full((int(node.max()) + 1, 3), np.nan)
    xyz[node] = result.mesh.nodes
    u = np.full(xyz.shape, np.nan)
    rows = []
    previous_force = 0.
    previous_time = 0.
    work = 0.
    for index, state in enumerate(native_sets, 1):
        time = float(state["time"])
        field = model.results.displacement.on_time_scoping([index]).eval()[0]
        u.fill(np.nan)
        u[field.scoping.ids] = field.data
        subset = gap[gap[:, 0] == index]
        residue = float(np.max(np.abs(u[subset[:, 2].astype(int)] - subset[:, 3:])))
        assert residue < 2e-15
        rf, support, dof = result.nodal_reaction_forces(index - 1)
        axial = (dof == 2)
        far = np.isclose(np.abs(u[support, 1]), 5e-9 * time, rtol=1e-7, atol=1e-16)
        positive = axial & far & (u[support, 1] > 0)
        negative = axial & far & (u[support, 1] < 0)
        assert np.count_nonzero(positive) and np.count_nonzero(negative)
        assert np.all(np.abs(u[support[axial & ~far], 1]) < 1e-15)
        top = float(rf[positive].sum())
        bottom = float(rf[negative].sum())
        force = 0.5 * (top - bottom)
        work += 0.5 * (force + previous_force) * 1e-8 * (time - previous_time)
        previous_force, previous_time = force, time
        pressure = float(state["core_pressure_Pa"])
        fluid = volume * pressure**2 / (2 * bulk)
        elastic = float(state["solid_energy_J"]) + fluid
        assert np.isfinite(u[solid_node]).all()
        rows.append({"solver_time": time, "top_axial_reaction_N": top,
                     "bottom_axial_reaction_N": bottom,
                     "net_axial_reaction_N": float(rf[axial].sum()),
                     "external_prescribed_displacement_work_J": work,
                     "solid_energy_J": float(state["solid_energy_J"]),
                     "cavity_small_strain_energy_J": fluid,
                     "relative_work_energy_difference": abs(work - elastic) / elastic,
                     "core_pressure_increment_Pa": pressure,
                     "maximum_displacement_m": float(np.linalg.norm(u[solid_node], axis=1).max()),
                     "gap_displacements_max_DPF_vs_POST1_m": residue})
    stress_ids, stress = result.nodal_stress(result.nsets - 1)
    stress = stress[:, :6]
    solid = ((stress_ids != 155242) & np.isfinite(stress).all(axis=1)
             & np.isfinite(u[stress_ids]).all(axis=1))
    stress_ids, stress = stress_ids[solid], stress[solid]
    xx, yy, zz, xy, yz, xz = stress.T
    von_mises = np.sqrt(0.5 * ((xx - yy)**2 + (yy - zz)**2 + (zz - xx)**2) +
                        3 * (xy**2 + yz**2 + xz**2))
    coord = xyz[stress_ids]
    midplane = np.abs(coord[:, 2]) <= 2e-6
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.8), layout="constrained")
    fields = (np.linalg.norm(u[stress_ids], axis=1) * 1e9, von_mises * 1e-6)
    for ax, values, title, unit in zip(axes, fields, ("Total displacement", "Nodal von Mises stress"),
                                      ("nm", "MPa")):
        points = ax.scatter(coord[midplane, 0] * 1e6, coord[midplane, 1] * 1e6,
                            c=values[midplane], cmap="viridis", s=4, rasterized=True)
        fig.colorbar(points, ax=ax, label=unit)
        ax.set(xlabel="x (µm)", ylabel="y (µm)", title=title, aspect="equal")
    fig.suptitle("Coupled G01 Mode I · Native terminal result · |z| ≤ 2 µm")
    fig.savefig(HERE / f"MECH_NATIVE_STRESS_DEFORMATION{suffix}.png", dpi=180)
    plt.close(fig)
    with RST.open("rb") as stream:
        result_hash = hashlib.file_digest(stream, "sha256").hexdigest()
    report = {
        "rst": RST.relative_to(HERE).as_posix(), "sha256": result_hash,
        "element_types": result.mesh.ekey.tolist(), "states": rows,
        "terminal_nodal_von_mises_max_Pa": float(von_mises.max()),
        "stress_plot_scope": "Native nodal averaged stress. This view does not measure a shell-only element peak.",
        "native_core_storage_treatment": "p squared times reference volume over twice bulk modulus",
    }
    with (HERE / f"MECH_NATIVE_POSTPROCESS{suffix}.json").open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)
    with (HERE / f"MECH_NATIVE_LOAD_PATH{suffix}.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suffix",default="_SOLID_NODES")
    main(parser.parse_args().suffix)
