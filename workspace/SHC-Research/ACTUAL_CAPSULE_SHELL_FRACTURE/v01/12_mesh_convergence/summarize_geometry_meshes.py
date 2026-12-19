"""Tabulate the geometry study without implying native fracture convergence."""

import csv
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
MESH = BASE / "07_mesh"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    exact = read(BASE / "06_geometry/G01_THROUGH_SHELL_GEOMETRY.json")["OCC"]
    seam = read(MESH / "INNER_CAVITY_SEAM_VERIFICATION.json")["levels"]
    rows = []
    for level in seam:
        mesh = level["mesh"]
        source = MESH / mesh / "MESH_VERIFICATION.json"
        specimen = read(source)
        assert specimen["SI_npz_sha256"] == level["source_npz_sha256"]
        assert specimen["status"] == "OFFLINE_QUALIFIED_TOPOLOGY"
        rays = [ray["distinct_PMMA_solid_elements"] for ray in specimen["conditional_sample_ray_resolution"]]
        shell_area = specimen["prospective_shell_TRI6_area_um2"]
        matrix_area = specimen["prospective_matrix_TRI6_area_um2"]
        rows.append({
            "mesh": mesh,
            "local_PMMA_target_size_um": specimen["target_local_PMMA_spacing_um"],
            "mesh_nodes": specimen["output_nodes_after_historical_crack_reinstatement"],
            "TET10_elements": specimen["solid_tetra10_count"],
            "PMMA_TET10_elements": specimen["PMMA_tetra10_count"],
            "minSICN_scope": "all structural elements",
            "minimum_minSICN": specimen["minimum_scaled_inverse_condition_number"],
            "p05_minSICN": specimen["p05_scaled_inverse_condition_number"],
            "min_sample_ray_crossings": min(rays),
            "max_sample_ray_crossings": max(rays),
            "candidate_matrix_area_um2": matrix_area,
            "candidate_matrix_area_relative_CAD_error_percent": (matrix_area / exact["epoxy_plane_area_um2"] - 1.)*100,
            "candidate_PMMA_area_um2": shell_area,
            "candidate_PMMA_area_relative_CAD_error_percent": (shell_area / exact["PMMA_plane_area_um2"] - 1.)*100,
            "cavity_facets_relative_CAD_volume_error_percent": specimen["closed_cavity_analytic_volume_error_fraction"]*100,
            "maximum_local_inner_seam_CAD_sagitta_nm": level["maximum_reference_CAD_arc_chord_deviation_nm"],
            "native_fracture_mesh_convergence": "NOT_EXECUTED",
            "mesh_report": source.relative_to(BASE).as_posix(),
            "mesh_report_sha256": sha256(source),
            "inner_seam_report": (MESH / "INNER_CAVITY_SEAM_VERIFICATION.json").relative_to(BASE).as_posix(),
        })
    with (HERE / "G01_OFFLINE_GEOMETRY_MESH_COMPARISON.csv").open("x", newline="", encoding="utf8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} offline geometry rows")


if __name__ == "__main__":
    main()
