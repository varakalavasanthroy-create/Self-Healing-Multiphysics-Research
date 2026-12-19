"""Audit frozen G01 SOLID187 adjacency for a prospective Mode I cohesive strip."""

from collections import Counter, defaultdict
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re

import numpy as np

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10") / "FULL_NEWTON_RETRY"
CDB = PREVIOUS / "G01_L0_native_solids.cdb"
TIP = -96e-6
TOL = 2e-15
FACES = ((0, 1, 2, 4, 5, 6), (0, 1, 3, 4, 8, 7),
         (1, 2, 3, 5, 9, 8), (2, 0, 3, 6, 7, 9))


def load_model():
    data = CDB.read_bytes()
    pins = json.loads((PREVIOUS / "MECHANICAL_V10_PLAN.json").read_text(encoding="utf8"))
    assert hashlib.sha256(data).hexdigest() == pins["required_original_cdb_sha256"]
    lines = iter(data.decode("ascii").splitlines())
    for line in lines:
        if line.startswith("NBLOCK,"):
            break
    assert next(lines).strip() == "(3i9,6e21.13e3)"
    xyz = np.zeros((155242, 3))
    count = 0
    for line in lines:
        if line.startswith("N,UNBL"):
            break
        n = int(line[:9])
        count += 1
        assert n == count
        xyz[n] = [float(line[27 + 21 * i:48 + 21 * i]) for i in range(3)]
    assert count == 155241
    assert next(lines).startswith("EBLOCK,19,SOLID")
    assert next(lines).strip() == "(19i10)"
    mat = np.zeros(105592, dtype=int)
    conn = np.zeros((105592, 10), dtype=int)
    count = 0
    for line in lines:
        if line.strip() == "-1":
            break
        row = list(map(int, line.split()))
        tail = list(map(int, next(lines).split()))
        count += 1
        assert len(row) == 19 and len(tail) == 2 and row[8] == 10 and row[10] == count
        mat[count] = row[0]
        conn[count] = row[11:] + tail
    assert count == 105591 and int(conn[1:].min()) > 0 and int(conn.max()) == 155241
    assert Counter(mat[1:]) == {1: 94125, 2: 11466}
    assert np.array_equal(np.unique(conn[1:]), np.arange(1, 155242))
    return xyz, mat, conn


def planar_facets(xyz, mat, conn):
    y = xyz[conn[1:, :4], 1]
    side = np.sign(y.sum(axis=1)).astype(int)
    assert side.min() == -1 and side.max() == 1
    assert np.all(np.count_nonzero(abs(y) <= TOL, axis=1) < 4)
    assert not np.any((y.min(axis=1) < -TOL) & (y.max(axis=1) > TOL))
    entries = defaultdict(list)
    for face in FACES:
        nodes = conn[:, face]
        tri = xyz[nodes[1:]]
        # The frozen CDB has exact midpoint nodes up to export rounding.
        assert np.max(abs(tri[:, 3:] - (tri[:, :3] + tri[:, [1, 2, 0]])/2)) < 2e-17
        on_plane = np.max(abs(xyz[nodes, 1]), axis=1) <= TOL
        on_plane[0] = False
        for i in np.flatnonzero(on_plane):
            face_nodes = tuple(int(n) for n in nodes[i])
            entries[tuple(sorted(face_nodes[:3]))].append((int(i), int(mat[i]), int(side[i - 1]), face_nodes))
    return entries, np.r_[0, side]


def integrate_area(xz):
    a, b = xz[1] - xz[0], xz[2] - xz[0]
    return abs(a[0] * b[1] - a[1] * b[0]) / 2


def footprint(xyz, pair):
    xz = xyz[np.asarray(pair[0][3])[:3]][:, [0, 2]]
    return xz, integrate_area(xz)


