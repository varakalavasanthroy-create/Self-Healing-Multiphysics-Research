"""Screen if scalar curvature changes can repair a saved Fluent force pattern."""

import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree


HERE = Path(__file__).resolve().parent
MULTIPHYSICS = HERE.parents[1]
ROOT = MULTIPHYSICS.parent
V04 = MULTIPHYSICS / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04"
V07 = MULTIPHYSICS / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07"
V09 = MULTIPHYSICS / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09"
V11 = MULTIPHYSICS / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11"
V12 = MULTIPHYSICS / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v12"
WALL_FIXTURE = V11 / "WALL_ALIGNED_FIXTURE"
sys.path.insert(0, str(V07))
from meniscus_geometry_v07 import CHORD, GAP_PRESSURE, HALF, HEIGHT, LOWER, MESH, RADIUS, UPPER, profile


ARCHIVES = {
    "V07_triangular": (V09 / "FLUENT_FORCE_BALANCE/V07_TWO.npz", MESH),
    "V11_wall_quadrilateral": (WALL_FIXTURE / "NATIVE_01/MIXED_CELL_FORCE_FIELDS.npz", WALL_FIXTURE / "MIXED_TOPOLOGY.npz"),
}
PLAN_PATH = WALL_FIXTURE / "NATIVE_01/PLAN.json"
V12_RESULT = V12 / "STATIC_MENISCUS_BALANCE_V12.json"
NATIVE_FIELDS = ("native_body_force", "native_curvature_m_inv", "pressure_gauss_N_m3", "area_m2")
REGIONS = ("left_wall", "right_wall", "interior")
K_REFERENCE = -1.0 / (RADIUS * HEIGHT)


def provenance(path):
    with path.open("rb") as source:
        checksum = hashlib.file_digest(source, "sha256").hexdigest()
    return {"path": path.relative_to(ROOT).as_posix(), "bytes": path.stat().st_size, "sha256": checksum}


def inside_liquid(xy):
    x, y = xy
    if not -HALF - 1e-11 <= y <= HALF + 1e-11:
        return False
    left, right = profile(np.clip(y, -HALF, HALF))
    return bool(left <= x <= right)


def segment_fraction(start, end):
    """Use exact roots along the face, then classify the intervals by midpoint."""
    direction = end - start
    length_sq = float(direction @ direction)
    if length_sq == 0.0:
        raise ValueError("A mesh polygon has a collapsed edge")
    cuts = [0.0, 1.0]
    for origin in (LOWER - CHORD, UPPER + CHORD):
        delta = start - [origin, 0.0]
        proj = float(delta @ direction)
        discriminant = proj**2 - length_sq * (float(delta @ delta) - RADIUS**2)
        if discriminant >= 0.0:
            root = np.sqrt(discriminant)
            cuts.extend(t for t in ((-proj - root) / length_sq, (-proj + root) / length_sq) if 0.0 < t < 1.0)
    if direction[1] != 0.0:
        cuts.extend(t for t in ((-HALF - start[1]) / direction[1], (HALF - start[1]) / direction[1]) if 0.0 < t < 1.0)
    cuts = sorted(set(cuts))
    return sum(hi - lo for lo, hi in zip(cuts[:-1], cuts[1:]) if inside_liquid(start + .5 * (lo + hi) * direction))


def exact_pressure(mesh_path, data):
    with np.load(mesh_path, allow_pickle=False) as mesh:
        points = mesh["points"] / HEIGHT
        if "triangles" in mesh:
            polygons = mesh["triangles"]
        else:
            offsets, nodes = mesh["offsets"], mesh["cell_nodes"]
            polygons = [nodes[lo:hi] for lo, hi in zip(offsets[:-1], offsets[1:])]
        distance, registration = cKDTree(mesh["centres"]).query(data["xy_m"])
        area = data["area_m2"]
        assert distance.max() < 1e-15 and len(np.unique(registration)) == len(area) == len(polygons)
        assert np.allclose(mesh["areas"][registration], area, rtol=1e-9, atol=1e-20)
        output = np.zeros((len(area), 2))
        for cell, index in enumerate(registration):
            vertices = points[polygons[index]]
            if (vertices[:, 0].max() < LOWER or vertices[:, 0].min() > UPPER
                    or vertices[:, 1].max() < -HALF or vertices[:, 1].min() > HALF):
                continue
            following = np.roll(vertices, -1, axis=0)
            dx, dy = (following - vertices).T
            sign = np.sign(np.sum(vertices[:, 0] * following[:, 1] - following[:, 0] * vertices[:, 1]))
            outward = sign * np.column_stack((dy, -dx))
            coverage = np.array([segment_fraction(first, second) for first, second in zip(vertices, following)])
            output[cell] = GAP_PRESSURE * HEIGHT * (coverage @ outward) / area[cell]
        return output, float(distance.max())


def rms(vectors, weights):
    squared = np.einsum("ij,ij->i", vectors, vectors)
    return float(np.sqrt(weights @ squared / weights.sum()))


def best_scalar_source(pressure, force, support):
    """Independent cellwise oracle. The saved force line and support stay fixed."""
    direction = np.zeros_like(force)
    direction[support] = force[support] / np.linalg.norm(force[support], axis=1)[:, None]
    amplitude = -np.einsum("ij,ij->i", pressure, direction)
    return amplitude[:, None] * direction, np.maximum(amplitude, 0.0)[:, None] * direction


