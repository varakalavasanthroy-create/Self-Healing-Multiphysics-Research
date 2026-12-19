"""Partition the original G01 solids around one initially intact rupture candidate."""

import hashlib
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / "multiphysics/v20261115_02/meshes/L0/geometry.brep"
V12 = ROOT / "multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v12"
OUT = HERE / "G01_THROUGH_SHELL_CANDIDATE.brep"
REPORT = HERE / "G01_THROUGH_SHELL_GEOMETRY.json"
X_TIP = -0.096
X_CAP = -0.0865
Z_HALF = 0.015
SHELL_OUTER_RADIUS = 0.09
SHELL_INNER_RADIUS = 0.0882
MODEL_HALF_LENGTH = 0.15628191236034


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def area(occ, faces):
    return sum(occ.getMass(2, tag) for tag in faces)


def edges(gmsh, *faces):
    return {tag for face in faces for dim, tag in gmsh.model.getBoundary([(2, face)], oriented=False)
            if dim == 1}


def adjacent(gmsh, dim, tag):
    return set(map(int, gmsh.model.getAdjacencies(dim, tag)[0]))


def close_to_y0(occ, face):
    x0, y0, z0, x1, y1, z1 = occ.getBoundingBox(2, face)
    return (max(abs(y0), abs(y1)) < 1e-6 and x0 >= X_TIP - 1e-6 and x1 <= X_CAP + 1e-6
            and max(abs(z0), abs(z1)) <= Z_HALF + 1e-6)


def radius_integral(radius, z):
    return (z * np.sqrt(radius**2-z**2) + radius**2*np.arcsin(z/radius))/2


def partition(gmsh):
    gmsh.model.add("G01 intact shell and prescribed prospective cohesive path")
    occ = gmsh.model.occ
    occ.importShapes(str(SOURCE))
    occ.synchronize()
    volumes = gmsh.model.getEntities(3)
    original_volumes = np.array([occ.getMass(*volume) for volume in volumes])
    assert len(volumes) == 6 and (original_volumes <= 1e-4).sum() == 2

    points = [occ.addPoint(x, 0., z) for x, z in [
        (X_TIP, -Z_HALF), (X_CAP, -Z_HALF), (X_CAP, Z_HALF), (X_TIP, Z_HALF)
    ]]
    lines = [occ.addLine(a, b) for a, b in zip(points, points[1:] + points[:1])]
    mask = occ.addPlaneSurface([occ.addCurveLoop(lines)])
    _, maps = occ.fragment(volumes, [(2, mask)])
    occ.synchronize()
    groups = [[tag for dim, tag in group if dim == 3] for group in maps[:-1]]
    assert len(gmsh.model.getEntities(3)) == 6 and all(len(group) == 1 for group in groups)
    new_volumes = np.array([occ.getMass(3, branch[0]) for branch in groups])
    np.testing.assert_allclose(new_volumes, original_volumes, rtol=1e-9, atol=1e-14)
    matrix = {group[0] for group, size in zip(groups, original_volumes) if size > 1e-4}
    shell = {group[0] for group, size in zip(groups, original_volumes) if size <= 1e-4}
    assert len(matrix) == 4 and len(shell) == 2
    mask_faces = [tag for dim, tag in maps[-1] if dim == 2]
    assert mask_faces and all(close_to_y0(occ, face) for face in mask_faces)
    epoxy_patch = [face for face in mask_faces if len(adjacent(gmsh, 2, face)) == 2
                  and adjacent(gmsh, 2, face) <= matrix]
    shell_patch = [face for face in mask_faces if adjacent(gmsh, 2, face) == shell]
    unused = [face for face in mask_faces if not adjacent(gmsh, 2, face)]
    assert len(epoxy_patch) == len(shell_patch) == len(unused) == 1, (epoxy_patch, shell_patch, unused)
    # Delete the construction mask inside the void. Boundary curves shared by the solid are retained.
    occ.remove([(2, face) for face in unused], recursive=True)
    occ.synchronize()

    cavity, outer_if, old_crack, supports = [], [], [], []
    for _, face in gmsh.model.getEntities(2):
        owners = adjacent(gmsh, 2, face)
        x0, y0, z0, x1, y1, z1 = occ.getBoundingBox(2, face)
        face_area = occ.getMass(2, face)
        if owners & shell and owners & matrix:
            outer_if.append(face)
        if len(owners) == 1 and owners <= shell and np.isclose(
                face_area, 2*np.pi*SHELL_INNER_RADIUS**2, rtol=1e-6):
            cavity.append(face)
        if (len(owners) == 2 and owners <= matrix and x1 <= X_TIP + 1e-6
                and max(abs(y0), abs(y1)) < 1e-6):
            old_crack.append(face)
        if len(owners) == 1 and owners <= matrix and (
            max(abs(y0-MODEL_HALF_LENGTH), abs(y1-MODEL_HALF_LENGTH)) < 1e-6
            or max(abs(y0+MODEL_HALF_LENGTH), abs(y1+MODEL_HALF_LENGTH)) < 1e-6
        ):
            supports.append(face)
    assert len(cavity) == 2 and len(outer_if) == 2 and len(old_crack) == 1 and len(supports) == 4, (
        cavity, outer_if, old_crack, supports)
    shell_entry = edges(gmsh, *epoxy_patch) & edges(gmsh, *shell_patch)
    shell_cavity = edges(gmsh, *shell_patch) & edges(gmsh, *cavity)
    crack_seed = edges(gmsh, *old_crack) & edges(gmsh, *epoxy_patch)
    if_path = shell_entry & edges(gmsh, *outer_if)
    assert all(len(seam) == 1 for seam in (shell_entry, shell_cavity, crack_seed, if_path))
    assert shell_entry == if_path and not shell_entry & shell_cavity
    assert not edges(gmsh, *epoxy_patch) & edges(gmsh, *cavity)
    radii = {}
    for label, seam, radius in (("outer", shell_entry, SHELL_OUTER_RADIUS),
                                ("inner", shell_cavity, SHELL_INNER_RADIUS)):
        tag = next(iter(seam))
        low, high = gmsh.model.getParametrizationBounds(1, tag)
        trace = gmsh.model.getValue(1, tag, np.linspace(float(low[0]), float(high[0]), 301)).reshape(-1, 3)
        max_radial = float(np.max(abs(np.linalg.norm(trace, axis=1) - radius)))
        assert max_radial < 1e-8 and max(abs(trace[:, 1])) < 1e-8, (label, max_radial)
        np.testing.assert_allclose([trace[:, 2].min(), trace[:, 2].max()], [-Z_HALF, Z_HALF], atol=1e-8, rtol=0)
        radii[label] = {"max_radius_error_mm": max_radial, "trace_sample_count": len(trace)}
    radial_outer = radius_integral(SHELL_OUTER_RADIUS, Z_HALF)
    radial_inner = radius_integral(SHELL_INNER_RADIUS, Z_HALF)
    exact_epoxy_area = 2 * (-X_TIP*Z_HALF - radial_outer)
    exact_pmma_area = 2 * (radial_outer - radial_inner)
    np.testing.assert_allclose(area(occ, epoxy_patch), exact_epoxy_area, atol=1e-13, rtol=1e-8)
    np.testing.assert_allclose(area(occ, shell_patch), exact_pmma_area, atol=1e-13, rtol=1e-8)
    np.testing.assert_allclose(area(occ, cavity), 4*np.pi*SHELL_INNER_RADIUS**2, rtol=1e-6)
    np.testing.assert_allclose(area(occ, outer_if), 4*np.pi*SHELL_OUTER_RADIUS**2, rtol=1e-6)
    return {
        "matrix_volumes": sorted(matrix),
        "PMMA_volumes": sorted(shell),
        "intact_prospective_epoxy_plane": epoxy_patch,
        "intact_prospective_PMMA_through_thickness_plane": shell_patch,
        "bonded_epoxy_PMMA_interfaces_possible_competitive_paths": outer_if,
        "initial_crack_faces_scope": old_crack,
        "closed_inner_cavity_faces": cavity,
        "external_loading_support_faces": supports,
        "initial_crack_prospective_epoxy_common_edges": sorted(crack_seed),
        "epoxy_PMMA_and_bonded_interface_common_edges": sorted(shell_entry),
        "prospective_PMMA_cavity_common_edges": sorted(shell_cavity),
        "source_volumes_mm3": original_volumes.tolist(),
        "partitioned_volumes_mm3": new_volumes.tolist(),
        "max_relative_volume_change": float(np.max(abs(new_volumes/original_volumes-1))),
        "epoxy_plane_area_um2": float(area(occ, epoxy_patch)*1e6),
        "PMMA_plane_area_um2": float(area(occ, shell_patch)*1e6),
        "PMMA_ideal_annular_sector_intersection_area_um2": float(exact_pmma_area*1e6),
        "PMMA_plane_OCC_area_minus_analytic_fraction": float(area(occ, shell_patch)/exact_pmma_area-1),
        "registered_circle_seams": radii,
        "closed_inner_cavity_area_um2": float(area(occ, cavity)*1e6),
        "bonded_outer_capsule_area_um2": float(area(occ, outer_if)*1e6),
        "crack_seed_registration_length_um": sum(occ.getMass(1, tag)*1e3 for tag in crack_seed),
        "epoxy_PMMA_registration_length_um": sum(occ.getMass(1, tag)*1e3 for tag in shell_entry),
        "PMMA_cavity_registration_length_um": sum(occ.getMass(1, tag)*1e3 for tag in shell_cavity),
    }