def report(xyz, mat, conn):
    facets, side = planar_facets(xyz, mat, conn)
    classes = Counter()
    eligible = []
    initial = [[], []]
    unpaired_ahead = []
    shell_nodes = set(conn[mat == 2].flatten())
    boundary_loads = set()
    cavity = set()
    line = re.compile(r"^D,(\d+),", re.M)
    bound_deck = (PREVIOUS / "g01_v10_pv_load.inp").read_text(encoding="ascii")
    boundary_loads.update(int(n) for n in line.findall(bound_deck))
    fluid = (PREVIOUS / "g01_v10_pv_reference.inp").read_text(encoding="ascii")
    scope = fluid.split("NSEL,NONE", 1)[1].split("TYPE,3", 1)[0]
    cavity.update(int(n) for n in re.findall(r"^NSEL,A,NODE,,(\d+)$", scope, re.M))
    assert len(boundary_loads) == 6862 and len(cavity) == 7406
    for pair in facets.values():
        xz, area = footprint(xyz, pair)
        assert area > 0
        classes[(len(pair), tuple(sorted(p[1] for p in pair)))] += 1
        if len(pair) == 1 and pair[0][1] == 1:
            if xz[:, 0].max() <= TIP + TOL:
                initial[int(pair[0][2] > 0)].append((pair[0], area))
            else:
                unpaired_ahead.append((pair, area))
        if len(pair) == 2 and all(p[1] == 1 for p in pair):
            assert pair[0][2] == -pair[1][2]
            assert set(pair[0][3]) == set(pair[1][3])
            if xz[:, 0].min() >= TIP - TOL:
                eligible.append((pair, area))
    assert all(len(x) for x in initial), ([len(x) for x in initial], classes)
    assert len(initial[0]) == len(initial[1]) == 836
    assert not unpaired_ahead
    initial_nodes = [set(n for p, _ in rows for n in p[3]) for rows in initial]
    front = initial_nodes[0] & initial_nodes[1]
    assert all(abs(xyz[n, 0] - TIP) <= TOL for n in front)
    assert len(front) == 211
    board = lambda n: xyz[np.asarray(list(n), dtype=int)]
    summaries = []
    for thickness_um in (2., 3., 4., 5.):
        threshold = TIP + thickness_um * 1e-6
        selected = [(pair, area) for pair, area in eligible if
                    float(xyz[np.asarray(pair[0][3]), 0].max()) <= threshold + TOL
                    and not (set(pair[0][3]) & shell_nodes)]
        if not selected:
            continue
        nodes = set(n for pair, _ in selected for n in pair[0][3])
        connected = layer_components(selected)
        shell_gap = float((np.linalg.norm(board(nodes), axis=1) - 90e-6).min())
        sizes = [np.linalg.norm(xyz[b] - xyz[a]) for pair, _ in selected for
                 a, b in zip(pair[0][3][:3], pair[0][3][1:3] + pair[0][3][:1])]
        summaries.append({"requested_maximum_advance_um": thickness_um, "facet_count": len(selected),
                          "geometric_advance_max_um": float((board(nodes)[:, 0].max()-TIP)*1e6),
                          "y0_polygon_area_m2": sum(area for _, area in selected),
                          "represented_native_front_nodes": len(front & nodes),
                          "connected_components_edge_adjacency": connected, "unique_node_count": len(nodes),
                          "support_or_core_node_count": len(nodes & (boundary_loads | cavity)),
                          "minimum_nodal_clearance_from_ideal_PMMA_outer_radius_m": shell_gap,
                          "facet_edge_min_median_max_um": (np.quantile(sizes,[0,.5,1])*1e6).tolist()})
    for pair, _ in eligible:
        assert all(p[1] == 1 for p in pair)
    return {
        "source_cdb": CDB.relative_to(HERE.parent.parent).as_posix(),
        "solid_nodes": len(xyz) - 1, "original_epoxy_and_pmma_solid_elements": [int((mat == 1).sum()), int((mat == 2).sum())],
        "crack_tip_x_m": TIP, "initial_duplicate_face_count_each_side": [len(rows) for rows in initial],
        "initial_crack_area_m2_each_side": [sum(a for _, a in rows) for rows in initial],
        "initial_intact_shared_front_nodes": len(front),
        "initial_front_z_span_m": [float(board(front)[:, 2].min()), float(board(front)[:, 2].max())],
        "matrix_conforming_ahead_facets_total": len(eligible),
        "matrix_unpaired_facets_ahead": len(unpaired_ahead),
        "planar_facet_groups": {str(k): v for k, v in classes.items()},
        "bounded_strips": summaries,
    }, eligible, initial, side