def analyze(case, native_archive, topology, plan, v12):
    with np.load(native_archive, allow_pickle=False) as source:
        data = {field: source[field] for field in (*NATIVE_FIELDS, "xy_m")}
        prefix = "mask_" if "mask_wall" in source else "region_"
        masks = {region: source[prefix + region] for region in REGIONS}
    area, curvature = data["area_m2"], data["native_curvature_m_inv"]
    force, pressure = data["native_body_force"], data["pressure_gauss_N_m3"]
    geometry, registration = exact_pressure(topology, data)
    assert all(np.isfinite(array).all() for array in (force, pressure, geometry, curvature))
    active = np.linalg.norm(force, axis=1) > 1e-15 * np.max(np.linalg.norm(force, axis=1))
    k_resolved = abs(curvature) > 1e-12 * abs(K_REFERENCE)
    rescaled = force.copy()
    rescaled[k_resolved] *= (K_REFERENCE / curvature[k_resolved])[:, None]
    report = {
        "sources": [provenance(native_archive), provenance(topology)],
        "native_cells": int(len(area)),
        "maximum_registration_error_m": registration,
        "regions": {},
    }
    rows = []
    for pressure_name, fixed in (("saved_native_pressure", pressure), ("exact_arc_pressure", geometry)):
        best, nonnegative = best_scalar_source(fixed, force, active)
        for region, mask in masks.items():
            key = f"{pressure_name}/{region}"
            baseline = plan["baseline_force_regions"][region]["net_capillary_pressure_N_m3_rms"]
            weights = area[mask]
            oracle = rms((fixed + best)[mask], weights)
            normal_oracle = rms((fixed + nonnegative)[mask], weights)
            native = rms((fixed + force)[mask], weights)
            adjusted = rms((fixed + rescaled)[mask], weights)
            reference_source = rms((fixed - geometry)[mask], weights)
            assert oracle <= min(normal_oracle, adjusted) + 1e-5
            assert normal_oracle <= native + 1e-5
            if pressure_name == "saved_native_pressure":
                old = v12["regions"][region]
                assert np.isclose(native, old["native_force_sum_rms_N_m3"], rtol=1e-12)
                assert np.isclose(reference_source, old["exact_source_with_native_pressure_sum_rms_N_m3"], rtol=1e-9)
            else:
                assert np.isclose(native, v12["regions"][region]["native_source_with_exact_pressure_sum_rms_N_m3"], rtol=1e-9)
            report["regions"][key] = {
                "cells": int(mask.sum()),
                "cells_without_saved_force": int(np.count_nonzero(mask & ~active)),
                "active_cells_with_unresolved_curvature": int(np.count_nonzero(mask & active & ~k_resolved)),
                "frozen_v07_comparator_RMS_N_m3": baseline,
                "stored_force_RMS_N_m3": native,
                "replace_stored_curvature_RMS_N_m3": adjusted,
                "oracle_signed_cell_scalars_lower_bound_RMS_N_m3": oracle,
                "oracle_nonnegative_cell_scalars_lower_bound_RMS_N_m3": normal_oracle,
                "exact_reference_force_RMS_N_m3": reference_source,
                "signed_lower_bound_strictly_below_v07": oracle < baseline,
            }
            rows.append((case, pressure_name, region, int(mask.sum()), baseline, native, adjusted, oracle, normal_oracle, reference_source))
    return report, rows


def main():
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    v12 = json.loads(V12_RESULT.read_text(encoding="utf-8"))
    for case in v12["cases"].values():
        for item in case["data_source_pins"]:
            assert provenance(ROOT / item["path"])["sha256"] == item["sha256"]
    checkpoint = []
    for relative, sha in plan["A03_hashes"].items():
        item = provenance(MULTIPHYSICS / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02" / relative)
        assert item["sha256"] == sha
        checkpoint.append(item)
    records, result_rows = {}, []
    for name, (native, mesh) in ARCHIVES.items():
        records[name], new_rows = analyze(name, native, mesh, plan, v12["cases"][name])
        result_rows.extend(new_rows)
    result = {
        "scope": "Counterfactual scalar rescaling of the saved source vectors on the two static 1.5 ns native fixtures",
        "limitations": [
            "Oracle free scales can use any magnitude or sign on each cell and are a mathematical lower bound, not a Fluent model.",
            "Rescaling by exact/stored curvature assumes local proportionality to the saved curvature and keeps unresolved-curvature cells unchanged.",
            "The fixed saved pressure case is a diagnostic. A changed solver's pressure, source directions and source support can all change.",
            "Exact pressure is a static sharp-interface reference and not the complete Fluent momentum operator.",
        ],
        "curvature_reference_m_inverse": float(K_REFERENCE),
        "archive_fixture_native_receipts_reverified": True,
        "input_pins": [provenance(PLAN_PATH), provenance(V12_RESULT)],
        "A03_last_admitted_time_s": 15e-9,
        "A03_checkpoint_sha256_verified": checkpoint,
        "native_solver_launches": 0,
        "stage_9_10_11_gate_promotion": False,
        "cases": records,
    }
    with (HERE / "FORCE_DIRECTION_SCREEN.json").open("x", encoding="utf-8") as output:
        json.dump(result, output, indent=2, allow_nan=False)
        output.write("\n")
    with (HERE / "FORCE_DIRECTION_SCREEN.csv").open("x", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(("case", "pressure", "region", "cells", "frozen_v07", "native_force", "exact_curvature_rescale",
                         "best_signed_preserved_force_direction", "best_nonnegative_preserved_force_direction", "exact_arc_force"))
        writer.writerows(result_rows)
    for name, pressure, region, _, bound, native, adjusted, oracle, _, _ in result_rows:
        print(name, pressure, region, "native %.5g exact-curvature %.5g oracle %.5g frozen %.5g GN/m^3" % (
            native / 1e9, adjusted / 1e9, oracle / 1e9, bound / 1e9))


if __name__ == "__main__":
    main()
