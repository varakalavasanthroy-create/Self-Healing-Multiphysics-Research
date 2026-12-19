"""Check quadratic crack-lip geometry and cavity closure without a solver."""

import csv
from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
LEVELS = ("coarse", "medium", "fine")
INNER_RADIUS_M = 88.2e-6
EDGE_SLOTS = ((0, 1, 3), (1, 2, 4), (2, 0, 5))


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def corner_edge_counts(faces):
    # The two endpoints are sufficient for tetrahedral face incidence.
    return Counter(tuple(sorted((a, b))) for face in faces for a, b in
                   ((face[0], face[1]), (face[1], face[2]), (face[2], face[0])))


def matched_edges(faces, seam_nodes):
    return {tuple(sorted((row[a], row[b]))) + (row[m],) for row in faces
            for a, b, m in EDGE_SLOTS if all(row[i] in seam_nodes for i in (a, b, m))}


def quadratic_range(values):
    """Return exact scalar extrema of a P2 edge on [0, 1]."""
    left, right, mid = values.T
    a = 2 * (left + right - 2 * mid)
    b = right - left - a
    t = np.full(len(values), -1.)
    np.divide(-b, 2 * a, out=t, where=a != 0.)
    stationarity = (0. < t) & (t < 1.)
    vrt = (a*t+b)*t+left
    lower = np.minimum(left, right)
    upper = np.maximum(left, right)
    return np.where(stationarity, np.minimum(lower, vrt), lower), np.where(stationarity, np.maximum(upper, vrt), upper)


def quadratic_difference_bounds(deltas):
    # The convex hull of the vector-valued Bezier controls bounds the entire
    # norm. A scalar normal component has an exact extremum on this edge.
    left, right, mid = np.moveaxis(deltas, 1, 0)
    bezier = (left, right, 2*mid - .5*(left+right))
    upper_vector = np.linalg.norm(bezier, axis=2).max(axis=0)
    lower_normal, upper_normal = quadratic_range(deltas[:, :, 1])
    return lower_normal, upper_normal, upper_vector


def check_level(level):
    source = HERE / level / "G01_SOLID_MESH.npz"
    manifest = json.loads((source.parent / "MESH_VERIFICATION.json").read_text(encoding="utf8"))
    source_hash = sha256(source)
    assert source_hash == manifest["SI_npz_sha256"]
    with np.load(source) as data:
        xyz = data["xyz"]
        cavity = data["cavity_tri6"]-1
        shell = data["shell_cohesive_tri6"]-1
        owners = (data["cavity_owners"] - 1).ravel()
        tetra = data["tet"]-1
        seam_ids = data["cavity_entry_nodes"]-1

    seam = set(seam_ids)
    edges = matched_edges(cavity, seam)
    assert edges == matched_edges(shell, seam)
    incidence = Counter(node for edge in edges for node in edge[:2])
    ends = np.array([i for i, n in incidence.items() if n == 1])
    assert len(ends) == 2 and set(incidence.values()) == {1, 2}
    assert len(incidence) == len(edges) + 1
    assert np.allclose(np.sort(xyz[ends, 2]), [-15e-6, 15e-6], rtol=0, atol=1e-12)
    graph = {i: set() for i in incidence}
    for left, right, _ in edges:
        graph[left].add(right)
        graph[right].add(left)
    seen = set()
    pending = [ends[0]]
    while pending:
        node = pending.pop()
        seen.add(node)
        pending.extend(graph[node]-seen)
    assert seen == set(incidence)

    edge_nodes = np.asarray(sorted(edges))
    edge_points = xyz[edge_nodes]
    assert np.max(abs(np.linalg.norm(edge_points[:, :2], axis=2) - INNER_RADIUS_M)) < 1e-13
    # These generated quadratic edges have straight geometric midsides.
    midpoint = edge_points[:, :2].mean(axis=1)
    assert np.max(np.linalg.norm(edge_points[:, 2] - midpoint, axis=1)) < 1e-13
    sagitta = INNER_RADIUS_M - np.linalg.norm(midpoint, axis=1)
    assert sagitta.min() > 0.
    duplicate = np.full(len(xyz), -1)
    duplicate[seam_ids] = len(xyz) + np.arange(len(seam_ids))
    # Keep the two end vertices attached to the continuous material at the
    # edges of this prospective path. This is an offline identity test.
    duplicate[ends] = -1
    upper = xyz[tetra[owners, :4], 1].mean(axis=1) > 0
    split_surface = cavity.copy()
    split_surface[upper] = np.where(duplicate[cavity[upper]] >= 0, duplicate[cavity[upper]], cavity[upper])
    intact_counts = corner_edge_counts(cavity)
    split_counts = corner_edge_counts(split_surface)
    assert set(intact_counts.values()) == {2}
    assert set(split_counts.values()) == {1, 2}
    assert sum(n == 1 for n in split_counts.values()) == 2 * len(edges)

    deltas = np.zeros_like(edge_points)
    lower, upper_bound, vector = quadratic_difference_bounds(deltas)
    assert lower.min() == upper_bound.max() == vector.max() == 0.
    # Manufactured one-midside opening, all corner displacements remain zero.
    deltas[0, 2, 1] = 4e-9
    lower, upper_bound, vector = quadratic_difference_bounds(deltas)
    assert lower.min() == 0. and upper_bound.max() == 4e-9 and vector.max() == 8e-9
    rows = [{"mesh": level, "node_a": int(a+1), "node_b": int(b+1), "midside": int(m+1),
             "chord_length_um": float(np.linalg.norm(xyz[a] - xyz[b])*1e6),
             "maximum_reference_radial_sagitta_nm": float(sag*1e9), "source_npz_sha256": source_hash}
            for (a, b, m), sag in zip(edge_nodes, sagitta)]
    return rows, {
        "mesh": level, "source_npz_sha256": source_hash, "cavity_arc_quadratic_edges": len(edges),
        "intact_cavity_boundary_edges": 0,
        "split_inner_seam_boundary_edges_in_manufactured_identity_test": 2 * len(edges),
        "maximum_reference_CAD_arc_chord_deviation_nm": float(sagitta.max()*1e9),
        "max_zero_corner_manufactured_midside_gap_nm": float(upper_bound.max()*1e9),
        "max_conservative_vector_norm_bound_nm_in_manufactured_test": float(vector.max()*1e9),
        "native_solver_results_used": False,
    }


def main():
    report_path = HERE / "INNER_CAVITY_SEAM_VERIFICATION.json"
    csv_path = HERE / "INNER_CAVITY_SEAM_EDGES.csv"
    assert not report_path.exists() and not csv_path.exists()
    results = [check_level(level) for level in LEVELS]
    rows = [row for level_rows, _ in results for row in level_rows]
    report = {
        "status": "INTACT_GEOMETRY_VERIFIED_MANUFACTURED_SPLIT_DETECTED",
        "levels": [result for _, result in results],
        "limitations": "CAD chord error is geometric and does not bound a solved displacement or aperture. "
                       "The 4 nm test is manufactured. Matching edge traces and cavity volume on actual "
                       "native solved states are still required. No hydraulic or fracture admission.",
    }
    with csv_path.open("x", newline="", encoding="utf8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with report_path.open("x", encoding="utf8") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