def layer_components(rows):
    edge_rows = defaultdict(list)
    for index, (pair, _) in enumerate(rows):
        a, b, c = pair[0][3][:3]
        for edge in ((a, b), (b, c), (c, a)):
            edge_rows[tuple(sorted(edge))].append(index)
    adjacent = defaultdict(set)
    for values in edge_rows.values():
        assert len(values) <= 2
        for i in values:
            adjacent[i].update(j for j in values if i != j)
    count = []
    remaining = set(range(len(rows)))
    while remaining:
        queue = [remaining.pop()]
        size = 0
        while queue:
            i = queue.pop()
            size += 1
            unseen = remaining & adjacent[i]
            remaining.difference_update(unseen)
            queue.extend(unseen)
        count.append(size)
    return sorted(count, reverse=True)


def native_interface(xyz, mat, conn, data, eligible, initial, side, law):
    shell = set(conn[mat == 2].ravel())
    strip_limit = TIP + 4e-6
    strip = [(p, a) for p, a in eligible
             if max(xyz[list(p[0][3]), 0]) <= strip_limit + TOL and not (set(p[0][3]) & shell)]
    assert layer_components(strip) == [211]
    old_front = {n for item, _ in initial[0] for n in item[3]} & {n for item, _ in initial[1] for n in item[3]}
    split_nodes = {n for p, _ in strip for n in p[0][3]}
    assert split_nodes.issuperset(old_front) and not split_nodes & shell
    strip_keys = {tuple(sorted(p[0][3][:3])) for p, _ in strip}
    outside = {n for p, _ in eligible if tuple(sorted(p[0][3][:3])) not in strip_keys for n in p[0][3]}
    tied = split_nodes & outside
    assert not tied & old_front, "The cohesive front must span every original front node"
    duplicated = {source: 155243 + i for i, source in enumerate(sorted(split_nodes))}
    remapped = conn.copy()
    edited = []
    for i in np.flatnonzero((mat == 1) & (side == 1)):
        if not set(conn[i]) & split_nodes:
            continue
        remapped[i] = [duplicated.get(int(n), int(n)) for n in conn[i]]
        edited.append(int(i))
    assert np.array_equal(remapped[mat == 2], conn[mat == 2])
    assert np.array_equal(remapped[side == -1], conn[side == -1])
    new_ids = np.arange(155243, 155243 + len(duplicated))
    assert set(new_ids) <= set(remapped.ravel())
    lines = ["! V11 conditional preinserted Mode I matrix plane. V10 cavity already exists.",
             "ALLSEL,ALL", "*GET,v11n0,NODE,0,COUNT", "*GET,v11e0,ELEM,0,COUNT",
             "*IF,v11n0,NE,155242,THEN", "/EXIT,NOSAVE", "*ENDIF",
             "*IF,v11e0,NE,109293,THEN", "/EXIT,NOSAVE", "*ENDIF"]
    for n0, n1 in duplicated.items():
        lines.append(f"N,{n1}," + ",".join(f"{coord:.17e}" for coord in xyz[n0]))
    for elt in edited:
        nodes = remapped[elt]
        lines += [f"EMODIF,{elt},-1," + ",".join(map(str,nodes[:8])),
                  f"EMODIF,{elt},-9," + ",".join(map(str,nodes[8:]))]
    for n0 in sorted(tied):
        for component in ("UX", "UY", "UZ"):
            lines.append(f"CP,NEXT,{component},{n0},{duplicated[n0]}")
    lines += ["ET,90,INTER204", "TB,CZM,90,,,BILI",
              "TBDATA,1," + ",".join(f"{x:.17e}" for x in law),
              "TYPE,90", "MAT,90", "REAL,0", "ESYS,0"]
    rows = []
    for inter, (pair, area) in enumerate(strip, 109294):
        lower, upper = sorted(pair, key=lambda x: x[2])
        assert lower[2] == -1 and upper[2] == 1 and lower[1] == upper[1] == 1
        nodes = lower[3]
        physical = xyz[list(nodes[:3])]
        positive_y = np.cross(physical[1] - physical[0], physical[2] - physical[0])[1]
        if positive_y < 0:
            nodes = tuple(nodes[i] for i in (0, 2, 1, 5, 4, 3))
        a, b, c, ab, bc, ca = nodes
        physical = xyz[list(nodes[:3])]
        normal = np.cross(physical[1] - physical[0], physical[2] - physical[0])
        assert normal[1] > 0 and abs(normal[0]) < 1e-24 and abs(normal[2]) < 1e-24
        assert set(nodes) <= set(remapped[lower[0]])
        assert {duplicated[n] for n in nodes} <= set(remapped[upper[0]])
        bottom = (a, b, c, c, ab, bc, c, ca)
        top = tuple(duplicated[n] for n in bottom)
        lines += [f"EN,{inter}," + ",".join(map(str, bottom[:4] + top[:4])),
                  "EMORE," + ",".join(map(str,bottom[4:] + top[4:]))]
        rows.append((inter, lower[0], upper[0], area, *nodes, *(duplicated[n] for n in nodes)))
    lines += ["ESEL,S,TYPE,,90", "CM,V11_MATRIX_CZM,ELEM",
              "*GET,v11czm,ELEM,0,COUNT", "*IF,v11czm,NE,211,THEN", "/EXIT,NOSAVE", "*ENDIF",
              "ALLSEL,ALL", "ESEL,S,TYPE,,3", "*GET,v11fluid,ELEM,0,COUNT",
              "*IF,v11fluid,NE,3702,THEN", "/EXIT,NOSAVE", "*ENDIF", "ALLSEL,ALL"]
    data.update({
        "scope": "Preinserted prospective path. Matrix is initially intact through the assumed cohesive law, within the 0-50 nm conditional screening range. The remaining ligament, shell and interface are preserved.",
        "active_attempt": "OFFLINE_TOPOLOGY_VERIFIED_NATIVE_WORKBENCH_NOT_EXECUTED",
        "cohesive_elements": len(strip),
        "positive_y_epoxy_solids_remapped": len(edited),
        "duplicated_upper_epoxy_plane_nodes": len(duplicated),
        "prospective_strip_rim_nodes_with_equal_displacement": len(tied),
        "original_tip_nodes_allowed_to_open_only_through_cohesive_law": len(old_front),
        "shell_remapped": 0, "cavity_surface_remapped": 0, "support_nodes_remapped": 0,
        "conservative_x_clearance_to_pmma_solid_m": float(min(xyz[list(shell), 0]) - max(xyz[list(split_nodes), 0])),
        "solid_attribute_retention": "EMODIF negative starting locations alter nodes only.",
        "inter204_orientation": "Positive global y from bottom to top. Node order follows documented K=L=S and O=P=W triangular degeneration.",
        "native_C1_to_C5": law,
        "reference": "https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_INTER204.html",
    })
    return lines, rows


