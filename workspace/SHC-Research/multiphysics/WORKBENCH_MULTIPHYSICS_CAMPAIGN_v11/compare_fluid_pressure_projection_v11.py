"""Reapply the V09 fixed-source face-pressure diagnostic to both native V11 test meshes."""

import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.sparse.linalg import lsmr
from scipy.spatial import cKDTree

from mixed_fluent_force_v11 import CASES, build, mesh_data
from pressure_force_compatibility import matrices, vector_rms

HERE = Path(__file__).resolve().parent
FILES = {
    "V07_triangular": CASES["V07_TWO"] / "endpoint",
    "V11_wall_quadrilateral": HERE / "WALL_ALIGNED_FIXTURE/NATIVE_01/endpoint",
}


def compare(stem):
    fields, _, regions, _, pressures, _ = build(stem, stem.with_suffix(".npz"))
    outer, inner, zones, (xy, area, normals, centroids, _) = mesh_data(stem)
    face_map = matrices(area, outer, inner, normals)
    assert np.allclose((face_map @ pressures).reshape(-1, 2), fields["pressure_gauss_N_m3"],
                       rtol=1e-10, atol=1e-3)
    # Select the same 4 micrometre band about analytical arcs on both meshes.
    left_x, right_x = -150.32050807568876e-6, -84.67949192431124e-6
    left, right = np.hypot(centroids[:, 0] - left_x, centroids[:, 1]), np.hypot(centroids[:, 0] - right_x, centroids[:, 1])
    isleft = (centroids[:, 0] > -141e-6) & (centroids[:, 0] < -122e-6)
    isright = (centroids[:, 0] > -114e-6) & (centroids[:, 0] < -94e-6)
    near = ((abs(left - 20e-6) <= 4e-6) & isleft) | ((abs(right - 20e-6) <= 4e-6) & isright)
    near &= abs(centroids[:, 1]) <= 10.001e-6
    wall = np.zeros(len(centroids), dtype=bool)
    wall[slice(*zones["solid_wall"])] = True
    eligible = np.arange(len(centroids)) < len(inner)
    weights = np.repeat(np.sqrt(area), 2)
    base = fields["net_capillary_pressure_N_m3"]
    rows = []
    for allow_wall in (False, True):
        use = near & (eligible | (wall if allow_wall else False))
        cells = np.unique(np.r_[outer[use], inner[use[:len(inner)]]])
        in_band = np.isin(np.arange(len(xy)), cells)
        mask = np.repeat(in_band, 2)
        operator = face_map[mask][:, use].multiply(weights[mask, None]).tocsr() * 1600.
        rhs = -base.ravel()[mask] * weights[mask]
        fit = lsmr(operator, rhs, atol=1e-12, btol=1e-12, conlim=1e10, maxiter=4*operator.shape[1])
        assert fit[1] in (1, 2)
        residual = rhs - operator @ fit[0]
        normal_error = np.linalg.norm(operator.T @ residual) / (np.linalg.norm(operator.data) * np.linalg.norm(rhs))
        assert normal_error < 1e-9
        correction = np.zeros(len(centroids))
        correction[use] = fit[0]*1600.
        projected = base + (face_map@correction).reshape(-1, 2)
        rows.append({
            "wall_face_pressure_free": allow_wall,
            "active_face_count": int(use.sum()),
            "active_cell_count": len(cells),
            "included_frozen_mixed_wall_cells": int((regions["wall"] & in_band).sum()),
            "weighted_remainder_fraction": float(np.linalg.norm(residual) / np.linalg.norm(rhs)),
            "max_abs_face_pressure_adjustment_Pa": float(np.max(abs(correction))),
            "normal_equation_relative_residual": float(normal_error),
            "base_RMS_N_m3": vector_rms(base, area, in_band),
            "projected_RMS_N_m3": vector_rms(projected, area, in_band),
        })
    return {
        "case_sha256": hashlib.sha256(stem.with_suffix(".cas.h5").read_bytes()).hexdigest(),
        "data_sha256": hashlib.sha256(stem.with_suffix(".dat.h5").read_bytes()).hexdigest(),
        "results": rows,
    }


if __name__ == "__main__":
    result = {
        "scope": "Fixed archived native body force and the common registered face-to-cell Gauss pressure operator.",
        "limitation": "Local independent face adjustment in a matched 4 micrometre analytical arc band. Outlet and nonselected pressure are pinned. This is an operator diagnostic, without a new Fluent pressure or time step.",
        "cases": {key: compare(stem) for key, stem in FILES.items()},
    }
    with (HERE / "FIXED_FORCE_PRESSURE_PROJECTION_V11.json").open("x", encoding="utf8") as stream:
        json.dump(result, stream, indent=2)
    for key, record in result["cases"].items():
        print(key, [x["weighted_remainder_fraction"] for x in record["results"]])
