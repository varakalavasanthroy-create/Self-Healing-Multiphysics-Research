"""Evaluate matched G01 epoxy-only windows on verified archived native basis fields."""

import csv
import json
from itertools import product
from pathlib import Path
import re
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
MULTIPHYSICS = HERE.parent
STAGE = MULTIPHYSICS / "v20261115_02"
V05 = MULTIPHYSICS / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05"
V07 = MULTIPHYSICS / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07"
sys.path[:0] = [str(V05), str(V07)]

from g01_local_diagnostics import (E, NU, Trace, discrete_area_derivative, field,
                                   front_segments, gradients_and_volume, local_faces, sha, weight)
from g01_face_band_diagnostics import patch_quadrature
from fracture_opening_fit import BANDS, energies, fit, fit_self_test


CASE = "G01_C01_M1"
CORE = 1.5e9
LOAD = 1e-8
TET10_FACES = ((0, 1, 2, 4, 5, 6), (0, 1, 3, 4, 9, 7),
               (1, 2, 3, 5, 8, 9), (2, 0, 3, 6, 7, 8))
FACE_BANDS = ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5.25))
PROFILE_UM = tuple(product((2.5, 3.5, 4.5, 5.25), (-60, -30, 0, 30, 60), (25,)))


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as source:
        return list(csv.DictReader(source))


def file_record(path):
    return {"path": path.relative_to(MULTIPHYSICS).as_posix(),
            "bytes": path.stat().st_size, "sha256": sha(path)}


def read_basis(level, kind, mesh_hash, n_nodes, solution):
    folder = STAGE / "condensed_native" / f"L{level}_{kind}_A01"
    paths = [folder / name for name in ("input.json", "execution.json", "model.inp",
                                        "model.rst", "displacement.csv")]
    metadata, execution, deck, rst, export = paths
    info = json.loads(metadata.read_text(encoding="utf-8"))
    outcome = json.loads(execution.read_text(encoding="utf-8"))
    records = {path.name: file_record(path) for path in paths}
    assert outcome["returncode"] == outcome["solver_errors"] == 0
    assert outcome["status"] == "SOLVED_NOT_VERIFIED"
    assert info["case_id"] == CASE and info["basis"] == kind and info["level"] == level
    assert info["global_relative_displacement_m"] == [0., LOAD, 0.]
    assert info["core_bulk_Pa"] == CORE and info["mesh_sha256"] == mesh_hash
    assert info["deck_sha256"] == outcome["input_sha256"] == records["model.inp"]["sha256"]
    assert outcome["outputs"]["displacement.csv"] == records["displacement.csv"]["sha256"]
    assert records["model.rst"]["sha256"] == solution[f"source_native_{kind}_rst_sha256"].item()
    text = deck.read_text(encoding="utf-8").split("/POST1", 1)[0]
    assert set(re.findall(r"(?mi)^ET,\d+,(\w+)", text)) == {"SOLID187"}
    assert re.search(r"(?mi)^MP,EX,1,3\.4e9$", text)
    assert re.search(r"(?mi)^MP,PRXY,1,\.35$", text)
    assert not re.search(r"(?mi)^(F|SF|SFA|BF|BFE|SLOAD|ACEL|CP|CE|CEINTF)\s*,", text)
    pressure = float(info["basis_pressure_Pa"])
    loads = np.array(re.findall(r"(?mi)^SFE,(\d+),(\d+),PRES,,1e5$", text), dtype=int).reshape(-1, 2)
    assert len(loads) == len(re.findall(r"(?mi)^SFE,", text))
    assert (kind == "pressure" and pressure == 1e5 and len(loads)) or (
        kind == "displacement" and not pressure and not len(loads))
    nodes = np.array(re.findall(r"(?mi)^D,(\d+),", text), dtype=int) - 1
    assert len(nodes)
    table = np.loadtxt(export, delimiter=",", skiprows=1)
    np.testing.assert_array_equal(table[:, 0], np.arange(1, n_nodes + 1))
    assert np.isfinite(table[:, 1:]).all()
    return table[:, 1:].copy(), records, nodes, loads, pressure, outcome["solver_warnings"]