def write_outputs():
    model = load_model()
    data, eligible, initial, side = report(*model)
    matlab = HERE / "MATLAB_V11_FRACTURE_SCREEN.json"
    law = json.loads(matlab.read_text(encoding="utf8"))["cohesive_law"]["C1_to_C5"]
    assert law[0] == 39e6 and law[-1] == 2.5e-5
    lines, rows = native_interface(*model, data, eligible, initial, side, law)
    with (HERE / "G01_COHESIVE_INTERFACE.inp").open("x", encoding="ascii") as stream:
        stream.write("\n".join(lines) + "\n")
    with (HERE / "G01_COHESIVE_FACETS.csv").open("x", encoding="utf8", newline="") as stream:
        out = csv.writer(stream)
        out.writerow(["cohesive_element","negative_y_solid","positive_y_solid","area_m2"] +
                     [f"bottom_{i}" for i in range(1, 7)] + [f"top_{i}" for i in range(1, 7)])
        out.writerows(rows)
    data["file_sha256"] = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (CDB, matlab, HERE / "G01_COHESIVE_INTERFACE.inp", HERE / "G01_COHESIVE_FACETS.csv")
    }
    with (HERE / "G01_COHESIVE_TOPOLOGY.json").open("x", encoding="utf8") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    if parser.parse_args().write:
        write_outputs()
    else:
        result, *_ = report(*load_model())
        print(json.dumps(result, indent=2))
