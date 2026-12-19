"""Read-only inventory of paired quadratic epoxy facets ahead of G01's native crack."""
from collections import defaultdict
from pathlib import Path
import csv
import hashlib
import json

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STAGE = HERE.parent / "v20261115_02"
V10 = HERE.parent / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10"
OLD_RESULT = V10 / "G01_PMMA_SHELL_SENSITIVITY.json"
TOL = 1e-12
# G01 mesh NPZ is in Gmsh tetra10 order, whose 10th node lies on edge 2-3.
FACES = np.array([[0, 1, 2, 4, 5, 6], [0, 1, 3, 4, 9, 7],
                  [0, 2, 3, 6, 8, 7], [1, 2, 3, 5, 8, 9]])
EDGE_DEFINITION = ((0, 1, 3), (1, 2, 4), (2, 0, 5))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def facet_inventory(mesh):
    with np.load(mesh, allow_pickle=False) as source:
        xyz = source["xyz"]
        tet = source["tet"] - 1
        material = source["material"]
        tip = float(source["tip_m"])
        cavity = source["cavity_faces"] - 1
        crack = source["crack_pairs"] - 1
    assert abs(tip + 96e-6) < TOL
    shell_nodes = np.unique(tet[material == 2])
    assert np.all(np.isin(cavity, shell_nodes))
    owner_side = np.sign(xyz[tet[:, :4], 1].mean(axis=1)).astype(np.int8)
    assert np.all(owner_side != 0)
    front = np.flatnonzero((abs(xyz[:, 0] - tip) < TOL) & (abs(xyz[:, 1]) < TOL))
    assert not np.intersect1d(front, crack).size
    planar = abs(xyz[:, 1]) < TOL
    mirrored = defaultdict(dict)
    for facet in FACES:
        plane_ids = tet[:, facet]
        candidates = np.flatnonzero(planar[plane_ids].all(axis=1) & (material == 1))
        for i in candidates:
            face = plane_ids[i]
            assert (abs(xyz[face[3:]] - (xyz[face[[0, 1, 2]]] + xyz[face[[1, 2, 0]]]) * .5) < TOL).all()
            if xyz[face, 0].min() >= tip - TOL:
                key = tuple(sorted(face[:3]))
                side = int(owner_side[i])
                assert side not in mirrored[key]
                mirrored[key][side] = (int(i), face)
    assert all(set(x) == {-1, 1} for x in mirrored.values())
    assert all(np.array_equal(np.sort(x[-1][1]), np.sort(x[1][1])) for x in mirrored.values())
    near = [(own[-1][0], own[1][0], own[-1][1]) for own in mirrored.values()
            if xyz[own[-1][1], 0].max() <= tip + 5e-6 + TOL]
    assert near
    selected = np.asarray([a[2] for a in near])
    scoped_nodes = np.unique(selected)
    assert not np.intersect1d(scoped_nodes, shell_nodes).size
    assert not np.intersect1d(scoped_nodes, cavity).size
    reached_front = np.intersect1d(scoped_nodes, front)
    neighbors = defaultdict(list)
    for i, face in enumerate(selected):
        for a, b, m in EDGE_DEFINITION:
            neighbors[tuple(sorted((face[a], face[b], face[m])))].append(i)
    assert max(map(len, neighbors.values())) == 2
    frontier = [edge for edge, owners in neighbors.items() if len(owners) == 1]
    front_edges = [edge for edge in frontier if np.all(abs(xyz[list(edge), 0] - tip) < TOL)]
    sizes = []
    adjacency = defaultdict(set)
    for owners in neighbors.values():
        if len(owners) == 2:
            a, b = owners
            adjacency[a].add(b)
            adjacency[b].add(a)
    seen = set()
    for i in range(len(selected)):
        if i in seen:
            continue
        stack = [i]
        group = {i}
        while stack:
            for j in adjacency[stack.pop()] - group:
                group.add(j)
                stack.append(j)
        seen |= group
        sizes.append(len(group))
    raw = xyz[selected[:, :3]]
    oriented_normal = np.cross(raw[:, 1] - raw[:, 0], raw[:, 2] - raw[:, 0])
    assert np.all(oriented_normal[:, 1] != 0)
    area = abs(oriented_normal[:, 1]) / 2
    edge_length = np.linalg.norm(raw - np.roll(raw, 1, axis=1), axis=2)
    # Orient each face from negative y to positive y. Midside ordering follows vertex edges.
    selected[oriented_normal[:, 1] < 0] = selected[oriented_normal[:, 1] < 0][:, [0, 2, 1, 5, 4, 3]]
    source_path = mesh.relative_to(ROOT).as_posix()
    metrics = {"source": source_path, "sha256": digest(mesh), "all_ahead_of_tip_epoxy_matching_tri6_pairs": len(mirrored),
               "selected_epoxy_face_count": len(selected), "candidate_area_m2": float(area.sum()),
               "candidate_node_count": len(scoped_nodes), "cavity_nodes_in_candidate": 0, "PMMA_nodes_in_candidate": 0,
               "old_crack_front_node_count": len(front), "covered_old_front_nodes": len(reached_front),
               "covered_old_front_edge_count": len(front_edges),
               "old_front_total_length_m": float(np.ptp(xyz[front, 2])),
               "covered_old_front_length_m": float(sum(np.ptp(xyz[list(edge), 2]) for edge in front_edges)),
               "min_max_triangle_edge_m": [float(edge_length.min()), float(edge_length.max())],
               "face_connected_component_sizes": sorted(sizes, reverse=True),
               "minimum_vertex_radial_clearance_to_outer_capsule_m":
                   float(np.linalg.norm(xyz[scoped_nodes], axis=1).min() - 90e-6),
               "x_domain_m": xyz[scoped_nodes, 0][[np.argmin(xyz[scoped_nodes, 0]), np.argmax(xyz[scoped_nodes, 0])]].tolist()}
    return metrics, [(i + 1, j + 1, *(face + 1), a) for (i, j, _), face, a in zip(near, selected, area)]


def run():
    records = {}
    rows = []
    for level in ("L0", "L1", "L2"):
        metrics, facets = facet_inventory(STAGE / "meshes" / level / "mesh.npz")
        records[level] = metrics
        rows.extend((level, *row) for row in facets)
    with (HERE / "G01_PROSPECTIVE_COHESIVE_FACETS.csv").open("x", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("mesh_level", "lower_owner", "upper_owner", "n1", "n2", "n3", "n12", "n23", "n31", "area_m2"))
        writer.writerows(rows)
    report = {
        "status": "PLANAR_MATRIX_TRI6_FACETS_IDENTIFIED",
        "scope": "Internal epoxy faces within 5 µm ahead of the fixed crack front. No node duplication or native propagation model execution.",
        "matrix_face_band_ends_in_unbroken_ligament": True,
        "historical_v10_result_sha256": digest(OLD_RESULT),
        "levels": records,
        "open_issue": "The 5 µm vertical clipping omits facets which straddle its edge. A per-front conformal insertion needs explicit anchored support and full-front coverage checks. Cohesive process-zone resolution, load domain, and target-material calibration are independent gates.",
    }
    with (HERE / "G01_PROSPECTIVE_COHESIVE_PLANE.json").open("x", encoding="utf8") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run()