def reconstruct_trace(xyz, connectivity, pairs, tip, displacement):
    above = connectivity[np.max(np.abs(xyz[connectivity[:, :4], 1]) < 1e-16, axis=1)
                         & (xyz[connectivity[:, :4], 1].mean(axis=1) > 0.)]
    top = []
    for indices in TET10_FACES:
        nodes = above[:, indices]
        xyz_face = xyz[nodes]
        on_crack = (np.abs(xyz_face[..., 1]).max(axis=1) < 1e-16) & (
            xyz_face[..., 0].max(axis=1) < tip + 1e-16)
        top.append(nodes[on_crack])

    trace = Trace.__new__(Trace)
    trace.xyz = xyz
    trace.front_x = tip
    trace.base_u = displacement
    trace.hi_ids = np.concatenate(top)
    lower = np.arange(len(xyz))
    lower[pairs[:, 1]] = pairs[:, 0]
    trace.lo_ids = lower[trace.hi_ids]
    trace.shared = trace.lo_ids == trace.hi_ids
    trace.ref = xyz[trace.lo_ids]
    np.testing.assert_allclose(trace.ref, xyz[trace.hi_ids], rtol=0., atol=1e-16)
    np.testing.assert_allclose(trace.ref[:, 3:],
                               (trace.ref[:, :3] + trace.ref[:, [1, 2, 0]]) / 2,
                               rtol=0., atol=1e-16)
    xy = trace.ref[..., [0, 2]]
    vertices = xy[:, :3]
    trace.offset = vertices[:, 0]
    basis = np.swapaxes(vertices[:, 1:] - vertices[:, :1], -1, -2)
    trace.inverse = np.linalg.inv(basis)
    determinant = np.linalg.det(basis)
    trace.xlo, trace.zlo = xy.min(axis=(0, 1))
    trace.xhi, trace.zhi = xy.max(axis=(0, 1))
    np.testing.assert_allclose(trace.xhi, tip, rtol=0., atol=1e-16)
    np.testing.assert_array_equal(trace.shared, np.isclose(xy[..., 0], tip, rtol=0., atol=1e-16))
    np.testing.assert_allclose(np.abs(determinant).sum() / 2,
                               (trace.xhi - trace.xlo) * (trace.zhi - trace.zlo), rtol=1e-12)
    trace.build_finder(vertices, determinant)
    return trace


def face_traction(trace, connectivity, epoxy):
    """Integrate direct one-sided traction over matched clipped physical bands."""
    faces, parents, _ = local_faces(trace, connectivity, epoxy)
    triangles = trace.xyz[faces[:, :3]][..., [0, 2]]
    r = trace.front_x - triangles[..., 0]
    z = triangles[..., 1]
    gradients, _ = gradients_and_volume(trace.xyz[connectivity[parents, :4]])
    displacements = trace.base_u[connectivity[parents]]
    corner_ids = np.argmax(connectivity[parents, :4, None] == faces[:, None, :3], axis=1)
    half = 25e-6
    rows = []
    for inner, outer in FACE_BANDS:
        ri, ro = inner * 1e-6, outer * 1e-6
        relevant = ((r.min(axis=1) < ro) & (r.max(axis=1) > ri)
                    & (z.min(axis=1) < half) & (z.max(axis=1) > -half))
        shifts = [(0, trace.front_x - ro, 1), (0, trace.front_x - ri, -1),
                  (1, -half, 1), (1, half, -1)]
        area = 0.
        squares = np.zeros(3)
        for i in np.flatnonzero(relevant):
            for points, point_area in patch_quadrature(triangles[i], shifts):
                for point in points:
                    bary = np.zeros(4)
                    bary[corner_ids[i]] = point
                    _, stress, _ = field(displacements[i:i + 1], gradients[i:i + 1], bary,
                                          np.array([E]), np.array([NU]))
                    squares += point_area * stress[0, :, 1]**2
                    area += point_area
        np.testing.assert_allclose(area, 4 * half * (ro - ri), rtol=5e-12)
        rows.append({"inner_um": inner, "outer_um": outer, "two_face_area_m2": area,
                     "normal_RMS_Pa": float(np.sqrt(squares[1] / area)),
                     "total_RMS_Pa": float(np.sqrt(squares.sum() / area))})
    return rows


