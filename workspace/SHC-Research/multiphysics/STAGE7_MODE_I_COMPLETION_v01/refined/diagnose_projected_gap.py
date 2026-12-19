"""Localize possible crossing in the original crack on uncertified refined faces."""

import argparse
import json
from pathlib import Path
import numpy as np
from ansys.dpf import core as dpf
from ansys.mapdl import reader

from read_refined_native import (
    AXIS, HERE, NATIVE_DIR, PLAN_NAME, SOURCE, bernstein, check_topology, make_trace,
    read_json, sha, source_geometry, tri6_shape, verify_deck,
)


def candidate_points(order=64):
    grid = [[i/order, j/order, (order-i-j)/order] for i in range(order+1) for j in range(order-i+1)]
    boundary = np.asarray([point for point in grid if 0. in point])
    refined = [(1-shift)*boundary + shift/3 for shift in 2.0**-np.arange(7, 21, 3)]
    return np.vstack((grid, *refined))


def invert(trace, coefficients, physical, seed):
    coordinates = seed.copy()
    valid = np.ones(len(coordinates), dtype=bool)
    result = np.full(len(coordinates), np.nan)
    error = result.copy()
    cells = np.full(len(coordinates), -1, dtype=int)
    for iteration in range(10):
        indices = np.flatnonzero(valid)
        locations = trace.find(*coordinates[indices].T)
        inside = locations >= 0
        valid[indices[~inside]] = False
        indices, locations = indices[inside], locations[inside]
        current = coordinates[indices]
        _, interpolated = trace.local(coefficients, current, locations)
        if iteration == 9:
            result[indices] = interpolated[:, 1]
            cells[indices] = locations
            error[indices] = np.linalg.norm(current + interpolated[:, AXIS] - physical[indices], axis=1)
        else:
            coordinates[indices] = physical[indices] - interpolated[:, AXIS]
    return result, error, cells


def child_interpolation():
    a, b, c = np.eye(3)
    ab, bc, ca = (a+b)/2, (b+c)/2, (c+a)/2
    corners = np.array([[a, ab, ca], [ab, b, bc], [ca, bc, c], [ab, bc, ca]])
    nodes = np.concatenate((corners, (corners + np.roll(corners, -1, axis=1))/2), axis=1)
    return tri6_shape(nodes)


def certify_by_subdivision(jumps, factor, allowance, depth=8):
    transfer = child_interpolation()
    checked, unavailable, min_bound = 0, 0, np.inf
    while len(jumps):
        margins = bernstein(jumps[..., 1]) - factor*np.linalg.norm(bernstein(jumps[..., AXIS]), axis=-1) - allowance
        passed = np.all(margins >= 0, axis=1)
        checked += int(passed.sum())
        if passed.any():
            min_bound = min(min_bound, float(margins[passed].min()))
        # Such a cell will not be rescued by splitting and is outside scope of a
        # sufficient nonnegative bound. This is not a physical crossing test.
        upper_support = bernstein(jumps[..., 1]).max(axis=1)
        reject = (~passed) & (upper_support < allowance)
        unavailable += int(reject.sum())
        if depth == 0:
            unavailable += int((~passed & ~reject).sum())
            break
        jumps = np.einsum("cnm,fmi->fcni", transfer, jumps[~passed & ~reject]).reshape(-1, 6, 3)
        depth -= 1
    return {
        "certified_sufficient_subtriangles": checked,
        "uncertified_subtriangles": unavailable,
        "minimum_accepted_lower_bound_m": min_bound if np.isfinite(min_bound) else None,
    }


