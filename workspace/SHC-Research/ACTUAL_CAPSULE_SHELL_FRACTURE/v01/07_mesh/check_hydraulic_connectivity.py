"""Trace certified open faces on a candidate through-shell mesh."""

from collections import defaultdict, deque
import json
from pathlib import Path

import numpy as np

from audit_inner_seam import HERE, LEVELS, EDGE_SLOTS


def face_edges(face):
    return [tuple(sorted((face[a], face[b]))) + (face[m],) for a, b, m in EDGE_SLOTS]


def mesh_graph(matrix, shell, cavity, original_crack):
    """Join faces only on coincident full P2 edges, through participating regions."""
    all_faces = np.vstack((matrix, shell))
    edges = defaultdict(list)
    for i, face in enumerate(all_faces):
        for edge in face_edges(face):
            edges[edge].append(i)
    assert all(len(owners) <= 2 for owners in edges.values())
    anchors = [set(), set()]
    for k, surface in enumerate((cavity, original_crack)):
        for face in surface:
            for edge in face_edges(face):
                anchors[k].update(edges.get(edge, ()))
    assert anchors[0] and min(anchors[0]) >= len(matrix)
    assert anchors[1] and max(anchors[1]) < len(matrix)
    assert not anchors[0].intersection(anchors[1])
    siblings = [[] for _ in all_faces]
    for owners in edges.values():
        if len(owners) == 2:
            a, b = owners
            siblings[a].append(b)
            siblings[b].append(a)
    return siblings, *anchors


def reachable(graph, cavity_entrance, crack_entrance, certified_faces):
    """Return a minimum-face path when every face has a certified opening.

    A caller may certify a face only from a positive aperture lower bound
    inclusive of its bounding edges and physical scope. This graph test alone
    supplies no aperture, cracks, pressure law or damage criterion.
    """
    assert len(graph) == len(certified_faces)
    seed = sorted(i for i in cavity_entrance if certified_faces[i])
    predecessor = {i: None for i in seed}
    queue = deque(seed)
    while queue:
        face = queue.popleft()
        if face in crack_entrance:
            path = []
            while face is not None:
                path.append(face)
                face = predecessor[face]
            return list(reversed(path))
        for neighbor in graph[face]:
            if certified_faces[neighbor] and neighbor not in predecessor:
                predecessor[neighbor] = face
                queue.append(neighbor)
    return []


def verify_mesh(level):
    with np.load(HERE / level / "G01_SOLID_MESH.npz") as data:
        matrix = data["matrix_cohesive_tri6"]
        shell = data["shell_cohesive_tri6"]
        graph, cavity, crack = mesh_graph(matrix, shell, data["cavity_tri6"], data["crack_tri6"])
    material = np.arange(len(graph)) >= len(matrix)
    bonded = np.zeros(len(graph), dtype=bool)
    assert not reachable(graph, cavity, crack, bonded)
    assert not reachable(graph, cavity, crack, ~material)
    assert not reachable(graph, cavity, crack, material)
    all_open = np.ones(len(graph), dtype=bool)
    path = reachable(graph, cavity, crack, all_open)
    assert path and path[0] in cavity and path[-1] in crack
    assert material[path[0]] and not material[path[-1]]
    all_open[list(cavity)] = False
    assert not reachable(graph, cavity, crack, all_open)
    all_open[:] = True
    all_open[list(crack)] = False
    assert not reachable(graph, cavity, crack, all_open)
    return {"mesh": level, "candidate_faces": len(graph), "cavity_anchor_faces": len(cavity),
            "original_crack_anchor_faces": len(crack),
            "manufactured_all_faces_open_shortest_path_count": len(path),
            "native_faces_qualified_open": 0, "hydraulic_admission": "NOT_EVALUATED"}


def main():
    output = HERE / "HYDRAULIC_TOPOLOGY_MANUFACTURED_TESTS.json"
    assert not output.exists()
    # Coincident points alone never produce graph adjacency.
    face_a, face_b = [1, 2, 3, 4, 5, 6], [1, 7, 8, 9, 10, 11]
    graph, cavity, crack = mesh_graph(np.array([face_b]), np.array([face_a]), [face_a], [face_b])
    assert not reachable(graph, cavity, crack, [True, True])
    checks = {"scope": "MANUFACTURED_CONNECTIVITY_TESTS_ON_ACTUAL_MESH",
              "checks": ["point-only meeting rejected", "co-noded bonded baseline rejected",
                         "shell-only and matrix-only opening rejected", "complete opening connects two domains",
                         "tied cavity seam rejected", "tied original-crack entrance rejected"],
              "meshes": [verify_mesh(level) for level in LEVELS]}
    with output.open("x", encoding="utf8") as stream:
        json.dump(checks, stream, indent=2)
        stream.write("\n")
    print(json.dumps(checks, indent=2))


if __name__ == "__main__":
    main()
