"""Refine only the neighborhood of the 30 µm circular interface on the retained mesh."""
from collections import defaultdict
import hashlib
import json
import re

import numpy as np

from circle_cell_geometry import HERE, RADIUS, SOURCE_MESH, cell_fractions, cross

SOURCE_PATCH = SOURCE_MESH.with_name("CFD01_fluent.msh")
NEAR = 5e-6
ZONES = {3: ("interior","interior",2), 4: ("wall","solid_wall",3),
         6: ("pressure-outlet","gas_vent",5), 7: ("pressure-outlet","crack_exit",5)}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def original_boundaries():
    zone = None
    boundaries = {}
    for line in SOURCE_PATCH.read_text().splitlines():
        start = re.fullmatch(r"\(13 \(([0-9a-f]+) [0-9a-f]+ [0-9a-f]+ [0-9a-f]+ 2\)\(", line)
        if start:
            zone = int(start[1],16)
        elif line == "))":
            zone = None
        elif zone in (4,6,7):
            a,b,owner,neighbor = (int(x,16) for x in line.split())
            assert owner > 0 and neighbor == 0
            edge = tuple(sorted((a-1,b-1)))
            assert edge not in boundaries
            boundaries[edge] = zone
    assert len(boundaries) == 851
    return boundaries


def quality(vertices):
    edges = np.roll(vertices, -1, axis=1) - vertices
    twice_area = cross(edges[:, 0],-edges[:, 2])
    return 2*np.sqrt(3.)*twice_area/np.einsum("ijk,ijk->i",edges,edges)


def refine(points, cells, selected):
    all_points = list(points)
    edge_midpoints = {}
    for tri in cells[selected]:
        for a,b in zip(tri,np.roll(tri,-1)):
            edge = tuple(sorted((a,b)))
            if edge not in edge_midpoints:
                edge_midpoints[edge] = len(all_points)
                all_points.append(.5*(points[a]+points[b]))
    new_points = np.asarray(all_points)
    new_cells = []
    for tri in cells:
        mids = [edge_midpoints.get(tuple(sorted((a,b)))) for a,b in zip(tri,np.roll(tri,-1))]
        active = [j for j,p in enumerate(mids) if p is not None]
        if not active:
            new_cells.append(tri.tolist())
        elif len(active) == 1:
            i = active[0]
            a,b,c = tri[[i,(i+1)%3,(i+2)%3]]
            m = mids[i]
            new_cells.extend([[a,m,c],[m,b,c]])
        elif len(active) == 2:
            i = next(j for j,m in enumerate(mids) if m is None)
            a,b,c = tri[[(i+1)%3,(i+2)%3,i]]
            p,q = mids[(i+1)%3],mids[(i+2)%3]
            options = ([[a,p,c],[p,q,c]], [[a,p,q],[a,q,c]])
            new_cells.extend(max(options,key=lambda rows: quality(new_points[rows]).min()))
            new_cells.append([p,b,q])
        else:
            a,b,c = tri
            p,q,r = mids
            new_cells.extend([[a,p,r],[p,b,q],[r,q,c],[p,q,r]])
    return new_points,np.asarray(new_cells)


