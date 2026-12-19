"""Generate and audit one straight-sided quadratic G01 mesh with an exact V11 cohesive strip."""

import csv
import json
from pathlib import Path
import sys

import numpy as np

from audit_matched_cohesive_footprint_v12 import MESHES, PIN_FILE, ROOT, TIP_M, candidate_support, digest, read_json

HERE = Path(__file__).resolve().parent
CAD_ROOT = HERE / "G01_MATCHED_STRIP_CAD"
OUT = HERE / "G01_MATCHED_REFINED_MESH"
CAD = CAD_ROOT / "G01_V11_EXACT_STRIP_PARTITION.brep"


def mesh():
    assert not OUT.exists()
    cad_provenance = read_json(CAD_ROOT / "MATCHED_CAD_VALIDATION.json")
    assert digest(CAD) == cad_provenance["generated_brep_sha256"]
    sys.path.insert(0, str(ROOT / "microcapsule_geometry_library/vendor"))
    import gmsh

    gmsh.initialize()
    gmsh.option.setNumber("General.NumThreads", 1)
    gmsh.option.setNumber("General.Terminal", 1)
    try:
        gmsh.model.add("G01 exact footprint refinement")
        occ = gmsh.model.occ
        occ.importShapes(str(CAD))
        occ.synchronize()
        tags = [tag for _, tag in gmsh.model.getEntities(3)]
        volumes = np.array([occ.getMass(3, tag) for tag in tags])
        np.testing.assert_allclose(np.sort(volumes), np.sort(cad_provenance["original_volume_mm3"]),
                                   atol=1e-14, rtol=1e-9)
        regions = {1: [tag for tag, volume in zip(tags, volumes) if volume > 1e-4],
                   2: [tag for tag, volume in zip(tags, volumes) if volume <= 1e-4]}
        assert len(regions[1]) == 4 and len(regions[2]) == 2
        shell_surfaces = sorted({tag for volume in regions[2] for _, tag in
                                 gmsh.model.getBoundary([(3, volume)], oriented=False)})
        cavity_surface = [tag for tag in shell_surfaces if
                          np.isclose(occ.getMass(2, tag), 2*np.pi*.0882**2, rtol=1e-6)]
        assert len(cavity_surface) == 2
        area_expected = cad_provenance["frozen_footprint_area_um2"] * 1e-6
        patch = [tag for _, tag in gmsh.model.getEntities(2) if np.isclose(occ.getMass(2, tag),
                 area_expected, rtol=1e-8, atol=1e-14)]
        assert len(patch) == 1, patch
        shared = list(gmsh.model.getAdjacencies(2, patch[0])[0])
        assert len(shared) == 2 and set(shared) <= set(regions[1])
        front = [
            tag for _, tag in gmsh.model.getEntities(1)
            if abs(occ.getCenterOfMass(1, tag)[0] - TIP_M*1e3) < 1e-8
            and abs(occ.getCenterOfMass(1, tag)[1]) < 1e-8
        ]
        assert front
        for key, region in regions.items():
            gmsh.model.addPhysicalGroup(3, region, key)
        gmsh.model.addPhysicalGroup(2, patch, 91)
        gmsh.model.setPhysicalName(2, 91, "V11_Exact_Epoxy_Cohesive_Strip")
        gmsh.model.addPhysicalGroup(2, cavity_surface, 92)
        gmsh.model.setPhysicalName(2, 92, "Cavity_Fluid_Interface")
        for key, value in {"Mesh.MeshSizeMin": .0016, "Mesh.MeshSizeMax": .010,
                           "Mesh.MeshSizeFromCurvature": 0, "Mesh.MeshSizeFromPoints": 0,
                           "Mesh.MeshSizeExtendFromBoundary": 0}.items():
            gmsh.option.setNumber(key, value)
        fields = gmsh.model.mesh.field
        transition = []
        for dimension_list, source, size, lower, upper in (
            ("SurfacesList", shell_surfaces, .007, .002, .025),
            ("CurvesList", front, .0016, .004, .015),
        ):
            distance = fields.add("Distance")
            fields.setNumbers(distance, dimension_list, source)
            if dimension_list == "CurvesList":
                fields.setNumber(distance, "Sampling", 200)
            field = fields.add("Threshold")
            for key, value in {"InField": distance, "SizeMin": size, "SizeMax": .010,
                               "DistMin": lower, "DistMax": upper}.items():
                fields.setNumber(field, key, value)
            transition.append(field)
        sizing = fields.add("Min")
        fields.setNumbers(sizing, "FieldsList", transition)
        fields.setAsBackgroundMesh(sizing)
        gmsh.model.mesh.generate(3)
        gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
        gmsh.model.mesh.setOrder(2)
        nodes, coords, _ = gmsh.model.mesh.getNodes()
        xyz = coords.reshape(-1, 3) * 1e-3
        lookup = np.full(int(nodes.max())+1, -1, dtype=int)
        lookup[nodes] = np.arange(len(nodes))
        tet_sets, materials, quality = [], [], []
        for material, volumes in regions.items():
            for volume in volumes:
                element_types, element_ids, element_nodes = gmsh.model.mesh.getElements(3, volume)
                assert list(element_types) == [11]
                conn = lookup[element_nodes[0].reshape(-1, 10)]
                assert conn.min() >= 0
                tet_sets.append(conn)
                materials.extend([material] * len(conn))
                quality.extend(gmsh.model.mesh.getElementQualities(element_ids[0], "minSICN"))
        tet, materials, quality = np.vstack(tet_sets), np.array(materials), np.array(quality)
        assert np.min(quality) > 0

        def surface_connectivity(surface_tags):
            rows = []
            for tag in surface_tags:
                shapes, _, elements = gmsh.model.mesh.getElements(2, tag)
                assert list(shapes) == [9]
                rows.append(lookup[elements[0].reshape(-1, 6)])
            return np.vstack(rows)

        patch_faces = surface_connectivity(patch)
        cavity_faces = surface_connectivity(cavity_surface)
        assert np.all(abs(xyz[patch_faces, 1]) < 1e-12)
        patch_points = xyz[patch_faces[:, :3]]
        patch_area = np.linalg.norm(np.cross(patch_points[:, 1]-patch_points[:, 0],
                                             patch_points[:, 2]-patch_points[:, 0]), axis=1) / 2
        assert np.isclose(patch_area.sum(), area_expected * 1e-6, rtol=1e-8)
        assert np.min(np.linalg.norm(xyz[patch_faces], axis=2)) > 90e-6
        assert set(patch_faces.ravel()).isdisjoint(cavity_faces.ravel())
        archived_core = MESHES / "L1/mesh.npz"
        assert digest(archived_core) == read_json(PIN_FILE)["levels"]["L1"]["sha256"]
        with np.load(archived_core, allow_pickle=False) as archived:
            length_m = float(archived["L_m"])
            archived_volume = float(archived["volume_core"])
        assert np.allclose(xyz.min(axis=0), -length_m / 2., rtol=0, atol=1e-12)
        assert np.allclose(xyz.max(axis=0), length_m / 2., rtol=0, atol=1e-12)
        supports = np.flatnonzero(np.isclose(abs(xyz[:, 1]), length_m / 2, rtol=0, atol=1e-12))
        assert not set(supports) & set(cavity_faces.ravel())
        assert not set(supports) & set(patch_faces.ravel())
        old_crack = np.flatnonzero((abs(xyz[:, 1]) < 1e-12) & (xyz[:, 0] < TIP_M - 1e-12))
        assert len(old_crack) > 0 and not set(old_crack) & set(patch_faces.ravel())
        duplicate = np.full(len(xyz), -1, dtype=int)
        duplicate[old_crack] = np.arange(len(old_crack)) + len(xyz)
        is_top = xyz[tet[:, :4], 1].mean(axis=1) > 0
        top = tet[is_top]
        tet[is_top] = np.where(duplicate[top] >= 0, duplicate[top], top)
        xyz = np.vstack([xyz, xyz[old_crack]])
        assert set(cavity_faces.ravel()) <= set(tet[materials == 2].ravel())
        epoxy_pairs = {tuple(sorted(corners)): (lo, hi) for lo, hi, corners, _ in
                       candidate_support(xyz, tet, materials)}
        patch_owners = np.asarray([epoxy_pairs[tuple(sorted(corners + 1))] for corners in patch_faces[:, :3]])
        assert len(patch_owners) == len(patch_faces)
        corners = xyz[cavity_faces[:, :3]]
        averaged = corners.mean(axis=1)
        vector_area = np.cross(corners[:, 1]-corners[:, 0], corners[:, 2]-corners[:, 0]) / 2
        normal_direction = np.sign(np.einsum("ij,ij->i", vector_area, averaged))
        assert np.all(normal_direction != 0)
        reverse = normal_direction < 0
        cavity_faces[reverse] = cavity_faces[reverse][:, [0, 2, 1, 5, 4, 3]]
        vector_area *= normal_direction[:, None]
        cavity_b = np.zeros_like(xyz)
        for qi in range(3, 6):
            np.add.at(cavity_b, cavity_faces[:, qi], vector_area / 3)
        assert np.linalg.norm(vector_area.sum(axis=0)) < 1e-20
        volume = float(np.einsum("ij,ij->", vector_area, averaged) / 3)
        assert volume > 0 and abs(volume / archived_volume - 1) < .005
        old_front = set(np.flatnonzero((abs(xyz[:, 1]) < 1e-12) & (abs(xyz[:, 0]-TIP_M) < 1e-12)))
        assert old_front and old_front <= set(patch_faces.ravel())

        OUT.mkdir()
        prepared = OUT / "mesh.npz"
        np.savez_compressed(prepared, xyz=xyz, tet=tet+1, material=materials, cohesive_facets=patch_faces+1,
                            cohesive_owners=patch_owners, cavity_nodes=np.unique(cavity_faces)+1,
                            cavity_faces=cavity_faces+1, cavity_b=cavity_b, volume_core=volume,
                            L_m=length_m, tip_m=TIP_M,
                            crack_pairs=np.column_stack((old_crack+1, duplicate[old_crack]+1)),
                            pressure_node=len(xyz)+1, support_nodes=supports+1)
        with (OUT / "MATCHED_COHESIVE_FACETS.csv").open("x", encoding="utf8", newline="") as stream:
            out = csv.writer(stream)
            out.writerow(("element_lower", "element_upper", "n1", "n2", "n3", "n12", "n23", "n31", "area_m2"))
            out.writerows((*parent, *(face+1), a) for parent, face, a in zip(patch_owners, patch_faces, patch_area))
        p_edge = np.linalg.norm(patch_points - np.roll(patch_points, -1, axis=1), axis=2)
        report = {
            "status": "PASS_MATCHED_OFFLINE_MESH",
            "source_CAD_sha256": digest(CAD),
            "output_npz_sha256": digest(prepared),
            "G01_cohesive_face_tag": patch,
            "G01_cavity_face_tags": cavity_surface,
            "solid_nodes": len(xyz),
            "solid_elements": len(tet),
            "epoxy_pmma_elements": [int((materials == i).sum()) for i in (1, 2)],
            "initial_crack_duplicated_pairs": len(old_crack),
            "initial_crack_front_shared_nodes": len(old_front),
            "support_nodes": len(supports),
            "intact_shell_cavity_facets": len(cavity_faces),
            "sealed_cavity_volume_m3": volume,
            "relative_volume_difference_from_archived_L1": volume / archived_volume - 1,
            "cohesive_facets": len(patch_faces),
            "cohesive_area_um2": float(patch_area.sum() * 1e12),
            "cohesive_area_error_relative": float(patch_area.sum() / (area_expected * 1e-6) - 1.),
            "cohesive_min_median_max_edge_um": [float(f(p_edge) * 1e6) for f in (np.min, np.median, np.max)],
            "min_SICN": float(np.min(quality)),
            "fifth_percentile_SICN": float(np.percentile(quality, 5)),
            "native_Workbench_solver_status": "NOT_RUN",
            "solver_scope_requirement": "Remapped cohesive split, native cavity reconstruction and pinned 82-row pressure law based on new reference cavity volume require independent native preview and a guarded solution. No simulation in this generator.",
        }
        with (OUT / "G01_MATCHED_MESH_VERIFICATION.json").open("x", encoding="utf8") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
        print(json.dumps(report, indent=2))
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    mesh()
