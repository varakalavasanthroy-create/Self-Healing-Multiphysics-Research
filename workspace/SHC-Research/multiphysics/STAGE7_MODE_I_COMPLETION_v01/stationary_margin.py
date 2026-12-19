"""Compute exact TRI6 opening extrema from the preserved native G01 states."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
V11 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11")
RST_DIR = V11 / "G01_COHESIVE_WORKBENCH/G01_Cohesive_V11_files/dp0/SYS-1/MECH"
VERTICES = np.array([[0., 0.], [1., 0.], [0., 1.]])
NODES = np.vstack((VERTICES, (VERTICES + np.roll(VERTICES, -1, axis=0)) / 2))


def face_extrema(nodal):
    """Evaluate vertex, edge stationary and admissible interior stationary values."""
    nodal = np.asarray(nodal, dtype=float)
    assert nodal.shape == (6,) and np.isfinite(nodal).all()
    a, b, c, ab, bc, ca = nodal - nodal[0]
    x2, y2 = 2 * (a + b - 2 * ab), 2 * (a + c - 2 * ca)
    x1, y1 = b - a - x2, c - a - y2
    xy = 4 * (bc - a) - x2 - y2 - 2 * (x1 + y1)
    quadratic = np.array([[x2, xy / 2], [xy / 2, y2]])
    linear = np.array([x1, y1])
    points = list(VERTICES)
    for start, end in zip(VERTICES, np.roll(VERTICES, -1, axis=0)):
        direction = end - start
        curvature = direction @ quadratic @ direction
        if curvature != 0:
            t = -(2 * start @ quadratic @ direction + linear @ direction) / (2 * curvature)
            if 0 < t < 1:
                points.append(start + t * direction)
    basis = 2 * quadratic
    scale = np.max(np.abs(basis))
    if scale and abs(np.linalg.det(basis / scale)) > 16 * np.finfo(float).eps:
        steady = np.linalg.solve(basis, -linear)
        if (steady >= 0).all() and steady.sum() <= 1:
            points.append(steady)
    points = np.array(points)
    values = np.einsum("ni,ij,nj->n", points, quadratic, points) + points @ linear + nodal[0]
    max_index = np.argmax(values)
    x, y = points[max_index]
    return values.min(), values[max_index], np.array([1 - x - y, x, y])


def self_check():
    x, y = NODES.T
    examples = (
        (np.full(6, -2.), -2., -2.),
        (x + 2 * y, 0., 2.),
        (-(x - .2)**2 - (y - .3)**2, -.73, 0.),
        (-(x - .25)**2 + y, -.5625, .9375),
        (x * (1 - x), 0., .25),
        ((x - y)**2, 0., 1.),
    )
    for nodal, low, high in examples:
        np.testing.assert_allclose(face_extrema(nodal)[:2], (low, high), atol=1e-14)
    print(f"{len(examples)} manufactured TRI6 extrema cases passed")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    sys.path.insert(0, str(V11))
    from ansys.dpf import core as dpf
    from ansys.mapdl import reader
    from read_g01_cohesive_native import INTER_ID, numeric_rows, tri6_shape

    baseline_path = V11 / "G01_COHESIVE_NATIVE_READBACK.json"
    baseline = json.loads(baseline_path.read_text(encoding="utf8"))
    for row in baseline["native_files"]:
        path = V11 / row["path"]
        assert path.stat().st_size == row["bytes"] and digest(path) == row["sha256"]
    topology_path = V11 / "G01_COHESIVE_TOPOLOGY.json"
    topology = json.loads(topology_path.read_text(encoding="utf8"))
    facets_path = V11 / "G01_COHESIVE_FACETS.csv"
    assert digest(facets_path) == topology["file_sha256"][facets_path.name]
    normal_strength, final_opening, _, _, alpha = topology["native_C1_to_C5"]
    onset = final_opening * alpha
    facets = np.loadtxt(facets_path, delimiter=",", skiprows=1)
    assert np.array_equal(facets[:, 0], INTER_ID)
    lo, hi = facets[:, 4:10].astype(int), facets[:, 10:16].astype(int)
    pairs = dict(zip(hi.ravel(), lo.ravel()))
    rim = {}
    overlay = V11 / "G01_COHESIVE_INTERFACE.inp"
    assert digest(overlay) == topology["file_sha256"][overlay.name]
    for line in overlay.read_text(encoding="ascii").splitlines():
        if line.startswith("CP,NEXT,UY,"):
            _, _, _, first, second = line.split(",")
            assert pairs[int(second)] == int(first)
            rim[int(second)] = int(first)

    history = RST_DIR / "file.rst"
    server = dpf.start_local_server(ansys_path="C:/Program Files/ANSYS Inc/v261",
                                    config=dpf.AvailableServerConfigs.InProcessServer, as_global=False)
    model = dpf.Model(str(history), server=server)
    assert "MKS" in str(model.metadata.result_info.unit_system)
    native_mesh = reader.read_binary(history).mesh
    assert set(INTER_ID) <= set(native_mesh.enum)
    assert [90, 204] in np.asarray(native_mesh.ekey).tolist()
    native, _ = numeric_rows(RST_DIR / "v11_matrix_czm_results.csv", 9)
    assert len(native) == 5 * len(INTER_ID)
    native = native.reshape(5, len(INTER_ID), 9)
    assert np.array_equal(native[:, :, 1], np.tile(INTER_ID, (5, 1)))
    assert np.count_nonzero(native[:, :, -1]) == 0
    rows = []
    for step, state in enumerate(baseline["states"], 1):
        field = model.results.displacement.on_time_scoping([step]).eval()[0]
        u = dict(zip(field.scoping.ids, field.data[:, 1]))
        for destination, source in rim.items():
            if destination not in u:
                u[destination] = u[source]
            assert abs(u[destination] - u[source]) <= 2e-15
        jumps = np.array([[u[upper] - u[lower] for lower, upper in zip(low, high)] for low, high in zip(lo, hi)])
        extrema = [face_extrema(nodal) for nodal in jumps]
        index = max(range(len(extrema)), key=lambda i: extrema[i][1])
        minimum, maximum, point = extrema[index]
        assert np.isclose(tri6_shape(point) @ jumps[index], maximum, atol=1e-24)
        upper_margin = state["peak_opening_fraction"] * onset
        assert maximum <= upper_margin + 1e-22
        xyz = np.array([model.metadata.meshed_region.nodes.node_by_id(int(node)).coordinates for node in lo[index]])
        rows.append({
            "saved_set": step, "support_separation_m": state["support_separation_m"],
            "max_exact_face_opening_m": float(maximum), "argmax_CZM_element_id": int(INTER_ID[index]),
            "argmax_reference_xyz_m": (tri6_shape(point) @ xyz).tolist(),
            "min_face_opening_over_all_CZM_m": float(min(item[0] for item in extrema)),
            "original_Bernstein_upper_m": upper_margin,
            "opening_over_virgin_onset": float(maximum / onset),
            "native_damage_rows_with_nonzero_energy": int(np.count_nonzero(native[step - 1, :, -1])),
            "cavity_absolute_pressure_Pa_conditional": state["conditional_native_absolute_pressure_Pa"],
        })
    output = {
        "status": "NO_INITIATION_AT_FIVE_NATIVE_SAVED_STATES_FOR_THE_CONDITIONAL_LAW",
        "material_scope": "Brown neat-epoxy strength proxy, not a fit to target G01 epoxy.",
        "opening_scope": "Exact polynomial extrema of the normal displacement jump in the planar reference charts. Floating point and solver discretization errors remain. Unsaved states and mesh convergence are outside this extract.",
        "frozen_normal_strength_Pa": normal_strength, "frozen_virgin_opening_onset_m": onset,
        "states": rows, "physical_stage_7_admitted": False,
        "sources": {p.relative_to(HERE.parents[1]).as_posix(): digest(p) for p in (baseline_path, topology_path, facets_path, overlay, history)},
    }
    with (HERE / "G01_NATIVE_EXACT_OPENING_MARGIN.json").open("x", encoding="utf8") as stream:
        json.dump(output, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(rows[-1], indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    self_check()
    if not parser.parse_args().test:
        main()
