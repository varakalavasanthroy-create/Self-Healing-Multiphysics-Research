"""Recover the solved V11 footprint as an exact planar boundary on archived G01 CAD."""

from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sys

import numpy as np

from audit_matched_cohesive_footprint_v12 import MESHES, PIN_FILE, ROOT, digest, read_json

HERE = Path(__file__).resolve().parent
V11 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11")
REFERENCE = V11 / "G01_COHESIVE_FACETS.csv"
BASE_CAD = MESHES / "L0/geometry.brep"
OUT = HERE / "G01_MATCHED_STRIP_CAD"


def chart_area(points):
    xz = points[:, [0, 2]]
    shifted = xz - xz.mean(axis=0)
    return abs(float(np.sum(shifted[:, 0] * np.roll(shifted[:, 1], -1)
                            - shifted[:, 1] * np.roll(shifted[:, 0], -1)))) / 2


def strip_boundary_mm():
    pin = read_json(V11 / "G01_COHESIVE_TOPOLOGY.json")
    assert digest(REFERENCE) == pin["file_sha256"][REFERENCE.name]
    mesh = MESHES / "L0/mesh.npz"
    assert digest(mesh) == read_json(PIN_FILE)["levels"]["L0"]["sha256"]
    with np.load(mesh, allow_pickle=False) as data:
        xyz = data["xyz"] * 1e3
    with REFERENCE.open(encoding="utf8", newline="") as source:
        triangles = [[int(row[f"bottom_{i}"]) - 1 for i in (1, 2, 3)] for row in csv.DictReader(source)]
    edges = Counter(tuple(sorted((triangle[i], triangle[(i + 1) % 3])))
                    for triangle in triangles for i in range(3))
    boundary = defaultdict(list)
    for (a, b), owners in edges.items():
        assert owners in (1, 2)
        if owners == 1:
            boundary[a].append(b)
            boundary[b].append(a)
    assert all(len(neighbors) == 2 for neighbors in boundary.values())
    start = min(boundary)
    cycle = [start, boundary[start][0]]
    while cycle[-1] != start:
        nxt, = (i for i in boundary[cycle[-1]] if i != cycle[-2])
        assert nxt not in cycle or nxt == start
        cycle.append(nxt)
    assert len(cycle) == len(boundary) + 1
    raw = xyz[np.asarray(cycle[:-1])]
    assert np.max(abs(raw[:, 1])) < 1e-12
    assert np.isclose(chart_area(raw), sum(chart_area(xyz[np.asarray(face)]) for face in triangles),
                      rtol=1e-12)
    # Remove precisely collinear subdivisions, typically along the original straight crack front.
    incoming, outgoing = raw - np.roll(raw, 1, axis=0), np.roll(raw, -1, axis=0) - raw
    cross = np.linalg.norm(np.cross(incoming, outgoing), axis=1)
    dot = np.sum(incoming * outgoing, axis=1)
    scale = np.linalg.norm(incoming, axis=1) * np.linalg.norm(outgoing, axis=1)
    points = raw[(cross >= 1e-9 * scale) | (dot < 0.)].copy()
    points[:, 1] = 0.
    assert np.isclose(chart_area(points), chart_area(raw), rtol=1e-12)
    return raw, points


