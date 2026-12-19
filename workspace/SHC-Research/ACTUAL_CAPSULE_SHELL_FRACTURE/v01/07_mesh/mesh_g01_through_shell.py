"""Mesh and verify G01 candidate fracture paths without activating damage."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
GEOMETRY = HERE.parent / "06_geometry"
sys.path.insert(0, str(GEOMETRY))
from prepare_g01_through_shell import (MODEL_HALF_LENGTH, OUT, REPORT, ROOT, SHELL_INNER_RADIUS,
                                       SHELL_OUTER_RADIUS, X_TIP, digest, partition)

LOCAL_SIZE_MM = {"coarse": .00045, "medium": .000225, "fine": .00015}
TET_CORNERS = ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))


def size_field(gmsh, topology, local_size):
    for key, value in {
        "Mesh.MeshSizeMin": local_size, "Mesh.MeshSizeMax": .010, "Mesh.MeshSizeFromCurvature": 0,
        "Mesh.MeshSizeFromPoints": 0, "Mesh.MeshSizeExtendFromBoundary": 0,
    }.items():
        gmsh.option.setNumber(key, value)
    field = gmsh.model.mesh.field
    regions = [
        ("SurfacesList", topology["intact_prospective_PMMA_through_thickness_plane"], local_size, .0006, .004),
        ("SurfacesList", topology["intact_prospective_epoxy_plane"], .001, .001, .007),
        ("CurvesList", topology["initial_crack_prospective_epoxy_common_edges"], .001, .003, .012),
        ("SurfacesList", topology["closed_inner_cavity_faces"], .0065, .002, .025),
    ]
    thresholds = []
    for kind, scope, size, low, high in regions:
        distance = field.add("Distance")
        field.setNumbers(distance, kind, scope)
        field.setNumber(distance, "Sampling", 150)
        threshold = field.add("Threshold")
        for name, value in {"InField": distance, "SizeMin": size, "SizeMax": .010,
                            "DistMin": low, "DistMax": high}.items():
            field.setNumber(threshold, name, value)
        thresholds.append(threshold)
    source = field.add("Min")
    field.setNumbers(source, "FieldsList", thresholds)
    field.setAsBackgroundMesh(source)


def physical_groups(gmsh, topology):
    names = [
        (3, 1, "Epoxy_matrix", "matrix_volumes"),
        (3, 2, "PMMA_shell", "PMMA_volumes"),
        (2, 91, "Prospective_epoxy_cohesive_path", "intact_prospective_epoxy_plane"),
        (2, 92, "Prospective_PMMA_through_thickness_path", "intact_prospective_PMMA_through_thickness_plane"),
        (2, 93, "Bonded_outer_shell_matrix_interface", "bonded_epoxy_PMMA_interfaces_possible_competitive_paths"),
        (2, 94, "Closed_inner_cavity_pressure_surface", "closed_inner_cavity_faces"),
        (2, 95, "Original_precrack", "initial_crack_faces_scope"),
        (1, 96, "Original_front_path_intersection", "initial_crack_prospective_epoxy_common_edges"),
        (1, 97, "PMMA_outer_rupture_path_seam", "epoxy_PMMA_and_bonded_interface_common_edges"),
        (1, 98, "PMMA_inner_rupture_path_seam", "prospective_PMMA_cavity_common_edges"),
    ]
    support = topology["external_loading_support_faces"]
    top = [tag for tag in support if gmsh.model.occ.getCenterOfMass(2, tag)[1] > 0]
    bottom = [tag for tag in support if tag not in top]
    assert len(top) == len(bottom) == 2
    topology["positive_y_support_faces"], topology["negative_y_support_faces"] = top, bottom
    names.extend([(2, 99, "Positive_y_displacement_support", "positive_y_support_faces"),
                  (2, 100, "Negative_y_displacement_support", "negative_y_support_faces")])
    for dimension, tag, name, key in names:
        gmsh.model.addPhysicalGroup(dimension, topology[key], tag)
        gmsh.model.setPhysicalName(dimension, tag, name)


def extract(gmsh, topology, lookup, xyz):
    def connectivity(dimension, tags, element_type, width):
        groups = []
        numbers = []
        for tag in tags:
            types, ids, nodes = gmsh.model.mesh.getElements(dimension, tag)
            assert list(types) == [element_type]
            groups.append(lookup[nodes[0].reshape(-1, width)])
            numbers.append(ids[0])
        return np.vstack(groups), np.concatenate(numbers)

    tetra, ids, material = [], [], []
    for name, tag in (("matrix_volumes", 1), ("PMMA_volumes", 2)):
        elem, idx = connectivity(3, topology[name], 11, 10)
        tetra.append(elem)
        ids.append(idx)
        material.extend([tag] * len(elem))
    tet, native_ids, mat = np.vstack(tetra), np.concatenate(ids), np.array(material, dtype=np.uint8)
    selections = {}
    for name, key in (
        ("matrix_cohesive_tri6", "intact_prospective_epoxy_plane"),
        ("shell_cohesive_tri6", "intact_prospective_PMMA_through_thickness_plane"),
        ("bonded_interface_tri6", "bonded_epoxy_PMMA_interfaces_possible_competitive_paths"),
        ("cavity_tri6", "closed_inner_cavity_faces"),
        ("crack_tri6", "initial_crack_faces_scope"),
        ("support_positive_tri6", "positive_y_support_faces"),
        ("support_negative_tri6", "negative_y_support_faces"),
    ):
        selections[name], _ = connectivity(2, topology[key], 9, 6)

    def tri_keys(tri):
        return [tuple(row) for row in np.sort(tri[:, :3], axis=1)]

    indexed = {key: [] for values in selections.values() for key in tri_keys(values)}
    for corners in TET_CORNERS:
        for idx, key in enumerate(tri_keys(tet[:, corners])):
            if key in indexed:
                indexed[key].append(idx)
    owner = {}
    for name, expected in (("matrix_cohesive_tri6", [1, 1]), ("shell_cohesive_tri6", [2, 2]),
                           ("bonded_interface_tri6", [1, 2]), ("cavity_tri6", [2]),
                           ("crack_tri6", [1, 1]), ("support_positive_tri6", [1]), ("support_negative_tri6", [1])):
        pairs = [indexed[key] for key in tri_keys(selections[name])]
        assert all(sorted(mat[pair].tolist()) == expected for pair in pairs), name
        for ids_pair, row in zip(pairs, selections[name]):
            assert all(set(row) <= set(tet[n]) for n in ids_pair), name
            if len(ids_pair) == 2:
                if name == "bonded_interface_tri6":
                    ids_pair.sort(key=lambda eid: mat[eid])
                else:
                    ids_pair.sort(key=lambda eid: xyz[tet[eid, :4], 1].mean())
                    assert xyz[tet[ids_pair[0], :4], 1].mean() < 0 < xyz[tet[ids_pair[1], :4], 1].mean()
        owner[name.replace("_tri6", "_owners")] = np.asarray(pairs)
    quality = gmsh.model.mesh.getElementQualities(native_ids, "minSICN")
    assert len(quality) == len(tet) and np.min(quality) > 0
    return tet, native_ids, mat, selections, owner, quality


def coordinates_mm(q):
    # Select rays slightly above/below y=0 across the prospective strip.
    y, z = q
    direction = np.array([-1., y/SHELL_INNER_RADIUS, z/SHELL_INNER_RADIUS])
    direction /= np.linalg.norm(direction)
    return direction


def layer_diagnostic(gmsh, ids, mat):
    material = dict(zip(ids, mat))
    rays = []
    for y in (-.0003, .0003):
        for z in (-.012, -.006, 0., .006, .012):
            xyz = np.linspace(SHELL_INNER_RADIUS+.000025, SHELL_OUTER_RADIUS-.000025, 141)
            hits = []
            for point in xyz[:, None] * coordinates_mm((y, z))[None, :]:
                element, _, _, _, _, _ = gmsh.model.mesh.getElementByCoordinates(*point, dim=3)
                assert material[element] == 2
                hits.append(element)
            rays.append({"y_mm_near_inner": y, "z_mm_near_inner": z, "sample_count": len(hits),
                         "distinct_PMMA_solid_elements": len(set(hits))})
    return rays


def verify_and_save(gmsh, xyz, tet, ids, mat, fields, owners, quality, topo, output, size):
    def annulus_area(faces):
        a, b, c = np.moveaxis(xyz[faces[:, :3]], 1, 0)
        return np.linalg.norm(np.cross(b-a, c-a), axis=1).sum()/2

    idsets = {key: set(tri.ravel()) for key, tri in fields.items()}
    assert np.all(abs(xyz[fields["shell_cohesive_tri6"], 1]) < 1e-12)
    assert np.all(abs(xyz[fields["matrix_cohesive_tri6"], 1]) < 1e-12)
    entry = idsets["matrix_cohesive_tri6"] & idsets["shell_cohesive_tri6"]
    lumen = idsets["shell_cohesive_tri6"] & idsets["cavity_tri6"]
    seed = idsets["crack_tri6"] & idsets["matrix_cohesive_tri6"]
    assert min(map(len, (entry, lumen, seed))) >= 3
    assert entry <= idsets["bonded_interface_tri6"]
    assert not idsets["matrix_cohesive_tri6"] & idsets["cavity_tri6"]
    assert not (idsets["shell_cohesive_tri6"] | idsets["matrix_cohesive_tri6"]) & (
        idsets["support_positive_tri6"] | idsets["support_negative_tri6"])
    cavity = fields["cavity_tri6"]
    edges = Counter(tuple(sorted((tri[i], tri[(i+1)%3]))) for tri in cavity[:, :3] for i in range(3))
    assert set(edges.values()) == {2}
    a, b, c = np.moveaxis(xyz[cavity[:, :3]], 1, 0)
    area_vector = np.cross(b-a, c-a)/2
    average = (a+b+c)/3
    rotate = np.einsum("ij,ij->i", area_vector, average) < 0
    cavity[rotate] = cavity[rotate][:, [0, 2, 1, 5, 4, 3]]
    area_vector[rotate] *= -1
    assert np.linalg.norm(area_vector.sum(axis=0)) < 1e-20
    v_core = float(np.einsum("ij,ij->", area_vector, average) / 3)
    exact_core = 4*np.pi*(SHELL_INNER_RADIUS*1e-3)**3/3
    assert abs(v_core/exact_core-1) < .01
    a_pmma = annulus_area(fields["shell_cohesive_tri6"])
    a_epoxy = annulus_area(fields["matrix_cohesive_tri6"])
    assert abs(a_pmma/(topo["PMMA_plane_area_um2"]*1e-12)-1.) < .005
    assert abs(a_epoxy/(topo["epoxy_plane_area_um2"]*1e-12)-1.) < .005

    layers = layer_diagnostic(gmsh, ids, mat)
    # Node splitting is restricted to the historical open crack, with the remainder intact.
    crack = fields["crack_tri6"]
    duplicate_at = np.unique(crack[xyz[crack, 0] < X_TIP*1e-3 - 1e-12])
    retained_front = idsets["crack_tri6"] - set(duplicate_at)
    assert seed <= retained_front and not set(duplicate_at) & idsets["shell_cohesive_tri6"]
    duplicate = np.full(len(xyz), -1)
    duplicate[duplicate_at] = np.arange(len(duplicate_at)) + len(xyz)
    upper_tet = xyz[tet[:, :4], 1].mean(axis=1) > 0
    rewired = tet[upper_tet]
    tet[upper_tet] = np.where(duplicate[rewired] >= 0, duplicate[rewired], rewired)
    xyz = np.vstack([xyz, xyz[duplicate_at]])
    crack_top = np.where(duplicate[crack] >= 0, duplicate[crack], crack)
    assert set(crack_top.ravel()) & set(crack.ravel()) == retained_front
    assert np.all((xyz.max(axis=0) - MODEL_HALF_LENGTH*1e-3) < 1e-12)
    for pair in owners["shell_cohesive_owners"]:
        assert mat[pair[0]] == mat[pair[1]] == 2
    points = np.column_stack((duplicate_at + 1, duplicate[duplicate_at] + 1))
    output.mkdir()
    mesh_path = output / "G01_SOLID_MESH.npz"
    np.savez_compressed(mesh_path, xyz=xyz, tet=tet+1, material=mat, gmsh_element_ids=ids,
                        geom_quality=quality, cavity_volume_m3=v_core, crack_pairs=points,
                        crack_top_tri6=crack_top+1, cavity_entry_nodes=sorted(x+1 for x in lumen),
                        initial_front_nodes=sorted(x+1 for x in retained_front),
                        **{k: v+1 for k, v in fields.items()}, **{k: v+1 for k, v in owners.items()})
    # Native Gmsh interchange keeps the original conformal CAD and labels. NPZ carries the opposing old crack faces.
    gmsh.write(str(output / "G01_CONFORMAL_NAMED_MESH.msh"))
    manifest = {
        "status": "OFFLINE_QUALIFIED_TOPOLOGY",
        "structural_solver": "NOT_DISPATCHED_BY_MESHER",
        "level": output.name,
        "target_local_PMMA_spacing_um": size*1e3,
        "solid_tetra10_count": len(tet),
        "PMMA_tetra10_count": int((mat == 2).sum()),
        "output_nodes_after_historical_crack_reinstatement": len(xyz),
        "existing_open_crack_duplicated_nodes": len(duplicate_at),
        "initial_crack_retained_front_nodes": len(retained_front),
        "source_candidate_BREP_sha256": digest(OUT),
        "SI_npz_sha256": digest(mesh_path),
        "Gmsh_named_mesh_sha256": digest(output / "G01_CONFORMAL_NAMED_MESH.msh"),
        "coordinate_units": {"NPZ": "m", "MSH": "mm"},
        "named_group_triangle_counts": {k: len(v) for k, v in fields.items()},
        "matrix_and_shell_common_candidate_node_count": len(entry),
        "shell_and_closed_cavity_candidate_node_count": len(lumen),
        "original_front_and_matrix_candidate_node_count": len(seed),
        "prospective_shell_TRI6_area_um2": a_pmma*1e12,
        "prospective_matrix_TRI6_area_um2": a_epoxy*1e12,
        "closed_cavity_linear_facet_volume_m3": v_core,
        "closed_cavity_analytic_volume_error_fraction": v_core/exact_core-1.,
        "closed_cavity_edge_incidence": 2,
        "minimum_scaled_inverse_condition_number": float(np.min(quality)),
        "p05_scaled_inverse_condition_number": float(np.quantile(quality, .05)),
        "conditional_sample_ray_resolution": layers,
        "native_activation_scope": "All prospective seams are bonded and co-noded. Native INTER204 and sealed-cavity network remain to be generated and verified. Data establish geometry and mesh topology only.",
    }
    with (output / "MESH_VERIFICATION.json").open("x", encoding="utf8") as file:
        json.dump(manifest, file, indent=2, ensure_ascii=False)
        file.write("\n")
    print(json.dumps(manifest, indent=2))


def main(level):
    reference = json.loads(REPORT.read_text(encoding="utf8"))
    assert reference["output_BREP_sha256"] == digest(OUT)
    output = HERE / level
    assert not output.exists()
    sys.path.insert(0, str(ROOT / "microcapsule_geometry_library/vendor"))
    import gmsh

    gmsh.initialize()
    gmsh.option.setNumber("General.NumThreads", 1)
    try:
        topo = partition(gmsh)
        assert topo == reference["OCC"]
        size = LOCAL_SIZE_MM[level]
        physical_groups(gmsh, topo)
        size_field(gmsh, topo, size)
        gmsh.model.mesh.generate(3)
        gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
        gmsh.model.mesh.setOrder(2)
        nodes, coordinates, _ = gmsh.model.mesh.getNodes()
        xyz = coordinates.reshape(-1, 3)*1e-3
        lookup = np.full(int(nodes.max())+1, -1, dtype=int)
        lookup[nodes] = np.arange(len(nodes))
        assert len(set(nodes)) == len(nodes) and np.min(xyz) < 0
        verify_and_save(gmsh, xyz, *extract(gmsh, topo, lookup, xyz), topo, output, size)
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("level", choices=LOCAL_SIZE_MM)
    main(parser.parse_args().level)