def main(output_path):
    result = HERE / "REFINED_NATIVE_READBACK.json"
    already = read_json(result)
    rst = NATIVE_DIR / "G01_Mode_I_Matched_Refinement_files/dp0/SYS-1/MECH/file.rst"
    recorded = next(item for item in already["sources"] if item["path"] == rst.as_posix())
    assert sha(rst) == recorded["sha256"]
    plan = read_json(HERE / PLAN_NAME)
    verify_deck(rst, NATIVE_DIR, plan)
    ids, lo, hi, ties, split, _ = source_geometry(plan)
    mesh = dict(np.load(SOURCE, allow_pickle=False))
    trace = make_trace(mesh, split)
    xyz = check_topology(reader.read_binary(rst), mesh, plan, ids, lo, hi, split)
    chart = xyz.copy()
    chart[1:plan["solid_nodes"]+1] = mesh["xyz"]
    for old, duplicate in split.items():
        chart[duplicate] = chart[old]
    difference = xyz - chart
    reference_faces = trace.ref[..., AXIS]
    basis = tri6_shape(candidate_points())
    allowance = plan["frozen_comparison_checks"]["projected_gap_arithmetic_tolerance_m"]
    server = dpf.start_local_server(
        ansys_path="C:/Program Files/ANSYS Inc/v261",
        config=dpf.AvailableServerConfigs.InProcessServer, as_global=False,
    )
    model = dpf.Model(str(rst), server=server)
    results = []
    for i in range(2, 6):
        state = already["states"][i-1]
        field = model.results.displacement.on_time_scoping([i]).eval()[0]
        u = np.full_like(xyz, np.nan)
        u[field.scoping.ids] = field.data
        for old, duplicate in ties:
            if np.isnan(u[duplicate]).all():
                u[duplicate] = u[old]
        u += difference
        lower, upper = [trace.coefficients(u, side) for side in ("lower", "upper")]
        dxl, dyl = trace.bounds(lower)
        dxu, dyu = trace.bounds(upper)
        assert max(dxl, dxu) < 1
        lower_lip, upper_lip = dyl / (1-dxl), dyu / (1-dxu)
        jumps = u[trace.hi_ids] - u[trace.lo_ids]
        controls = bernstein(jumps[..., 1]) - max(lower_lip, upper_lip) * np.linalg.norm(bernstein(jumps[..., AXIS]), axis=-1)
        bad = np.flatnonzero(np.min(controls - allowance, axis=1) < 0)
        assert len(bad) == state["crack_face_gap"]["continuum_uncertified_triangles"]
        adaptive = certify_by_subdivision(jumps[bad], max(lower_lip, upper_lip), allowance)
        reference = (basis @ reference_faces[bad]).reshape(-1, 2)
        displacement = (u[trace.lo_ids[bad]][..., AXIS] + u[trace.hi_ids[bad]][..., AXIS]) / 2
        physical = reference + (basis @ displacement).reshape(-1, 2)
        bottom, bottom_error, bottom_cells = invert(trace, lower, physical, reference)
        top, top_error, top_cells = invert(trace, upper, physical, reference)
        signed = top - bottom
        error = lower_lip*bottom_error + upper_lip*top_error + allowance
        valid = np.isfinite(signed) & np.isfinite(error)
        assert valid.sum() > 0
        index = np.nanargmin(signed)
        results.append({
            "saved_set": i, "support_separation_m": state["support_separation_m"],
            "uncertified_ref_faces_examined": len(bad),
            "candidate_projected_samples": len(signed),
            "inside_both_deformed_graphs": int(valid.sum()),
            "negative_vertical_gap_beyond_error_guard_count": int(np.sum(signed[valid] < -error[valid])),
            "minimum_common_projection_vertical_gap_m": float(signed[index]),
            "roundtrip_plus_arithmetic_error_bound_at_minimum_m": float(error[index]),
            "sample_physical_xz_m_at_minimum": physical[index].tolist(),
            "final_lower_and_upper_face_zero_based_index": [int(bottom_cells[index]), int(top_cells[index])],
            "adaptive_sufficient_bound_on_originally_uncertified_faces": adaptive,
            "loaded_full_surface_pass_with_adaptive_bound": adaptive["uncertified_subtriangles"] == 0,
        })
    output = {
        "status": "TARGETED_COMMON_PROJECTION_GAP_DIAGNOSTIC",
        "scope": "The original arithmetic and physical tangent-map guards are retained. Exact polynomial subdivision can tighten the sufficient lower bound without changing the physical model. Separate targeted samples cover initially uncertified triangles and cluster near edges. Positive samples alone are insufficient to certify the complete surface.",
        "states": results, "native_rst_sha256": recorded["sha256"], "prior_readback_sha256": sha(result),
    }
    with output_path.open("x", encoding="utf8") as stream:
        json.dump(output, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(results[-1], indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "REFINED_PROJECTION_EDGE_DIAGNOSTIC.json")
    main(parser.parse_args().output)
