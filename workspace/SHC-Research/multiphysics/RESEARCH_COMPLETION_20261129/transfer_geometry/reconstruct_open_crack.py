"""Compute a capped geometric volume from the five saved G01 displacement states.

The caps close corresponding outer crack edges solely for the measure. The
result has no connected capsule supply and does not create a CFD input deck.
"""

import csv
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from ansys.dpf import core as dpf
from ansys.mapdl import reader
from numpy.polynomial.legendre import leggauss


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MULTIPHYSICS = ROOT / "multiphysics"
V11 = MULTIPHYSICS / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11"
NATIVE = V11 / "G01_COHESIVE_WORKBENCH/G01_Cohesive_V11_files/dp0/SYS-1/MECH"
REPLAY = ROOT / "ACTUAL_CAPSULE_SHELL_FRACTURE/v01/04_original_baseline/V11_BASELINE_REPRODUCTION.json"
STAGE = MULTIPHYSICS / "v20261115_02"
SOURCE_MESH = STAGE / "meshes/L0/mesh.npz"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def upstream():
    sys.path.insert(0, str(V11))
    spec = importlib.util.spec_from_file_location("read_v11_gap", V11 / "read_g01_cohesive_native.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def shape(points):
    """Quadratic triangle basis and reference derivatives in native TRI6 order."""
    r, s = points.T
    bary = np.array([1 - r - s, r, s]).T
    derivative = np.array([[-1., -1.], [1., 0.], [0., 1.]])
    first = [0, 1, 2]
    second = [1, 2, 0]
    values = np.column_stack((bary * (2 * bary - 1), 4 * bary[:, first] * bary[:, second]))
    derivatives = np.concatenate(((4 * bary[:, :, None] - 1) * derivative[None],
                                  4 * (bary[:, first, None] * derivative[second] +
                                       bary[:, second, None] * derivative[first])), axis=1)
    return values, derivatives


def quadrature(order):
    q, w = leggauss(order)
    q, w = (q + 1.) / 2., w / 2.
    first, second = np.meshgrid(q, q, indexing="ij")
    points = np.stack((first, (1. - first) * second), axis=-1).reshape(-1, 2)
    weights = (np.outer(w, w) * (1. - first)).ravel()
    return q, w, points, weights


def volume(ref, bottom, top, order=4):
    q, weights_1d, points, weights = quadrature(order)
    basis, deriv = shape(points)
    bases = ref[:, 1:3] - ref[:, 0, None]
    cross = np.cross(bases[:, 0], bases[:, 1])
    orientation = np.sign(cross[:, 1])
    assert np.all(orientation != 0)
    common_area = np.sum(np.abs(cross[:, 1])) * .5
    gap = top - bottom
    lower_deriv = np.einsum("qnk,fnj->fqkj", deriv, bottom)
    gap_deriv = np.einsum("qnk,fnj->fqkj", deriv, gap)
    gap_points = np.einsum("qn,fnj->fqj", basis, gap)
    domain = np.zeros(len(ref))
    negative = np.zeros(len(ref))
    determinant_minimum = np.inf
    for t, weight in zip(q, weights_1d):
        tangent = lower_deriv + t * gap_deriv
        jac = orientation[:, None] * np.einsum("fqi,fqi->fq", np.cross(tangent[:, :, 0], tangent[:, :, 1]), gap_points)
        determinant_minimum = min(determinant_minimum, float(jac.min()))
        domain += (jac @ weights) * weight
        negative += (np.minimum(jac, 0) @ weights) * weight

    # Independent surface-flux route with explicit top, bottom and three ruled faces.
    origin = (top[:, :3].mean(axis=1) + bottom[:, :3].mean(axis=1)) / 2
    face_flux = np.zeros(len(ref))
    flux_closure = np.zeros((len(ref), 3))
    absolute_surface_area = np.zeros(len(ref))

    def add_face(positions, area_normal, weight):
        relative = positions - origin[:, None, :]
        face_flux[:] += np.einsum("fqi,fqi,q->f", relative, area_normal, weight) / 3.
        flux_closure[:] += np.einsum("fqi,q->fi", area_normal, weight)
        absolute_surface_area[:] += np.linalg.norm(area_normal, axis=-1) @ weight

    for nodes, direction in ((bottom, -1), (top, 1)):
        dw = np.einsum("qnk,fnj->fqkj", deriv, nodes)
        n = direction * orientation[:, None, None] * np.cross(dw[:, :, 0], dw[:, :, 1])
        add_face(np.einsum("qn,fnj->fqj", basis, nodes), n, weights)
    for start, end in (([0, 0], [1, 0]), ([1, 0], [0, 1]), ([0, 1], [0, 0])):
        direction = np.subtract(end, start)
        edge_values, edge_deriv = shape(np.asarray(start) + q[:, None] * direction)
        edge_grad = edge_deriv @ direction
        position = np.einsum("qn,fnj->fqj", edge_values, bottom)
        gap_edge = np.einsum("qn,fnj->fqj", edge_values, gap)
        dx_du = np.einsum("qn,fnj->fqj", edge_grad, bottom)
        dgap_du = np.einsum("qn,fnj->fqj", edge_grad, gap)
        for t, weight in zip(q, weights_1d):
            n = orientation[:, None, None] * np.cross(dx_du + t * dgap_du, gap_edge)
            add_face(position + t * gap_edge, n, weights_1d * weight)

    planar = float(np.abs(cross[:, 1]) @ np.mean(gap[:, 3:, 1], axis=1) / 2.)
    max_closure = np.max(np.linalg.norm(flux_closure, axis=1) / absolute_surface_area)
    return {"swept_signed_volume_m3": float(domain.sum()), "surface_flux_volume_m3": float(face_flux.sum()),
            "reference_plane_opening_integral_m3": planar, "reference_crack_area_m2": float(common_area),
            "negative_quadrature_volume_m3": float(negative.sum()), "minimum_sampled_determinant_m3": determinant_minimum,
            "maximum_relative_face_area_normal_closure": float(max_closure), "cell_volume": domain}


def preflight_math():
    ref = np.array([[[0, 0, 0], [2, 0, 0], [0, 0, 3], [1, 0, 0], [1, 0, 1.5], [0, 0, 1.5]]], dtype=float)
    first = ref.copy()
    second = ref.copy()
    second[:, :, 1] = .4
    test = volume(ref, first, second)
    np.testing.assert_allclose([test["swept_signed_volume_m3"], test["surface_flux_volume_m3"]], [1.2, 1.2], atol=1e-14)
    reversed_order = [0, 2, 1, 5, 4, 3]
    reverse = volume(ref[:, reversed_order], first[:, reversed_order], second[:, reversed_order])
    np.testing.assert_allclose(reverse["swept_signed_volume_m3"], 1.2)
    translated = volume(ref, first + 1.7, second + 1.7)
    np.testing.assert_allclose(translated["surface_flux_volume_m3"], 1.2)
    curved = second.copy()
    curved[:, 3, 1] += .18
    test = volume(ref, first, curved)
    np.testing.assert_allclose([test["swept_signed_volume_m3"], test["surface_flux_volume_m3"]], [1.38, 1.38])
    negative = volume(ref, second, first)
    np.testing.assert_allclose([negative["swept_signed_volume_m3"], negative["negative_quadrature_volume_m3"]], [-1.2, -1.2])
    return ["constant aperture", "orientation reversal", "rigid translation", "quadratic aperture", "signed crossing"]


def main():
    checks = preflight_math()
    replay = read(REPLAY)
    readback_file = V11 / "G01_COHESIVE_NATIVE_READBACK.json"
    readback = read(readback_file)
    rst = NATIVE / "file.rst"
    expected = replay["hashes_verified"]
    sources = [rst, NATIVE / "ds.dat", readback_file, REPLAY, SOURCE_MESH]
    assert all(digest(path) == expected[path.name] for path in sources[:2])
    matrix = NATIVE / "v11_matrix_czm_results.csv"
    assert digest(matrix) == expected[matrix.name]
    with matrix.open(encoding="utf-8-sig", newline="") as stream:
        native_rows = list(csv.DictReader(stream))
    assert len(native_rows) == 1055 and all(float(row["raw_damage_energy"]) == 0 for row in native_rows)
    sources.append(matrix)
    previous = upstream()
    trace = previous.Trace(previous.BASE / previous.CASE[0], 0)
    with np.load(SOURCE_MESH) as mesh:
        _, conn, down, up, _, mapping, ties = previous.prospective_topology(mesh["xyz"], mesh["tet"]-1, mesh["material"])
        h = reader.read_binary(rst)
        previous.verify_native_connectivity(h.mesh, conn, mesh["material"], down, up)
    assert len(replay["hashes_verified"]) >= 5 and readback["checks"]["loaded_state_common_projected_gap_certificates"]
    trace.hi_ids[trace.shared] = [mapping[int(idx) + 1] - 1 for idx in trace.hi_ids[trace.shared]]
    positions = np.full((int(np.max(h.mesh.nnum)), 3), np.nan)
    positions[np.asarray(h.mesh.nnum) - 1] = np.asarray(h.mesh.nodes)
    server = dpf.start_local_server(ansys_path="C:/Program Files/ANSYS Inc/v261", as_global=False,
                                    config=dpf.AvailableServerConfigs.InProcessServer)
    model = dpf.Model(str(rst), server=server)
    assert "MKS" in str(model.metadata.result_info.unit_system)
    data = []
    triangles = []
    state_count = int(len(h.time_values))
    assert state_count == 5
    for index, time in enumerate(h.time_values, 1):
        u = np.full_like(positions, np.nan)
        field = model.results.displacement.on_time_scoping([index]).eval()[0]
        u[np.asarray(field.scoping.ids) - 1] = field.data
        for master, secondary in ties:
            if np.isnan(u[secondary - 1]).all():
                u[secondary - 1] = u[master - 1]
            np.testing.assert_allclose(u[secondary - 1], u[master - 1], rtol=0., atol=previous.COORD_ALLOWANCE)
        deformed = positions + u
        bottom, top = deformed[trace.lo_ids], deformed[trace.hi_ids]
        assert np.isfinite(bottom).all() and np.isfinite(top).all()
        result = volume(trace.ref, bottom, top)
        series = result.pop("cell_volume")
        rich = volume(trace.ref, bottom, top, order=6)
        absolute_scale = abs(result["swept_signed_volume_m3"])
        same = abs(result["swept_signed_volume_m3"] - rich["swept_signed_volume_m3"])
        balance = abs(result["swept_signed_volume_m3"] - result["surface_flux_volume_m3"])
        assert same <= max(1e-23, absolute_scale * 1e-8)
        assert balance <= max(1e-23, absolute_scale * 1e-8)
        assert result["maximum_relative_face_area_normal_closure"] < 1e-11
        item = {"native_set": index, "solver_pseudo_time": float(time), "applied_separation_nm": 12.5 * (index - 1),
                **result, "swept_volume_pL": result["swept_signed_volume_m3"] * 1e15,
                "surface_route_absolute_difference_m3": balance, "quadrature_order_4_6_difference_m3": same,
                "mean_equivalent_external_crack_aperture_nm": result["swept_signed_volume_m3"] / result["reference_crack_area_m2"] * 1e9}
        data.append(item)
        triangles.extend({"native_set": index, "audited_original_face_pair": i, "signed_volume_m3": float(value)}
                         for i, value in enumerate(series, 1))
    for filename, records in (("G01_V11_EXTERNAL_CRACK_GEOMETRIC_VOLUME.csv", data),
                              ("G01_V11_EXTERNAL_CRACK_PAIRED_FACE_VOLUMES.csv", triangles)):
        with (HERE / filename).open("x", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=records[0].keys())
            writer.writeheader()
            writer.writerows(records)
    result = {
        "outcome": "VERIFIED_ARITHMETIC_ARCHIVED_DEFORMED_CRACK_OPPORTUNITY_ONLY",
        "manufactured_tests_passed": checks,
        "actual_native_states_read": state_count,
        "original_crack_face_pairs": len(trace.lo_ids),
        "native_epoxy_ligament_cohesive_facets": len(down),
        "raw_native_epoxy_damage_energy_zero_all_rows": True,
        "connected_core_release": "NOT_DEMONSTRATED",
        "artificial_boundary": "Matched edges are capped solely to define a geometric volume. No new physical opening or supplied fluid domain is created.",
        "summary": data,
        "source_sha256": {str(path.relative_to(ROOT)): digest(path) for path in sources},
        "historical_trace_sha256": trace.sources,
    }
    with (HERE / "G01_V11_EXTERNAL_CRACK_TRANSFER_DECISION.json").open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    print(json.dumps(data[-1], indent=2))


if __name__ == "__main__":
    main()