def opening_fit(trace, reference):
    """Match V07 sampling and apparent plane-strain leading-displacement fits."""
    r = np.array([.5, 1., 2., 3., 4., 5.])
    z = np.arange(-25., 26., 5.)
    points = np.array([(trace.front_x - x * 1e-6, y * 1e-6) for x, y in product(r, z)])
    triangle = trace.find(*points.T)
    assert (triangle >= 0).all()
    lo, hi = [trace.local(trace.coefficients(trace.base_u, side), points, triangle)[1]
              for side in ("lower", "upper")]
    jumps = (hi - lo).reshape(len(r), len(z), 3)[..., [1, 0, 2]]
    w = np.clip(1 - (z / 25.)**2, 0., None)**3
    assert jumps[..., 0].min() > 0.
    rows = []
    for low, high in BANDS:
        use = (r >= low) & (r <= high)
        for regular in (False, True):
            fits = [fit(r[use]*1e-6, jumps[use, i], regular) for i in range(len(z))]
            apparent = np.average([energies(coef) for coef, _ in fits], axis=0, weights=w)
            rows.append({"r_min_um": low, "r_max_um": high,
                         "fit": "sqrt_r_and_r3over2" if regular else "sqrt_r",
                         "apparent_GI_J_m2": float(apparent[0]),
                         "apparent_GII_J_m2": float(apparent[1]),
                         "apparent_GIII_J_m2": float(apparent[2]),
                         "apparent_total_G_J_m2": float(apparent.sum()),
                         "opening_fit_RMS_fraction": float(np.average([x[1] for x in fits], weights=w)),
                         "signed_difference_fraction_of_energy_derivative": float(apparent.sum()/reference - 1)})
    return rows, float(jumps[..., 0].min()), float(jumps[..., 0].max())


def evaluate(level):
    mesh_path = STAGE / "meshes" / f"L{level}" / "mesh.npz"
    archive = STAGE / "condensed_results" / f"L{level}_A01" / "solution.npz"
    mesh_record, archive_record = map(file_record, (mesh_path, archive))
    with np.load(mesh_path) as mesh, np.load(archive) as solution:
        xyz, connectivity = mesh["xyz"], mesh["tet"] - 1
        epoxy, pairs = mesh["material"] == 1, mesh["crack_pairs"] - 1
        tip = float(mesh["tip_m"])
        cavity_nodes = mesh["cavity_nodes"] - 1
        cavity_faces = {tuple(sorted(row)) for row in mesh["cavity_faces"][:, :3]}
        b, volume = mesh["cavity_b"], float(mesh["volume_core"])
        disp, disp_files, disp_support, _, _, disp_warn = read_basis(
            level, "displacement", mesh_record["sha256"], len(xyz), solution)
        pres, pres_files, pres_support, pressure_faces, p_basis, pres_warn = read_basis(
            level, "pressure", mesh_record["sha256"], len(xyz), solution)
        np.testing.assert_array_equal(disp_support, pres_support)
        actual_faces = {tuple(sorted(connectivity[element - 1, TET10_FACES[face - 1]][:3] + 1))
                        for element, face in pressure_faces}
        assert len(actual_faces) == len(pressure_faces) and actual_faces == cavity_faces
        pressure_Pa = -(CORE/volume) * np.sum(b * disp) / (1 + (CORE/volume) * np.sum(b * pres) / p_basis)
        coupled = disp + pressure_Pa / p_basis * pres
        archive_error = np.max(np.abs(coupled - solution["u_m"]))
        np.testing.assert_allclose(archive_error, 0., atol=2e-22)
        closure = abs(pressure_Pa + CORE/volume*np.sum(b * coupled)) / abs(pressure_Pa)
        assert closure < 1e-10

    trace = reconstruct_trace(xyz, connectivity, pairs, tip, coupled)
    edges, lengths = front_segments(trace)
    profiles = [tuple(coord * 1e-6 for coord in profile) for profile in PROFILE_UM]
    windows = []
    for start in range(0, len(profiles), 4):
        group = profiles[start:start + 4]
        for profile in group:
            q = weight(xyz, tip, profile)
            assert not np.any(q[cavity_nodes]) and not np.any(q[disp_support])
        g, d_potential, effective = discrete_area_derivative(
            xyz, tip, connectivity, coupled, epoxy, edges, lengths, group)
        for offset, value in enumerate(g):
            radius, center, half = PROFILE_UM[start + offset]
            windows.append({"mesh_level": level, "radius_um": radius, "center_um": center,
                            "half_width_um": half, "G_J_m2": float(value),
                            "minus_d_potential_per_unit_advance_J_m": float(d_potential[offset]),
                            "effective_front_length_m": float(effective[offset])})
    reference = next(row["G_J_m2"] for row in windows
                     if row["radius_um"] == 5.25 and row["center_um"] == 0.)
    fit_rows, opening_min, opening_max = opening_fit(trace, reference)
    return {
        "mesh_level": level, "solid_nodes": len(xyz), "solid_elements": len(connectivity),
        "core_pressure_Pa": float(pressure_Pa), "core_closure_relative_residual": float(closure),
        "condensed_solution_max_reconstruction_difference_m": float(archive_error),
        "native_basis_solver_warnings": {"displacement": disp_warn, "pressure": pres_warn},
        "crack_faces_per_side": len(trace.lo_ids), "crack_front_segments": len(edges),
        "central_window_G_J_m2": reference,
        "central_opening_fit_sample_range_m": [opening_min, opening_max],
        "opening_fits": fit_rows, "direct_crack_face_traction": face_traction(trace, connectivity, epoxy),
        "source_records": [mesh_record, archive_record, *disp_files.values(), *pres_files.values()],
    }, windows