def build():
    assert not OUT.exists()
    raw, polygon = strip_boundary_mm()
    assert digest(BASE_CAD) == digest(MESHES / "L1/geometry.brep") == digest(MESHES / "L2/geometry.brep")
    sys.path.insert(0, str(ROOT / "microcapsule_geometry_library/vendor"))
    import gmsh

    gmsh.initialize()
    gmsh.option.setNumber("General.NumThreads", 1)
    gmsh.option.setNumber("General.Terminal", 1)
    gmsh.model.add("G01 V11 exact cohesive footprint")
    try:
        occ = gmsh.model.occ
        occ.importShapes(str(BASE_CAD))
        occ.synchronize()
        original_volumes = gmsh.model.getEntities(3)
        before = np.array([occ.getMass(*volume) for volume in original_volumes])
        assert len(before) and np.min(before) > 0
        points = [occ.addPoint(*point) for point in polygon]
        edges = [occ.addLine(a, b) for a, b in zip(points, points[1:] + points[:1])]
        face = occ.addPlaneSurface([occ.addCurveLoop(edges)])
        total_area = chart_area(polygon)
        assert np.isclose(occ.getMass(2, face), total_area, rtol=1e-10)
        _, mapping = occ.fragment(original_volumes, [(2, face)])
        occ.synchronize()
        new_volumes = gmsh.model.getEntities(3)
        assert len(new_volumes) == len(original_volumes)
        descendants = [[tag for dim, tag in parts if dim == 3] for parts in mapping[:-1]]
        assert all(len(group) == 1 for group in descendants)
        assert len(set(group[0] for group in descendants)) == len(new_volumes)
        after = np.array([occ.getMass(3, group[0]) for group in descendants])
        np.testing.assert_allclose(after, before, rtol=1e-9, atol=1e-14)
        cohesive_faces = [tag for dim, tag in mapping[-1] if dim == 2]
        assert len(cohesive_faces) == 1, cohesive_faces
        actual_area = sum(occ.getMass(2, tag) for tag in cohesive_faces)
        assert np.isclose(actual_area, total_area, rtol=1e-8), (actual_area, total_area)
        neighbors = [list(map(int, gmsh.model.getAdjacencies(2, tag)[0])) for tag in cohesive_faces]
        assert all(len(group) == 2 for group in neighbors)
        for face_tag in cohesive_faces:
            bb = occ.getBoundingBox(2, face_tag)
            assert bb[3] < -.092 and max(abs(bb[1]), abs(bb[4])) < 1e-6
        OUT.mkdir()
        cads = OUT / "G01_V11_EXACT_STRIP_PARTITION.brep"
        gmsh.write(str(cads))
        with (OUT / "G01_FROZEN_POLYGON_MM.csv").open("x", newline="", encoding="utf8") as stream:
            table = csv.writer(stream)
            table.writerow(("sequence", "x_mm", "y_mm", "z_mm"))
            table.writerows((index, *point) for index, point in enumerate(polygon, 1))
        report = {
            "status": "PASS_EXACT_CAD_COHESIVE_FOOTPRINT",
            "Gmsh_version": gmsh.__version__,
            "source_brep": BASE_CAD.relative_to(ROOT).as_posix(),
            "source_brep_sha256": digest(BASE_CAD),
            "generated_brep_sha256": digest(cads),
            "native_archive_geometry_count_unchanged": len(original_volumes),
            "max_relative_volume_change": float(np.max(abs(after / before - 1))),
            "original_volume_tags": [tag for _, tag in original_volumes],
            "mapped_volume_tags": [group[0] for group in descendants],
            "original_volume_mm3": before.tolist(),
            "mapped_volume_mm3": after.tolist(),
            "frozen_footprint_area_um2": total_area * 1e6,
            "OCC_cohesive_face_area_um2": actual_area * 1e6,
            "original_boundary_vertex_count": len(raw),
            "boundary_vertices_after_collinear_cleaning": len(polygon),
            "Gmsh_model_cohesive_surface_tags_before_export": cohesive_faces,
            "cohesive_surface_adjacent_volume_tags": neighbors,
            "limitation": "Read-only CAD geometry reconstruction. No tetrahedral mesh or native solve has been generated or dispatched by this script. BREP reload may renumber tags; regenerate using the recorded planar trace.",
            "primary_reference": "https://www.gmsh.info/doc/texinfo/gmsh.html",
        }
        with (OUT / "MATCHED_CAD_VALIDATION.json").open("x", encoding="utf8") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
        print(json.dumps(report, indent=2))
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    build()
