"""Compare whole native TRI6 facet choices with the solved V11 cohesive footprint."""

from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
V11 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11")
MESHES = HERE.parent / "v20261115_02/meshes"
PIN_FILE = V11 / "G01_PROSPECTIVE_COHESIVE_PLANE.json"
REFERENCE = V11 / "G01_COHESIVE_FACETS.csv"
TOPOLOGY = V11 / "G01_COHESIVE_TOPOLOGY.json"
TIP_M = -96e-6
PLANE_TOL_M = 1e-12
AREA_TOL_UM2 = 1e-8
# Archived mesh.npz uses Gmsh tetra10 order.
FACES = [[0, 1, 2, 4, 5, 6], [0, 1, 3, 4, 9, 7], [0, 2, 3, 6, 8, 7], [1, 2, 3, 5, 8, 9]]


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf8"))


def cross(left, right):
    return left[0] * right[1] - left[1] * right[0]


def area(triangle):
    return abs(cross(triangle[1] - triangle[0], triangle[2] - triangle[0])) * 0.5


def polygon_area(vertices):
    if len(vertices) < 3:
        return 0.
    return abs(sum(cross(vertices[i] - vertices[0], vertices[i+1] - vertices[0])
                   for i in range(1, len(vertices)-1))) * 0.5


def intersection_area(left, right):
    """Sequential half-plane clipping of one convex triangle by the other."""
    orientation = cross(right[1] - right[0], right[2] - right[0])
    assert orientation != 0
    sign = np.sign(orientation)
    result = list(left)
    for a, b in zip(right, np.roll(right, -1, axis=0)):
        if not result:
            break
        clipped = []
        previous = result[-1]
        d_previous = sign * cross(b - a, previous - a)
        for current in result:
            d = sign * cross(b - a, current - a)
            if (d >= 0) != (d_previous >= 0):
                point = previous + (current - previous) * (d_previous / (d_previous - d))
                clipped.append(point)
            if d >= 0:
                clipped.append(current)
            previous, d_previous = current, d
        result = clipped
    return polygon_area(result)


def geometry_chart(coordinates):
    return (coordinates[..., [0, 2]] - [TIP_M, 0.]) * 1e6


def read_mesh(level, pin):
    path = MESHES / level / "mesh.npz"
    assert digest(path) == pin
    with np.load(path, allow_pickle=False) as data:
        assert abs(float(data["tip_m"]) - TIP_M) <= PLANE_TOL_M
        xyz, tet, material = data["xyz"], data["tet"] - 1, data["material"]
    return xyz, tet, material


