"""Replace four bounded wall patches on the archived V07 L1 static fixture."""

import json
from collections import defaultdict
from pathlib import Path
import re
import sys

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
V07 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07")
sys.path.insert(0, str(V07))
from meniscus_geometry_v07 import FOLDER, HALF, HEIGHT, LOWER, MESH, ROOT, UPPER, digest, intersect

sys.path.insert(0, str(ROOT / "microcapsule_geometry_library/vendor"))
import gmsh

ORIGINAL = MESH.with_name("CFD01_fluent.msh")
OUTPUT = HERE / "WALL_ALIGNED_FIXTURE"
UM = 1e-6
ZONE_INFO = {
    3: ("interior", "interior", 2),
    4: ("wall", "solid_wall", 3),
    6: ("pressure-outlet", "gas_vent", 5),
    7: ("pressure-outlet", "crack_exit", 5),
}
FACE_HEADER = re.compile(r"\(13 \(([0-9a-f]+) ([0-9a-f]+) ([0-9a-f]+) [0-9a-f]+ 2\)\(")


def read_zones(path):
    zones = {}
    current = None
    for line in path.read_text(encoding="ascii").splitlines():
        match = FACE_HEADER.fullmatch(line)
        if match:
            zone, first, last = (int(token, 16) for token in match.groups())
            assert current is None and zone not in zones
            current = (zone, last - first + 1, [])
        elif current:
            zone, count, rows = current
            if line == "))":
                assert len(rows) == count
                zones[zone] = np.asarray(rows, dtype=int)
                current = None
            else:
                rows.append([int(token, 16) for token in line.split()])
    assert current is None and zones.keys() == ZONE_INFO.keys()
    return zones


def edge_key(a, b):
    return min(a, b), max(a, b)


def directed_edges(nodes):
    return zip(nodes, (*nodes[1:], nodes[0]))


def cell_geometry(vertices):
    """Return signed area, geometric centroid, and smallest corner angle."""
    q = vertices - vertices[0]
    following = np.roll(q, -1, axis=0)
    cross = np.cross(q, following)
    area = 0.5 * np.sum(cross)
    assert area > 0
    centroid = vertices[0] + (cross @ (q + following)) / (6 * area)
    preceding = np.roll(q, 1, axis=0) - q
    outgoing = following - q
    angles = np.degrees(np.arctan2(np.abs(np.cross(preceding, outgoing)),
                                  np.einsum("ij,ij->i", preceding, outgoing)))
    assert np.min(angles) > 0 and np.all(np.cross(outgoing, preceding) > 0)
    return area, centroid, np.min(angles)


def topology(cells):
    faces = {}
    for owner, nodes in enumerate(cells, 1):
        for a, b in directed_edges(nodes):
            key = edge_key(a, b)
            if key in faces:
                prior = faces[key]
                assert prior[:2] == [b, a] and prior[3] == 0
                prior[3] = owner
            else:
                faces[key] = [a, b, owner, 0]
    return faces


def polygon_boundary(cells):
    outside = {int(a): int(b) for a, b, _, other in topology(cells).values() if other == 0}
    assert len(outside) == len(set(outside.values()))
    loop = [next(iter(outside))]
    while outside[loop[-1]] != loop[0]:
        loop.append(outside[loop[-1]])
        assert len(loop) <= len(outside)
    assert len(loop) == len(outside), "Patch is not a disk"
    return loop


def build_remainder(points, loop, patch_name):
    gmsh.model.add(patch_name)
    try:
        tags = [gmsh.model.geo.addPoint(x / UM, y / UM, 0., 0.95)
                for x, y in (points[node] for node in loop)]
        edges = [gmsh.model.geo.addLine(a, b) for a, b in directed_edges(tags)]
        surface = gmsh.model.geo.addPlaneSurface([gmsh.model.geo.addCurveLoop(edges)])
        gmsh.model.geo.synchronize()
        for curve in edges:
            gmsh.model.mesh.setTransfiniteCurve(curve, 2)
        gmsh.model.mesh.generate(2)

        lookup = {}
        for tag, index in zip(tags, loop):
            ids, xy, _ = gmsh.model.mesh.getNodes(0, tag)
            assert len(ids) == 1 and np.linalg.norm(xy[:2] * UM - points[index]) < 1e-17
            lookup[int(ids[0])] = index
        for curve in edges:
            assert len(gmsh.model.mesh.getNodes(1, curve)[0]) == 0
        ids, coordinates, _ = gmsh.model.mesh.getNodes(2, surface)
        for tag, xy in zip(ids, coordinates.reshape(-1, 3)[:, :2] * UM):
            lookup[int(tag)] = len(points)
            points.append(xy)
        types, _, conns = gmsh.model.mesh.getElements(2, surface)
        assert list(types) == [2] and len(conns[0]) % 3 == 0
        cells = []
        for a, b, c in conns[0].reshape(-1, 3):
            n = lookup[a], lookup[b], lookup[c]
            p, q, r = [points[node] for node in n]
            cells.append(n if np.cross(q - p, r - p) > 0 else (n[0], n[2], n[1]))
        assert set(edge_key(*pair) for pair in directed_edges(polygon_boundary(cells))) == set(
            edge_key(*pair) for pair in directed_edges(loop))
        return cells
    finally:
        gmsh.model.remove()


