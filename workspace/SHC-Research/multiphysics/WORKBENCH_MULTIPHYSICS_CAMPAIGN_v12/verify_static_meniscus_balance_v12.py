"""Compare crossed-native and exact geometric force fields without running Fluent."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

import h5py
import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
V11 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11")
V07 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07")
sys.path[:0] = [str(V11), str(V07)]
from mixed_fluent_force_v11 import build, face_sum, mesh_data, verify_polygon_operator
from meniscus_geometry_v07 import FOLDER, GAP_PRESSURE, HALF, HEIGHT, LOWER, RADIUS, UPPER, CHORD, profile


# Geometric clipping is done in vent-height units. Each segment is considered only
# on the part of the circles that spans the vent and separates the finite slug.
ARCS = (
    (np.array([LOWER - CHORD, 0.]), (-np.arcsin(HALF / RADIUS), np.arcsin(HALF / RADIUS))),
    (np.array([UPPER + CHORD, 0.]), (np.pi - np.arcsin(HALF / RADIUS), np.pi + np.arcsin(HALF / RADIUS))),
)
NEAR = 1e-11
CASES = {"V07_triangular": FOLDER / "CASE", "V11_wall_quadrilateral": V11 / "WALL_ALIGNED_FIXTURE/NATIVE_01"}


def file_record(path):
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            checksum.update(block)
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": checksum.hexdigest()}


def disk_crossings(a, direction, center):
    shift = a-center
    length2 = float(direction @ direction)
    along = float(shift @ direction)
    disc = along**2 - length2*(float(shift @ shift) - RADIUS**2)
    if disc < 0:
        return []
    offset = np.sqrt(disc)
    return [float(t) for t in ((-along-offset)/length2, (-along+offset)/length2) if NEAR < t < 1.-NEAR]


def inside_slug(point):
    x, y = point
    if abs(y) > HALF + NEAR:
        return False
    left, right = profile(np.clip(y, -HALF, HALF))
    return left <= x <= right


def phase_of_segment(a, b):
    direction = b-a
    limits = [0., 1.]
    for center, _ in ARCS:
        limits.extend(disk_crossings(a, direction, center))
    if direction[1] != 0.:
        limits.extend(float(t) for t in ((-HALF-a[1])/direction[1], (HALF-a[1])/direction[1]) if 0. < t < 1.)
    fractions = sorted(set(limits))
    return float(sum(hi-lo for lo, hi in zip(fractions[:-1], fractions[1:])
                     if inside_slug(a+.5*(lo+hi)*direction)))


def independent_arc_integral(faces, vectors, cells, c0, c1):
    # For a convex polygon, dot outward edge normal with a test point to
    # determine which exact arc segments lie in that cell.
    out = np.zeros((cells, 2))
    cell_face_ids = [[] for _ in range(cells)]
    for index, cell in enumerate(c0):
        cell_face_ids[cell].append((index, 1))
    for index, cell in enumerate(c1):
        cell_face_ids[cell].append((index, -1))
    for index, owner_edges in enumerate(cell_face_ids):
        face_ids, side = map(np.asarray, zip(*owner_edges))
        edges = faces[face_ids]
        flat = edges.reshape(-1, 2)
        if (flat[:,0].max() < LOWER or flat[:,0].min() > UPPER
                or flat[:,1].max() < -HALF or flat[:,1].min() > HALF):
            continue
        outward = vectors[face_ids]*side[:,None]
        for arc_number, (center, (start, end)) in enumerate(ARCS):
            limits = [start, end]
            for a, b in edges:
                e = b-a
                for t in disk_crossings(a, e, center):
                    x, y = a+t*e-center
                    theta = np.arctan2(y, x)
                    if arc_number and theta < 0:
                        theta += 2*np.pi
                    if start < theta < end:
                        limits.append(float(theta))
            limits = sorted(set(limits))
            for lo, hi in zip(limits[:-1], limits[1:]):
                angle = .5*(lo+hi)
                check = center+RADIUS*np.array([np.cos(angle), np.sin(angle)])
                if np.all(np.einsum("ij,ij->i", outward, check-edges[:,0]) <= NEAR):
                    out[index] += RADIUS*np.array([np.sin(hi)-np.sin(lo), np.cos(lo)-np.cos(hi)])
    return out


def check_geometry():
    center_line = phase_of_segment(np.array([LOWER-1., 0.]), np.array([UPPER+1., 0.]))
    both_arcs = (profile(0.)[1]-profile(0.)[0])/(UPPER-LOWER+2.)
    assert abs(center_line-both_arcs) < 1e-13
    for y in (-HALF, HALF):
        assert np.isclose(phase_of_segment(np.array([LOWER-1., y]), np.array([UPPER+1., y])),
                          (UPPER-LOWER)/(UPPER-LOWER+2.), rtol=0, atol=1e-13)
    assert phase_of_segment(np.array([UPPER+1., -HALF]), np.array([UPPER+1., HALF])) == 0.
    verify_polygon_operator()


def value_rms(values, area):
    weights = area/area.sum()
    amp2 = np.einsum("ij,ij->i", values, values) if values.ndim == 2 else values**2
    return float(np.sqrt(weights @ amp2))


def regional_values(data, masks, exact_p, exact_b, raw_p):
    area = data["area_m2"]
    native_b = data["native_body_force"]
    native_curvature = data["native_curvature_m_inv"]
    region_rows = {}
    for label, mask in masks.items():
        mids = mask & (np.linalg.norm(exact_b, axis=1) > 1e4)
        exact = exact_b[mids]
        measured = native_b[mids]
        norm = np.linalg.norm(exact, axis=1)
        amp = np.linalg.norm(measured, axis=1)
        comparable_force = amp > 1e4
        refdir = exact / norm[:, None]
        signed_projection = np.einsum("ij,ij->i", measured, refdir)
        across = measured-signed_projection[:,None]*refdir
        angle = np.degrees(np.arccos(np.clip(signed_projection[comparable_force]/amp[comparable_force], -1, 1)))
        # The stored curvature varies by cell. Positive counts use the sign
        # convention verified by the previous V09 native reconstruction.
        reference_k = -1./(RADIUS*HEIGHT)
        region_rows[label] = {
            "native_mask_cell_count": int(mask.sum()),
            "analytic_cut_cell_count_in_native_mask": int(mids.sum()),
            "native_body_nontrivial_cell_count": int(comparable_force.sum()),
            "native_curvature_rms_error_over_expected_magnitude": value_rms(
                (native_curvature[mask]-reference_k)/abs(reference_k), area[mask]),
            "native_curvature_opposite_sign_count": int(np.count_nonzero(native_curvature[mask] > 0)),
            "native_force_opposite_sign_count": int(np.count_nonzero(signed_projection[comparable_force] < 0)),
            "native_force_and_curvature_opposite_sign_count": int(np.count_nonzero(
                (signed_projection[comparable_force] < 0) & (native_curvature[mids][comparable_force] > 0))),
            "native_force_angle_rms_deg": value_rms(angle, area[mids][comparable_force]),
            "native_force_axis_error_rms_deg": value_rms(np.minimum(angle, 180.-angle), area[mids][comparable_force]),
            "reference_body_rms_N_m3": value_rms(exact_b[mask], area[mask]),
            "native_body_rms_N_m3": value_rms(native_b[mask], area[mask]),
            "component_error_along_exact_force_rms_N_m3": value_rms(signed_projection-norm, area[mids]),
            "component_error_across_exact_force_rms_N_m3": value_rms(across, area[mids]),
            "body_source_error_rms_N_m3": value_rms((native_b-exact_b)[mask], area[mask]),
            "native_pressure_operator_error_rms_N_m3": value_rms((raw_p-exact_p)[mask], area[mask]),
            "native_force_sum_rms_N_m3": value_rms((raw_p+native_b)[mask], area[mask]),
            "exact_source_with_native_pressure_sum_rms_N_m3": value_rms((raw_p+exact_b)[mask], area[mask]),
            "native_source_with_exact_pressure_sum_rms_N_m3": value_rms((exact_p+native_b)[mask], area[mask]),
            "geometric_pressure_plus_source_sum_rms_N_m3": value_rms((exact_p+exact_b)[mask], area[mask]),
        }
    return region_rows


def analyze(case):
    stem = case / "endpoint"
    snapshot = stem.with_suffix(".npz")
    data, _, masks, _, _, _ = build(stem, snapshot)
    c0, c1, zones, (xy, area, vectors, _, _) = mesh_data(stem)
    with h5py.File(stem.with_suffix(".cas.h5"), "r") as hdf:
        mesh = hdf["meshes/1"]
        xyz = mesh["nodes/coords/1"][:] / HEIGHT
        faces = xyz[mesh["faces/nodes/1/nodes"][:].reshape(-1, 2).astype(int)-1]
    face_alpha = np.zeros(len(faces))
    in_vent = (faces[:,:,0].max(axis=1)>=LOWER)&(faces[:,:,0].min(axis=1)<=UPPER)
    for face in np.flatnonzero(in_vent):
        face_alpha[face] = phase_of_segment(*faces[face])
    assert np.all((face_alpha>=0)&(face_alpha<=1.))
    for outlet in ("crack_exit", "gas_vent"):
        assert not np.any(face_alpha[slice(*zones[outlet])])
    exact_p = face_sum(vectors*(float(GAP_PRESSURE)*face_alpha[:,None]), c0, c1, len(area))/area[:,None]
    arc_sum = independent_arc_integral(faces, vectors / HEIGHT, len(area), c0, c1) * HEIGHT
    exact_b = -float(GAP_PRESSURE)*arc_sum/area[:,None]
    geometric_residual = exact_p+exact_b
    rel_exact = np.max(np.linalg.norm(geometric_residual, axis=1))/np.max(np.linalg.norm(exact_b, axis=1))
    assert rel_exact < 1e-10, rel_exact
    arc_total = [np.einsum("i,ij->j", area[select], exact_b[select]).tolist()
                 for select in (xy[:,0] < -.5*(133.+102.)*1e-6, xy[:,0] >= -.5*(133.+102.)*1e-6)]
    assert np.allclose(arc_total, [[-float(GAP_PRESSURE)*HEIGHT, 0.], [float(GAP_PRESSURE)*HEIGHT, 0.]],
                       rtol=0, atol=5e-12)
    initial_npz = case / "initial.npz"
    with np.load(initial_npz) as stored:
        dist, ids = cKDTree(stored["xy_m"]).query(xy)
        assert dist.max()<1e-15 and len(np.unique(ids))==len(xy)
        alpha_delta = data["alpha"]-stored["alpha"][ids]
    assert np.max(np.abs(alpha_delta)) < 1e-10
    native_receipt = case / "EXECUTION.json"
    pins = [file_record(path) for path in
            (stem.with_suffix(".cas.h5"), stem.with_suffix(".dat.h5"), initial_npz, snapshot)]
    receipt_data = json.loads(native_receipt.read_text(encoding="utf-8"))
    for pin in pins:
        assert pin["sha256"] == receipt_data["native_file_sha256"][Path(pin["path"]).name]
    return {
        "cell_count": len(area),
        "data_source_pins": [*pins, file_record(native_receipt)],
        "max_endpoint_alpha_difference_from_initialized": float(np.max(np.abs(alpha_delta))),
        "exact_static_geom_balance_max_relative_to_peak": float(rel_exact),
        "exact_static_geom_integrated_left_right_capillary_force_N_per_depth_m": arc_total,
        "regions": regional_values(data, masks, exact_p, exact_b, data["pressure_gauss_N_m3"]),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "STATIC_MENISCUS_BALANCE_V12.json")
    args = parser.parse_args()
    check_geometry()
    plan = json.loads((CASES["V11_wall_quadrilateral"] / "PLAN.json").read_text(encoding="utf8"))
    checkpoint_source = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02")
    accepted_checkpoint = [file_record(checkpoint_source / name) for name in plan["A03_hashes"]]
    for pin, expected in zip(accepted_checkpoint, plan["A03_hashes"].values()):
        assert pin["sha256"] == expected
    result = {
        "mathematical_scope": "Static finite slug at the archived 1.5 ns fixture sampling state.",
        "comparison": "Independent sharp circle-arc integration and edge-averaged analytic pressures are evaluated on exact native triangles/quads. Crossed fields separate native source and native pressure errors relative to the sharp reference.",
        "limitation": "Exact sharp equilibrium is a finite-volume reference using analytic interface geometry. This is not a Fluent momentum residual or a native correction, and neither the frozen field nor its cut-cell source represents moving A03 transport.",
        "pressure_jump_Pa": float(GAP_PRESSURE),
        "curvature_m_inverse_for_liquid_fraction_gradient": float(-1./(RADIUS*HEIGHT)),
        "radius_m": float(RADIUS*HEIGHT),
        "A03_time_advanced_s": 0,
        "A03_accepted_checkpoint_s": 15e-9,
        "A03_accepted_checkpoint_verified_sha256": accepted_checkpoint,
        "cases": {label: analyze(case) for label, case in CASES.items()},
    }
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    for case, values in result["cases"].items():
        print(case, "independent exact balance", values["exact_static_geom_balance_max_relative_to_peak"])
        for region, row in values["regions"].items():
            if region in {"left_wall", "right_wall", "interior"}:
                print(region, "body vs pressure errors GN/m3",
                      f"{row['body_source_error_rms_N_m3']/1e9:.5f}",
                      f"{row['native_pressure_operator_error_rms_N_m3']/1e9:.5f}")