def save_mesh(folder, points, tris, boundaries):
    faces = {}
    neighbors = [[] for _ in tris]
    for cell,tri in enumerate(tris,1):
        for a,b in zip(tri,np.roll(tri,-1)):
            edge = tuple(sorted((int(a),int(b))))
            if edge in faces:
                counterpart = faces[edge]
                assert counterpart[0] == b and counterpart[1] == a and counterpart[3] == 0
                counterpart[3] = cell
                neighbors[cell-1].append(counterpart[2]-1)
                neighbors[counterpart[2]-1].append(cell-1)
            else:
                faces[edge] = [int(a),int(b),cell,0]
    retained = {edge for edge, data in faces.items() if data[3] == 0}
    assert retained == set(boundaries)
    zones = defaultdict(list)
    for edge, (a,b,c0,c1) in faces.items():
        zones[3 if c1 else boundaries[edge]].append([a+1,b+1,c0,c1])
    assert len(points)-len(faces)+len(tris) == 1
    seen = {0}
    stack = [0]
    while stack:
        for other in neighbors[stack.pop()]:
            if other not in seen:
                seen.add(other)
                stack.append(other)
    assert len(seen) == len(tris)
    lines = ['(0 "A03 planar fluid mesh. Exact domain with local refinement at R30um; SI")',
             '(2 2)', f'(10 (0 1 {len(points):x} 0))', f'(10 (1 1 {len(points):x} 1 2)(']
    lines += [f"{x:.17e} {y:.17e}" for x,y in points]
    lines += ['))', f'(12 (0 1 {len(tris):x} 0))', f'(12 (2 1 {len(tris):x} 1 1))',
              f'(13 (0 1 {len(faces):x} 0))']
    count = 1
    for zone,(zone_type,zone_label,kind) in ZONES.items():
        rows = zones[zone]
        lines.append(f'(13 ({zone:x} {count:x} {count+len(rows)-1:x} {kind:x} 2)(')
        lines.extend(" ".join(f"{v:x}" for v in row) for row in rows)
        lines.append("))")
        count += len(rows)
    lines.append('(39 (2 fluid fluid)())')
    lines.extend(f'(39 ({z:x} {zone_type} {label})())'
                 for z,(zone_type,label,_) in ZONES.items())
    mesh = folder / "A03_circle_local_refinement.msh"
    with mesh.open("x",encoding="ascii") as out:
        out.write("\n".join(lines)+"\n")
    np.savez_compressed(folder / "faces.npz", **{str(z): np.asarray(rows) for z,rows in zones.items()})
    return mesh


def main():
    with np.load(SOURCE_MESH) as source:
        points, cells, source_centers, source_areas = [source[name]
                for name in ("points","triangles","centres","areas")]
    selected = np.abs(np.linalg.norm(source_centers,axis=1)-RADIUS) < NEAR
    old_q = quality(points[cells])
    assert old_q.min() > 0
    new_points,new_cells = refine(points,cells,selected)
    vertices = new_points[new_cells]
    new_q = quality(vertices)
    assert new_q.min() > .2
    alpha,areas = cell_fractions(vertices,RADIUS)
    assert abs(areas.sum()/source_areas.sum()-1) < 1e-12
    assert abs((alpha@areas)/(np.pi*RADIUS**2)-1) < 1e-11
    centers = vertices.mean(axis=1)
    new_mix = (alpha > 1e-9)&(alpha < 1-1e-9)
    old_alpha,_ = cell_fractions(points[cells],RADIUS)
    old_mix = (old_alpha > 1e-9)&(old_alpha < 1-1e-9)
    stat = [0,50,100]
    summary = {
        "source_mesh_sha256": digest(SOURCE_PATCH),
        "center_band_m": [RADIUS-NEAR,RADIUS+NEAR],
        "source_red_cells": int(selected.sum()), "source_cells": len(cells), "refined_cells": len(new_cells),
        "original_boundary_edges_unchanged": True, "domain_relative_area_change": float(areas.sum()/source_areas.sum()-1),
        "source_min_area_length_shape_factor": float(old_q.min()), "refined_min_area_length_shape_factor": float(new_q.min()),
        "source_exact_interface_cell_sqrt_area_um": (1e6*np.percentile(np.sqrt(source_areas[old_mix]),stat)).tolist(),
        "refined_exact_interface_cell_sqrt_area_um": (1e6*np.percentile(np.sqrt(areas[new_mix]),stat)).tolist(),
        "source_exact_interface_cells": int(old_mix.sum()), "refined_exact_interface_cells": int(new_mix.sum()),
        "refined_initialize_circle_area_m2": float(alpha@areas),
    }
    folder = HERE / "FLUENT_CIRCLE_LOCAL_REFINEMENT"
    folder.mkdir()
    mesh = save_mesh(folder,new_points,new_cells,original_boundaries())
    np.savez_compressed(folder/"circle_cell_fractions.npz",points=new_points,triangles=new_cells,
                        centers=centers,areas=areas,alpha=alpha)
    summary["refined_mesh_sha256"] = digest(mesh)
    (folder/"MESH_REFINEMENT.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2),flush=True)


if __name__=="__main__":
    main()