def target_support(xyz, tet, mat, pins):
    assert digest(REFERENCE) == pins["file_sha256"][REFERENCE.name]
    assert pins["cohesive_elements"] == 211
    with REFERENCE.open(encoding="utf8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    nodes = np.asarray([[int(row[f"bottom_{i}"]) - 1 for i in range(1, 7)] for row in rows])
    lower = np.asarray([int(row["negative_y_solid"]) - 1 for row in rows])
    upper = np.asarray([int(row["positive_y_solid"]) - 1 for row in rows])
    assert len(nodes) == pins["cohesive_elements"]
    assert np.all(mat[lower] == 1) and np.all(mat[upper] == 1)
    assert all(set(face) <= set(tet[a]) and set(face) <= set(tet[b])
               for face, a, b in zip(nodes, lower, upper))
    assert len(np.unique(nodes)) == 636
    faces = geometry_chart(xyz[nodes[:, :3]])
    native = np.asarray([float(row["area_m2"]) * 1e12 for row in rows])
    np.testing.assert_allclose([area(face) for face in faces], native, rtol=1e-11, atol=AREA_TOL_UM2)
    return faces


def candidate_support(xyz, tet, mat):
    planar = np.abs(xyz[:, 1]) <= PLANE_TOL_M
    eligible = (xyz[:, 0] >= TIP_M - PLANE_TOL_M) & planar
    owners = defaultdict(dict)
    for slots in FACES:
        facets = tet[:, slots]
        for parent in np.flatnonzero((mat == 1) & eligible[facets].all(axis=1)):
            ids = facets[parent]
            side = np.sign(xyz[tet[parent, :4], 1].sum())
            key = tuple(sorted(ids[:3]))
            assert side in (-1, 1) and side not in owners[key]
            owners[key][side] = (parent, ids)
    assert all(set(pair) == {-1, 1} for pair in owners.values())
    entries = []
    for pair in owners.values():
        low, high = pair[-1], pair[1]
        assert set(low[1]) == set(high[1])
        points = xyz[low[1]]
        expected = (points[:3] + points[[1, 2, 0]]) / 2
        np.testing.assert_allclose(points[3:], expected, rtol=0, atol=PLANE_TOL_M)
        entries.append((low[0] + 1, high[0] + 1, tuple(low[1][:3] + 1), geometry_chart(points[:3])))
    return entries


def compare(target, candidates):
    extent_min = target.min(axis=1)
    extent_max = target.max(axis=1)
    area_target = sum(area(face) for face in target)
    records = []
    independent_overlap = np.zeros(len(target))
    for lower, upper, ids, triangle in candidates:
        a = area(triangle)
        lo, hi = triangle.min(axis=0), triangle.max(axis=0)
        nearby = np.flatnonzero(np.all(extent_max >= lo, axis=1) & np.all(extent_min <= hi, axis=1))
        parts = np.asarray([intersection_area(triangle, target[i]) for i in nearby])
        overlap = float(parts.sum())
        assert overlap <= a + AREA_TOL_UM2
        independent_overlap[nearby] += parts
        if overlap > AREA_TOL_UM2:
            records.append((lower, upper, ids, a, min(a, overlap)))
    per_facet_area = [area(face) for face in target]
    np.testing.assert_allclose(independent_overlap, per_facet_area, rtol=1e-9, atol=AREA_TOL_UM2)
    interior = [row for row in records if row[3] - row[4] <= AREA_TOL_UM2]
    touched = [row for row in records if row[4] > AREA_TOL_UM2]
    majority = [row for row in records if 2 * row[4] >= row[3]]

    def summarize(selection):
        union = sum(row[3] for row in selection)
        common = sum(row[4] for row in selection)
        missed = max(0., area_target - common)
        outside = max(0., union - common)
        return {
            "facet_count": len(selection),
            "selected_area_um2": union,
            "matched_overlap_um2": common,
            "target_area_missing_percent": missed / area_target * 100,
            "outside_area_over_target_percent": outside / area_target * 100,
            "symmetric_difference_over_target_percent": (missed + outside) / area_target * 100,
        }

    partial = len(touched) - len(interior)
    return {
        "conforming_epoxy_pairs_ahead_of_tip": len(candidates),
        "target_partition_overlap_area_max_error_um2": float(np.max(abs(independent_overlap - per_facet_area))),
        "exact_same_facet_union_available": partial == 0,
        "facets_crossing_frozen_strip_boundary": partial,
        "contained_only": summarize(interior),
        "all_intersecting": summarize(touched),
        "best_whole_facet_area_match": summarize(majority),
    }, records


def verify_geometry():
    base = np.asarray([[0., 0.], [2., 0.], [0., 2.]])
    partial = base + [1., 0.]
    assert intersection_area(base, base) == 2.
    assert intersection_area(base, base[::-1]) == 2.
    assert intersection_area(base, partial) == .5
    assert intersection_area(partial, base) == .5
    assert intersection_area(base, base + [2., 0.]) == 0.


def main():
    verify_geometry()
    pins = read_json(PIN_FILE)["levels"]
    topology = read_json(TOPOLOGY)
    target = target_support(*read_mesh("L0", pins["L0"]["sha256"]), topology)
    target_area = sum(area(face) for face in target)
    findings = {}
    records = []
    for level in ("L0", "L1", "L2"):
        case, intersections = compare(target, candidate_support(*read_mesh(level, pins[level]["sha256"])))
        case["source_mesh_sha256"] = pins[level]["sha256"]
        findings[level] = case
        records.extend((level, lower, upper, *ids, a, overlap, overlap / a)
                       for lower, upper, ids, a, overlap in intersections)
    assert findings["L0"]["exact_same_facet_union_available"]
    assert findings["L0"]["contained_only"]["facet_count"] == len(target)
    report = {
        "status": "REFINED_ARCHIVE_WHOLE_FACET_MATCH_REJECTED"
                  if not all(findings[k]["exact_same_facet_union_available"] for k in ("L1", "L2"))
                  else "REFINED_ARCHIVE_WHOLE_FACET_MATCH_AVAILABLE",
        "reference_facet_map_sha256": digest(REFERENCE),
        "reference_facet_count": len(target),
        "reference_footprint_area_um2": target_area,
        "facet_intersection_area_tolerance_um2": AREA_TOL_UM2,
        "method": "Exact triangle half-plane clipping in micrometre (x-tip,z) chart. Straight-sided TRI6 footprints. Each positive overlap partitions the solved V11 footprint. Including a whole facet iff at least half its area overlaps minimizes symmetric difference over unconstrained complete native facets.",
        "levels": findings,
        "remesh_requirement": "Recover the exact V11 polygon boundary into the planar epoxy CAD partition before local remeshing, with shared boundary edges on both sides. The existing crack and intact shell/cavity remain unchanged. Revalidate positive Jacobians, whole-facet area, connected full-front coverage, original gap, tied interface and cavity metadata before solving.",
        "scope": "Geometry comparison only. No mesh/solver/case mutation. The trial is conditioned on the archived straight-sided facet footprints and does not establish physical initiation.",
    }
    with (HERE / "G01_COHESIVE_FOOTPRINT_MATCH_V12.csv").open("x", newline="", encoding="utf8") as stream:
        table = csv.writer(stream)
        table.writerow(("mesh_level", "lower_owner", "upper_owner", "corner_1", "corner_2", "corner_3",
                        "native_facet_area_um2", "overlap_with_solved_V11_um2", "native_facet_overlap_fraction"))
        table.writerows(records)
    with (HERE / "G01_COHESIVE_FOOTPRINT_MATCH_V12.json").open("x", encoding="utf8") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    for name, result in findings.items():
        print(name, result["facets_crossing_frozen_strip_boundary"], result["best_whole_facet_area_match"])


if __name__ == "__main__":
    main()
