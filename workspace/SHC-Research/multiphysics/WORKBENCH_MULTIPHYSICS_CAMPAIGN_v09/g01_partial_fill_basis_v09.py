"""Predict stationary partial-fill G01 states from pinned native solid bases."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq


HERE = Path(__file__).resolve().parent
V08 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08")
sys.path.insert(0, str(V08))
from g01_l2_local_fracture import (
    CASE, CORE, LOAD, STAGE, TET10_FACES, discrete_area_derivative, field,
    file_record, front_segments, gradients_and_volume, opening_fit, read_basis,
    reconstruct_trace, weight,
)
from g01_local_diagnostics import VOLUME_RULE


P0 = 101325.
GAS = 1e-4
SEPARATIONS_M = 1e-9 * np.array((0., 12.5, 25., 37.5, 50.))
TEMPERATURE_C = 22.
WINDOW = (5.25e-6, 0., 25e-6)


def mixture_delta(p):
    """Normalized volume increment at fixed gas/liquid masses."""
    gauge = p - P0
    return (1. - GAS)*np.expm1(-gauge/CORE) - GAS*gauge/p


def pressure_at(load_ratio, free_response, compliance):
    def f(p):
        return mixture_delta(p) - free_response*load_ratio - compliance*(p - P0)

    root = (P0 if load_ratio == 0. else
            brentq(f, P0*1e-6, P0, xtol=1e-10, rtol=1e-14))
    residual = abs(f(root))
    assert residual < 1e-14
    return root, residual


def liquid_gas_energy(p, volume_m3):
    """Stored energy with the zero gauge equilibrium as the reference."""
    def integral(x):
        rho_response = (1. - GAS)*np.exp(-(x - P0)/CORE)/CORE + GAS*P0/x**2
        return (x - P0)*rho_response

    return volume_m3*quad(integral, P0, p, epsabs=1e-16, epsrel=1e-12)[0]


def solid_statistics(coordinates, connectivity, epoxy, displacements):
    """Return pointwise maximum of element-mean principal stress and elastic work."""
    matrix = shell = energy = 0.
    for start in range(0, len(connectivity), 16000):
        idx = slice(start, start + 16000)
        local = connectivity[idx]
        E = np.where(epoxy[idx], 3.4e9, 3.12e9)
        nu = np.where(epoxy[idx], .35, .37)
        gradients, volumes = gradients_and_volume(coordinates[local[:, :4]])
        u = displacements[local]
        mean_tensor = field(u, gradients, np.full(4, .25), E, nu)[1]
        principal = np.linalg.eigvalsh(mean_tensor)[:, 2]
        matrix = max(matrix, float(principal[epoxy[idx]].max(initial=0.)))
        shell = max(shell, float(principal[~epoxy[idx]].max(initial=0.)))
        for bary in VOLUME_RULE:
            energy += float(volumes @ field(u, gradients, bary, E, nu)[2])/4.
    return matrix, shell, energy


def v08_volume_readback():
    """Verify original volume through native HSFLD242 EMN records in the old RST."""
    from ansys.mapdl import reader

    readback = json.loads((V08 / "MECHANICAL_V08_NATIVE_READBACK.json").read_text())
    path = V08 / readback["rst"]
    rec = file_record(path)
    assert rec["sha256"] == readback["rst_sha256"]
    rst = reader.read_binary(path)
    results = []
    for i, time in enumerate(rst.time_values):
        elem, data, nodes = rst.element_solution_data(i, "EMN")
        ids = np.flatnonzero(np.asarray(elem) > 105591)
        assert len(ids) == 3702
        assert all(155242 in nodes[j] for j in ids)
        # HSFLD242 Element Reference Table 242.2. EMN stores NMISC data.
        values = np.asarray([data[j][[0, 2, 3, 4, 5]] for j in ids], dtype=float)
        assert np.all(values == values[:1])
        rho, volume, mass, massflow, original_volume = map(float, values[0])
        results.append({
            "time": float(time), "native_density_kg_m3": rho,
            "native_total_volume_m3": volume, "native_original_volume_m3": original_volume,
            "native_mass_kg": mass, "native_mass_flow_kg_s": massflow,
            "fluid_elements_with_identical_total_values": len(ids),
        })
    return rec, results


def predict(level):
    mesh_path = STAGE / "meshes" / f"L{level}" / "mesh.npz"
    archive = STAGE / "condensed_results" / f"L{level}_A01" / "solution.npz"
    mesh_rec = file_record(mesh_path)
    with np.load(mesh_path) as mesh, np.load(archive) as solution:
        xyz, conn = mesh["xyz"], mesh["tet"] - 1
        epoxy, pairs = mesh["material"] == 1, mesh["crack_pairs"] - 1
        tip = float(mesh["tip_m"])
        b, v0 = mesh["cavity_b"], float(mesh["volume_core"])
        cavity_ids = mesh["cavity_nodes"] - 1
        d, dex, dnodes, _, _, _ = read_basis(level, "displacement", mesh_rec["sha256"], len(xyz), solution)
        p, pex, pnodes, faces, basis_pressure, _ = read_basis(level, "pressure", mesh_rec["sha256"], len(xyz), solution)
        np.testing.assert_array_equal(dnodes, pnodes)
        actual_faces = {tuple(sorted(conn[e - 1, TET10_FACES[f - 1]][:3] + 1)) for e, f in faces}
        expected_faces = {tuple(sorted(face)) for face in mesh["cavity_faces"][:, :3]}
        assert actual_faces == expected_faces and len(faces) == len(actual_faces)
        dresp = np.sum(b*d)/v0
        kresp = np.sum(b*p)/(v0*basis_pressure)
        assert dresp > 0 and kresp > 0

    q = weight(xyz, tip, WINDOW)
    assert not np.any(q[cavity_ids]) and not np.any(q[dnodes])
    trace = reconstruct_trace(xyz, conn, pairs, tip, d)
    trace.level = level
    trace.shared_front_nodes = len(np.unique(trace.lo_ids[trace.shared]))
    vertices = trace.ref[:, :3]
    trace.mesh_max_edge = np.linalg.norm(vertices - np.roll(vertices,1,axis=1),axis=-1).max()
    front, lengths = front_segments(trace)
    points = np.stack(np.meshgrid(np.linspace(trace.xlo+.25e-6,trace.xhi-.03e-6,110),
                                  np.linspace(trace.zlo+.25e-6,trace.zhi-.25e-6,81)),axis=-1).reshape(-1,2)
    rows = []
    for u in SEPARATIONS_M:
        load_ratio = float(u/LOAD)
        p_abs, residual = pressure_at(load_ratio, dresp, kresp)
        gauge = p_abs - P0
        displacement = load_ratio*d + gauge*p/basis_pressure
        ratio_increment = load_ratio*dresp + kresp*gauge
        reconstructed_increment = np.sum(b*displacement)/v0
        np.testing.assert_allclose(ratio_increment, reconstructed_increment, atol=1e-16)
        trace.base_u = displacement
        if u:
            gg, _, _ = discrete_area_derivative(xyz, tip, conn, displacement, epoxy, front, lengths, (WINDOW,))
            matrix, shell, stored = solid_statistics(xyz, conn, epoxy, displacement)
            scope, _, signed_gap = trace.state(displacement, points, u/SEPARATIONS_M[-1])
            minimum = float(signed_gap.min())
            maximum = float(signed_gap.max())
            certified = scope["continuum_guarded_nonnegative"]
            if u == SEPARATIONS_M[-1]:
                terminal_fit = opening_fit(trace, float(gg[0]))[0]
        else:
            gg, matrix, shell, stored = [0.], 0., 0., 0.
            minimum = maximum = 0.
            certified = True
        cavity = liquid_gas_energy(p_abs, v0)
        rows.append({
            "level": level, "separation_m": float(u), "pressure_absolute_Pa": p_abs,
            "pressure_increment_Pa": gauge, "cavity_volume_m3": (1. + ratio_increment)*v0,
            "cavity_volume_increase_m3": ratio_increment*v0,
            "relative_volume_residual": residual,
            "matrix_max_element_mean_stress_principal_Pa": matrix,
            "shell_max_element_mean_stress_principal_Pa": shell,
            "solid_strain_energy_J": stored, "cavity_stored_energy_J": cavity,
            "maximum_common_projected_signed_gap_m": maximum,
            "minimum_sampled_common_projected_signed_gap_m": minimum,
            "continuum_gap_certificate": certified,
            "minimum_reference_sampling_offset_from_front_m": 30e-9,
            "central_window_G_J_m2": float(gg[0]),
        })
    return {
        "level": level, "mesh_nodes": len(xyz), "solid_elements": len(conn),
        "reference_absolute_pressure_Pa": P0, "gas_fraction_at_reference": GAS,
        "initial_volume_m3": v0,
        "free_volume_strain_per_reference_load": float(dresp),
        "normalized_shell_and_matrix_volume_compliance_per_Pa": float(kresp),
        "source_records": [mesh_rec, file_record(archive), *dex.values(), *pex.values()],
        "states": rows,
        "terminal_opening_fit": terminal_fit,
    }


def main():
    archive_rec, native_volume = v08_volume_readback()
    meshes = [predict(level) for level in range(3)]
    matlab_path = HERE / "MATLAB_V09_CAVITY_RESULTS.json"
    matlab = json.loads(matlab_path.read_text(encoding="utf8"))
    mdl = matlab["native_candidate_rows_u_Pabs_dP_VoverV0"]
    np.testing.assert_allclose([r["pressure_absolute_Pa"] for r in meshes[0]["states"]],
                               [row[1] for row in mdl], atol=1e-6, rtol=0.)
    np.testing.assert_allclose([r["cavity_stored_energy_J"] for r in meshes[0]["states"]],
                               matlab["native_candidate_core_potential_J"], atol=1e-25, rtol=5e-8)
    v08_vol_diff = native_volume[-1]["native_original_volume_m3"]/meshes[0]["initial_volume_m3"] - 1.
    assert abs(v08_vol_diff) < 1e-7
    terminal = [mesh["states"][-1] for mesh in meshes]
    g = [s["central_window_G_J_m2"] for s in terminal]
    p = [s["pressure_absolute_Pa"] for s in terminal]
    h = [s["maximum_common_projected_signed_gap_m"] for s in terminal]
    report = {
        "scope": ("Conditional stationary G01. Two existing native SOLID187 response bases in the "
                  "same geometry at each mesh level. Pressure from nonlinear isothermal closed "
                  "gas-liquid volume balance. No newly solved Mechanical results, phase transition, "
                  "degradation law or growth."),
        "case": CASE, "temperature_C": TEMPERATURE_C, "initial_pressure_Pa": P0,
        "gas_fraction_at_reference": GAS, "gas_polytropic_exponent": 1.,
        "liquid_bulk_Pa": CORE, "zero_gauge_reference": True,
        "cavity_volume_evidence": {
            "v08_rst_record": archive_rec,
            "v08_rst_outputs": native_volume,
            "native_initial_volume_relative_difference_from_L0_geometry": v08_vol_diff,
            "scope": "Element NMISC items are read from native RST EMN records. HDSP omitted.",
        },
        "source_records": [file_record(matlab_path), file_record(V08/"g01_l2_local_fracture.py"),
                           file_record(Path(__file__))],
        "terminal_load_m": float(SEPARATIONS_M[-1]),
        "terminal_L1_L2_relative_mesh_difference": {
            "G": abs(g[2]/g[1] - 1.), "absolute_pressure": abs(p[2]/p[1] - 1.),
            "max_gap": abs(h[2]/h[1] - 1.),
        },
        "mesh": meshes,
    }
    with (HERE / "G01_PARTIAL_FILL_BASIS_RESULTS.json").open("x", encoding="utf8") as f:
        json.dump(report, f, indent=2, allow_nan=False)
        f.write("\n")
    with (HERE / "G01_PARTIAL_FILL_BASIS_RESPONSE.csv").open("x", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(terminal[0]))
        writer.writeheader()
        for mesh in meshes:
            writer.writerows(mesh["states"])
    print(json.dumps({"terminal": terminal}, indent=2))


if __name__ == "__main__":
    main()