def matched_heights(target):
    # Trapezoidal area centroid measured from the straight wall.
    def centroid(h):
        a, b = h[:-1], h[1:]
        return (a*a + a*b + b*b) / (3 * (a+b))

    def objective(h):
        return np.r_[(centroid(h) - target), .12 * np.diff(h)]

    fit = least_squares(objective, np.full(len(target) + 1, 2 * target.mean()),
                        bounds=(.45, .95), ftol=1e-13, xtol=1e-13, gtol=1e-13)
    assert fit.success
    # Keep the original mean centroid height so the comparison changes cell topology.
    h = fit.x * (target.mean() / centroid(fit.x).mean())
    return h, centroid(h)


def create_wall_patch(points, original, triangle_bounds, zones, x_arc, y_wall, occupied, name):
    source_points = np.asarray(points)
    wall = zones[4]
    p = source_points[wall[:, :2] - 1]
    midpoint = p.mean(axis=1)
    selection = np.all(np.abs(p[:, :, 1] - y_wall) < 1e-12, axis=1)
    selection &= np.abs(midpoint[:, 0] - x_arc) <= 4*UM
    rows = wall[selection]
    assert len(rows) == 6
    chain = polygon_boundary_chain(rows[:, :2] - 1)
    wall_points = source_points[chain]
    old_cells = rows[:, 2] - 1
    wall_mid = p[selection].mean(axis=1)
    assert len(set(old_cells)) == len(old_cells)
    target = {edge_key(*nodes): abs(source_points[original[cell], 1].mean() - y_wall) / UM
              for nodes, cell in zip(rows[:, :2] - 1, old_cells)}
    old_heights = np.asarray([target[edge_key(a,b)] for a, b in zip(chain[:-1], chain[1:])])
    new_heights, targets_readback = matched_heights(old_heights)

    # All old triangles intersecting this rectangular supercover can change.
    lower, upper = np.min(wall_mid[:, 0]), np.max(wall_mid[:, 0])
    x_lo, x_hi = lower - 2 * UM, upper + 2 * UM
    y_end = y_wall - np.sign(y_wall) * 1.55 * UM
    y_lo, y_hi = sorted([y_wall, y_end])
    x_min, y_min, x_max, y_max = triangle_bounds.T
    marked = ((x_min <= x_hi) & (x_max >= x_lo) & (y_min <= y_hi) & (y_max >= y_lo))
    removed = np.flatnonzero(marked)
    assert set(old_cells) <= set(removed) and not set(removed) & occupied
    loop = polygon_boundary([tuple(original[i]) for i in removed])
    start = loop.index(chain[0])
    loop = loop[start:] + loop[:start]
    assert loop[:len(chain)] == chain and len(loop) > len(chain)

    next_nodes = list(range(len(points), len(points) + len(chain)))
    shifted = wall_points.copy()
    shifted[:, 1] -= np.sign(y_wall) * new_heights * UM
    points.extend(shifted)
    quads = [(a,b,d,c) for a,b,c,d in zip(chain[:-1],chain[1:],next_nodes[:-1],next_nodes[1:])]
    remainder = [chain[0], *next_nodes, *loop[len(chain)-1:]]
    triangles = build_remainder(points, remainder, name)
    occupied.update(removed)
    angles = []
    centroid_errors = []
    for quad, target_height, target_fitted in zip(quads, old_heights, targets_readback):
        _, centroid, angle = cell_geometry(np.asarray([points[i] for i in quad]))
        h = abs(centroid[1] - y_wall) / UM
        assert abs(h - target_fitted) < 1e-11
        angles.append(angle)
        centroid_errors.append((h-target_height)/target_height)
    return triangles, quads, {
        "arc_x_m": float(x_arc),
        "wall_y_m": float(y_wall),
        "original_triangles_removed": len(removed),
        "new_triangles": len(triangles),
        "wall_quadrilaterals": len(quads),
        "old_first_wall_cell_centroid_um_in_wall_order": old_heights.tolist(),
        "new_first_wall_cell_centroid_um_in_wall_order": targets_readback.tolist(),
        "wall_mean_centroid_relative_change": float(targets_readback.mean()/old_heights.mean()-1.),
        "wall_face_centroid_relative_changes": centroid_errors,
        "minimum_quadrilateral_corner_deg": float(min(angles)),
        "same_original_wall_edges": len(wall_points)-1,
    }