def main():
    assert not OUT.exists() and not REPORT.exists()
    prior_report = V12 / "G01_MATCHED_STRIP_CAD/MATCHED_CAD_VALIDATION.json"
    assert digest(SOURCE) == json.loads(prior_report.read_text(encoding="utf8"))["source_brep_sha256"]
    sys.path.insert(0, str(ROOT / "microcapsule_geometry_library/vendor"))
    import gmsh

    gmsh.initialize()
    gmsh.option.setNumber("General.NumThreads", 1)
    try:
        data = partition(gmsh)
        gmsh.write(str(OUT))
        report = {
            "status": "OFFLINE_GEOMETRY_CANDIDATE_VERIFIED",
            "initially_intact": True,
            "material_separation_executed": False,
            "candidate_path_contains_no_air_gap": True,
            "source_archive_BREP": SOURCE.relative_to(ROOT).as_posix(),
            "source_archive_BREP_sha256": digest(SOURCE),
            "output_BREP_sha256": digest(OUT),
            "gmsh_version": gmsh.__version__,
            "plane_units": "mm",
            "y_plane": 0.0,
            "x_limits": [X_TIP, X_CAP],
            "z_limits": [-Z_HALF, Z_HALF],
            "OCC": data,
            "closure_rule": "HSFLD242 may follow the verified original closed boundary only while it remains closed. A candidate path touching the surface is geometric preparation. A split cavity seam needs coincident deformed traces or a separately verified fluid boundary. Stop before admitting any state with a positive connected fluid opening.",
            "limits": "The path is predefined and local to the upstream cap. The original crack is identified geometrically here; duplicate its opposing node sets during meshing. CAD face IDs are from the generated OCC session and may change on BREP import.",
        }
        with REPORT.open("x", encoding="utf8") as stream:
            json.dump(report, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
        print(json.dumps(report, indent=2, ensure_ascii=False))
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    main()
