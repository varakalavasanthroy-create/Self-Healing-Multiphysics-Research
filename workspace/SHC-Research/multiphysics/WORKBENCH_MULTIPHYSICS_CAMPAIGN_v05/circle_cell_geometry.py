"""Construct conservative planar circle intersections on the native triangular mesh."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from scipy.integrate import quad

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE_MESH = ROOT / ("MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/"
                      "v20261116_04/07_numerical_verification/three_grid_native_study/"
                      "07_fluent_meshes/CFD01_L1/topology.npz")
RADIUS = 30e-6


def cross(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def disk_edge_area(a, b):
    """Signed unit-disk area of the wedge from origin and an oriented line edge."""
    edge = b - a
    qa = edge @ edge
    qb = 2 * (a @ edge)
    qc = a @ a - 1
    discriminant = qb * qb - 4 * qa * qc
    roots = np.array([]) if discriminant <= 0 else (
        -qb + np.array([-1., 1.]) * np.sqrt(discriminant)) / (2 * qa)
    splits = np.r_[0., roots[(roots > 0.) & (roots < 1.)], 1.]
    area = 0.
    for t0, t1 in zip(splits[:-1], splits[1:]):
        left, right = a + t0 * edge, a + t1 * edge
        mid = a + .5 * (t0 + t1) * edge
        if mid @ mid <= 1.:
            area += .5 * cross(left, right)
        else:
            area += .5 * np.arctan2(cross(left, right), left @ right)
    return float(area)


def cell_fractions(vertices, radius):
    """Return liquid fraction and true cell areas for a disk centered at the origin."""
    normalized = np.asarray(vertices, dtype=float) / radius
    edges = np.roll(normalized, -1, axis=1) - normalized
    signed = cross(edges[:, 0], -edges[:, 2]) / 2
    area = abs(signed)
    if not np.all(area > 0) or not np.isfinite(area).all():
        raise ValueError("The mesh contains invalid triangles")
    distance = np.sqrt(np.einsum("ijk,ijk->ij", normalized, normalized))
    inner = distance.max(axis=1) <= 1
    # Axis-aligned culling is conservative and leaves any intersected cells eligible.
    close = np.all((normalized.min(axis=1) <= 1) & (normalized.max(axis=1) >= -1), axis=1)
    alpha = np.zeros(len(vertices))
    alpha[inner] = 1.
    for idx in np.flatnonzero(close & ~inner):
        tri = normalized[idx]
        geometric = sum(disk_edge_area(tri[j], tri[(j + 1) % 3]) for j in range(3))
        fraction = np.sign(signed[idx]) * geometric / area[idx]
        if not -2e-10 <= fraction <= 1 + 2e-10:
            raise ValueError(f"Unphysical overlap fraction {fraction} in cell {idx}")
        alpha[idx] = np.clip(fraction, 0., 1.)
    alpha[alpha < 1e-11] = 0.
    alpha[alpha > 1 - 1e-11] = 1.
    return alpha, area * radius**2


def x_slice_overlap(triangle):
    """Independent reference overlap by splitting at cell vertex abscissae."""
    tri = np.asarray(triangle)
    ends = np.unique(np.clip(tri[:, 0], -1., 1.))
    if len(ends) == 1:
        return 0.

    def overlap(x):
        ys = [
            a[1] + (x - a[0]) * (b[1] - a[1]) / (b[0] - a[0])
            for a, b in zip(tri, np.roll(tri, -1, axis=0))
            if min(a[0], b[0]) < x < max(a[0], b[0])
        ]
        if len(ys) != 2:
            return 0.
        cap = np.sqrt(max(0., 1. - x*x))
        return max(0., min(max(ys), cap) - max(min(ys), -cap))

    return sum(quad(overlap, a, b, epsabs=5e-14, epsrel=1e-9, limit=80)[0]
               for a, b in zip(ends[:-1], ends[1:]))


def prepare(output):
    with np.load(SOURCE_MESH) as mesh:
        vertices = mesh["points"][mesh["triangles"]]
        centers = mesh["centres"]
        reference_areas = mesh["areas"]
    calc, areas = cell_fractions(vertices, RADIUS)
    assert len(calc) == 14981 and np.max(abs(areas - reference_areas)) < 1e-22
    volume = float(calc @ areas)
    reference = np.pi * RADIUS**2
    assert abs(volume / reference - 1) < 2e-11
    reverse, _ = cell_fractions(vertices[:, ::-1], RADIUS)
    orientation_error = float(abs(reverse-calc).max())
    assert orientation_error < 2e-11
    middle = np.flatnonzero((calc > 0.) & (calc < 1.))
    reference_samples = middle[np.linspace(0, len(middle)-1, 12, dtype=int)]
    errors = [abs(x_slice_overlap(vertices[k] / RADIUS) - calc[k] * areas[k] / RADIUS**2)
              for k in reference_samples]
    assert max(errors) < 2e-10
    binary = np.linalg.norm(centers, axis=1) < RADIUS
    edge_lengths = np.linalg.norm(vertices-np.roll(vertices, -1, axis=1),axis=2)
    circle_cells = np.abs(np.linalg.norm(centers,axis=1) - RADIUS) <= edge_lengths.max(axis=1)
    metrics = {
        "reference_radius_m": RADIUS,
        "analytical_liquid_area_m2": reference, "geometric_initialized_area_m2": volume,
        "binary_centroid_area_m2": float(binary @ areas),
        "binary_centroid_radial_equivalent_m": float(np.sqrt((binary @ areas) / np.pi)),
        "nonzero_fraction_cells": int(np.count_nonzero(calc)),
        "mixed_fraction_cells": len(middle),
        "boundary_band_max_l1_fraction_difference": float(np.max(abs(calc[circle_cells]-binary[circle_cells]))),
        "integral_l1_fraction_difference_m2": float(abs(calc-binary) @ areas),
        "triangle_edge_near_circle_m": [float(edge_lengths[circle_cells].min()),
                                       float(edge_lengths[circle_cells].max())],
        "max_area_error_against_independent_x_slicing_over_r_squared": float(max(errors)),
        "orientation_absolute_difference": orientation_error,
        "geometric_area_relative_error": abs(volume / reference - 1)
    }
    output.mkdir(exist_ok=False)
    with (output / "circle_cell_fractions.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["mesh_cell_index_zero_based","x_m","y_m","cell_area_m2","exact_circle_liquid_fraction"])
        writer.writerows(zip(range(len(calc)),centers[:,0],centers[:,1],areas,calc))
    np.savez_compressed(output / "circle_cell_fractions.npz",centers=centers,areas=areas,alpha=calc)
    (output / "GEOMETRIC_INITIALIZATION.json").write_text(json.dumps(metrics,indent=2),encoding="utf-8")
    print(json.dumps(metrics,indent=2),flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=HERE/"FLUENT_CIRCLE_INITIALIZATION")
    prepare(parser.parse_args().output)