def polygon_boundary_chain(edges):
    next_node = dict((int(a), int(b)) for a,b in edges)
    starts = next_node.keys() - set(next_node.values())
    assert len(starts) == 1
    nodes = [starts.pop()]
    while nodes[-1] in next_node:
        nodes.append(next_node[nodes[-1]])
    assert len(nodes) == len(edges) + 1
    return nodes


def write_mesh(path, points, cells, zones):
    count = len(cells)
    lines = [
        '(0 "G01 V11 static meniscus fixture; SI; preserved L1 boundary edges and zones")',
        "(2 2)", f"(10 (0 1 {len(points):x} 0))", f"(10 (1 1 {len(points):x} 1 2)(",
    ]
    lines.extend(f"{x:.17e} {y:.17e}" for x, y in points)
    lines.extend(["))", f"(12 (0 1 {count:x} 0))", f"(12 (2 1 {count:x} 1 0)("])
    types = [str(1 if len(cell)==3 else 3) for cell in cells]
    lines.extend(" ".join(types[start : start+40]) for start in range(0, count, 40))
    lines.extend(["))",f"(13 (0 1 {sum(map(len,zones.values())):x} 0))"])
    first = 1
    for zone, rows in zones.items():
        last = first + len(rows) - 1
        lines.append(f"(13 ({zone:x} {first:x} {last:x} {ZONE_INFO[zone][2]:x} 2)(")
        lines.extend(" ".join(f"{int(v):x}" for v in row) for row in rows)
        lines.append("))")
        first = last + 1
    lines.append("(39 (2 fluid fluid)())")
    lines.extend(f"(39 ({z:x} {kind} {name})())" for z,(kind,name,_) in ZONE_INFO.items())
    with path.open("x", encoding="ascii") as stream:
        stream.write("\n".join(lines) + "\n")