def main():
    fit_self_test()
    historical = V05 / "G01_ALONG_FRONT_WINDOW_J.csv"
    historical_windows = {tuple(round(float(row[column]), 10) for column in ("radius_um", "center_um", "half_width_um")): row
                          for row in read_csv(historical)}
    all_results, windows = [], []
    for level in range(3):
        result, rows = evaluate(level)
        for row in rows:
            prior = historical_windows[(row["radius_um"], row["center_um"], row["half_width_um"])]
            previous = float(prior["L1_J_J_m2"])
            row["historical_V05_direct_cavity_L1_G_J_m2"] = previous
            row["signed_difference_fraction_of_historical_L1"] = row["G_J_m2"]/previous - 1.
            if level <= 1:
                previous_same_mesh = float(prior[f"L{level}_J_J_m2"])
                np.testing.assert_allclose(row["G_J_m2"], previous_same_mesh, rtol=.005)
                row["historical_V05_direct_cavity_same_mesh_G_J_m2"] = previous_same_mesh
        all_results.append(result)
        windows.extend(rows)
        print(f"L{level} central G {result['central_window_G_J_m2']:.9g} J/m², "
              f"{result['solid_nodes']} solid nodes", flush=True)

    results = {
        "case": CASE, "core_bulk_Pa": CORE, "relative_support_separation_m": LOAD,
        "scope": "Stationary opening small-strain archived SOLID187 native pressure/displacement basis with sealed hydrostatic Schur closure. Independent epoxy-only domain derivative, conforming opening jumps, and one-sided face traction. No new solver run or local fracture admission.",
        "reference_sources": [file_record(historical), file_record(V05 / "g01_local_diagnostics.py"),
                              file_record(V05 / "g01_face_band_diagnostics.py"),
                              file_record(V07 / "fracture_opening_fit.py"),
                              file_record(STAGE / "condensed.py")],
        "levels": all_results,
    }
    with (HERE / "G01_L2_LOCAL_FRACTURE.json").open("x", encoding="utf-8") as output:
        json.dump(results, output, indent=2, allow_nan=False)
        output.write("\n")
    columns = dict.fromkeys(key for row in windows for key in row)
    with (HERE / "G01_L2_LOCAL_FRACTURE_WINDOWS.csv").open("x", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=columns)
        writer.writeheader()
        writer.writerows(windows)


if __name__ == "__main__":
    main()