def prepare():
    reference = json.loads((FOLDER / "MENISCUS_REFERENCE.json").read_text(encoding="utf-8"))
    assert digest(MESH) == reference["mesh_sha256"]
    with np.load(MESH) as native:
        old_points, old_cells, old_areas = native["points"], native["triangles"], native["areas"]
    assert len(old_cells) == reference["mesh_cells"] == 14981
    old_faces = read_zones(ORIGINAL)
    old_boundary_map = {edge_key(a-1,b-1): zone for zone,rows in old_faces.items()
                        if zone != 3 for a,b,_,_ in rows}
    verts = old_points[old_cells]
    bounds = np.hstack((verts.min(axis=1), verts.max(axis=1)))
    points = list(old_points.copy())
    changed = set()
    patches = []
    states = []
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.40)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 1.20)
    try:
        for axis_name,x in zip(("left", "right"), np.asarray([LOWER, UPPER])*HEIGHT):
            for wall_name,y in zip(("bottom", "top"), np.asarray([-HALF, HALF])*HEIGHT):
                key = f"{axis_name}_{wall_name}"
                triangles, quads, stats = create_wall_patch(points, old_cells, bounds, old_faces,
                                                            x, y, changed, key)
                patches.extend(triangles)
                patches.extend(quads)
                states.append(stats)
    finally:
        gmsh.finalize()
    cells = [tuple(nodes) for i,nodes in enumerate(old_cells) if i not in changed] + patches

    # Confirm every external face remains the same edge on the same boundary zone.
    external = {edge for edge, face in topology(cells).items() if face[-1] == 0}
    assert external == set(old_boundary_map), "External footprint or segmentation changed"
    used = sorted({node for cell in cells for node in cell})
    points = np.asarray(points)[used]
    relabel = {old:new for new,old in enumerate(used)}
    boundary_map = {edge_key(relabel[a],relabel[b]): z for (a,b),z in old_boundary_map.items()}
    cells = [tuple(relabel[node] for node in row) for row in cells]
    zones = defaultdict(list)
    adj = [[] for _ in cells]
    for edge, row in topology(cells).items():
        a,b,left,right = row
        if right:
            adj[left-1].append(right-1)
            adj[right-1].append(left-1)
        zones[3 if right else boundary_map[edge]].append((a+1,b+1,left,right))
    zones = {z:np.asarray(zones[z], dtype=int) for z in ZONE_INFO}
    stack, seen = [0], {0}
    while stack:
        for other in adj[stack.pop()]:
            if other not in seen:
                seen.add(other)
                stack.append(other)
    assert len(seen) == len(cells), "Modified mesh is not connected"
    assert all(len(zones[z]) == len(old_faces[z]) for z in (4, 6, 7))

    area, centres, angles, alpha = [], [], [], []
    for cell in cells:
        poly = points[list(cell)]
        a, centre, angle = cell_geometry(poly)
        volume_fraction = 0.
        if poly[:,0].min() < UPPER * HEIGHT and poly[:,0].max() > LOWER * HEIGHT:
            assert np.max(abs(poly[:,1])) <= (HALF + 1e-12)*HEIGHT
            volume_fraction = intersect(poly/HEIGHT)*HEIGHT**2/a
        area.append(a)
        centres.append(centre)
        angles.append(angle)
        alpha.append(volume_fraction)
    areas, centres, angles, alpha = map(np.asarray, (area, centres, angles, alpha))
    assert np.min(alpha) >= -2e-12 and np.max(alpha) <= 1 + 2e-12
    alpha = np.clip(alpha, 0., 1.)
    alpha[alpha < 1e-12] = 0.
    alpha[alpha > 1.-1e-12] = 1.
    exact_area = reference["geometric_liquid_area_per_unit_depth_m2"]
    actual_area = float(alpha @ areas)
    assert abs(actual_area/exact_area - 1.) < 1e-10
    assert abs(areas.sum()/old_areas.sum()-1.) < 1e-13
    cell_size = np.asarray([len(cell) for cell in cells])
    quad = cell_size == 4
    assert int(quad.sum()) == 24
    left_untouched = len(old_cells) - len(changed)
    assert np.all(angles[-len(patches):] >= 8.)
    assert max(abs(x) for s in states for x in s["wall_face_centroid_relative_changes"]) < .15

    OUTPUT.mkdir(exist_ok=False)
    m = OUTPUT/"CFD01_wall_aligned.msh"
    mesh = OUTPUT/"MIXED_TOPOLOGY.npz"
    vof = OUTPUT/"MENISCUS_INITIAL_GEOMETRY.npz"
    write_mesh(m, points, cells, zones)
    assert all(np.array_equal(read_zones(m)[z], rows) for z,rows in zones.items())
    np.savez_compressed(mesh, points=points, centres=centres, areas=areas, cell_size=cell_size,
                        cell_nodes=np.concatenate(cells), offsets=np.r_[0,np.cumsum(cell_size)],
                        face_zone_ids=np.concatenate([np.full(len(rows), z) for z,rows in zones.items()]),
                        faces=np.vstack(list(zones.values())),
                        source_faces=np.vstack(list(old_faces.values())),
                        minimum_corner_deg=angles)
    np.savez_compressed(vof, centres=centres, areas=areas, alpha=alpha)
    report = {
        **reference,
        "classification": "V11 local mixed-topology static vent test on the exact V07 L1 footprint",
        "mesh_cells": len(cells),
        "wall_quadrilateral_cells": int(quad.sum()),
        "changed_original_triangles": len(changed),
        "unchanged_triangles": left_untouched,
        "nodes": len(points),
        "mixed_initial_cells": int(((alpha > 1e-8) & (alpha < 1.-1e-8)).sum()),
        "mixed_initial_quadrilaterals": int((quad & (alpha > 1e-8) & (alpha < 1.-1e-8)).sum()),
        "unchanged_external_wall_and_outlet_edges": True,
        "boundary_zone_counts": {ZONE_INFO[z][1]:len(rows) for z,rows in zones.items() if z != 3},
        "fluid_area_relative_change_from_baseline": float(areas.sum()/old_areas.sum()-1.),
        "initialized_liquid_area_per_unit_depth_m2": actual_area,
        "relative_liquid_area_error": float(actual_area/exact_area-1.),
        "minimum_corner_deg_new_cells": float(angles[-len(patches):].min()),
        "minimum_corner_deg_quadrilaterals": float(angles[quad].min()),
        "matching_recipe": "Same exact external vertices and zone edges. Four local cavity patches, old wall faces and fitted first wall-cell centroid heights, straight fluid-normal sides, local conformal triangle remesh outside the quadrilaterals.",
        "patch_quality": states,
        "legacy_fluent_format_reference": "https://ansyshelp.ansys.com/public/views/secured/corp/v252/en/flu_ug/tgd_user_format_gridsect.html",
        "baseline_topology_sha256": digest(MESH),
        "baseline_mesh_sha256": digest(ORIGINAL),
        "mesh_sha256": digest(mesh),
        "fluent_mesh_sha256": digest(m),
        "vof_sha256": digest(vof),
        "solver_readback_status": "PENDING_NATIVE_REGISTRATION",
    }
    (OUTPUT/"REPORT.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    prepare()
