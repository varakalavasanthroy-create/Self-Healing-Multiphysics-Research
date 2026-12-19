"""Prepare an independent signed-distance reference for the unchanged vent fixture."""

import hashlib
import json
from pathlib import Path

import numpy as np

from force_direction_screen import CHORD, HALF, HEIGHT, LOWER, RADIUS, UPPER, WALL_FIXTURE, profile


HERE = Path(__file__).resolve().parent
SOURCE = WALL_FIXTURE / "MENISCUS_INITIAL_GEOMETRY.npz"


def level_set(positions):
    x, y = (positions / HEIGHT).T
    lower, upper = profile(np.clip(y, -HALF, HALF))
    liquid = (np.abs(y) <= HALF) & (x >= lower) & (x <= upper)
    span = np.arcsin(HALF / RADIUS)
    distances = []
    for center, direction in ((LOWER - CHORD, 1.), (UPPER + CHORD, -1.)):
        angle = np.clip(np.arctan2(y, direction*(x-center)), -span, span)
        projected = np.column_stack((center + direction*RADIUS*np.cos(angle), RADIUS*np.sin(angle)))
        distances.append(np.linalg.norm(np.column_stack((x, y))-projected, axis=1))
    return HEIGHT * np.minimum(*distances) * np.where(liquid, 1., -1.)


def main():
    with np.load(SOURCE, allow_pickle=False) as archive:
        centers, alpha, areas = (archive[key] for key in ("centres", "alpha", "areas"))
    phi = level_set(centers)
    liquid, gas = (alpha > 1.-1e-8), (alpha < 1e-8)
    assert len(phi) == 15029 and np.isfinite(phi).all()
    assert liquid.sum() > 0 and gas.sum() > 0
    assert np.all(phi[liquid] > 0) and np.all(phi[gas] < 0)
    y = np.linspace(-HALF, HALF, 129)
    left, right = profile(y)
    exact = HEIGHT * np.r_[np.column_stack((left, y)), np.column_stack((right, y))]
    zero = float(np.max(np.abs(level_set(exact))))
    assert zero < 1e-18
    normal_tests = np.array([[LOWER - CHORD + RADIUS + 0.03, 0.], [UPPER + CHORD - RADIUS - 0.03, 0.],
                             [LOWER - CHORD + RADIUS - 0.03, 0.], [UPPER + CHORD - RADIUS + 0.03, 0.]])
    np.testing.assert_allclose(level_set(HEIGHT*normal_tests), HEIGHT * np.array([.03,.03,-.03,-.03]), atol=1e-19)
    area = float(areas @ alpha)
    expected = HEIGHT**2 * (UPPER-LOWER - 2. * (RADIUS**2*np.arcsin(HALF/RADIUS)-HALF*CHORD))
    assert abs(area/expected - 1.) < 1e-10
    out = HERE / "ANALYTIC_LEVEL_SET_REFERENCE.npz"
    with out.open("xb") as stream:
        np.savez_compressed(stream, cell_centres_m=centers, signed_distance_positive_liquid_m=phi, native_initial_vof=alpha)
    with SOURCE.open("rb") as stream:
        source_digest = hashlib.file_digest(stream, "sha256").hexdigest()
    result = {"status": "VERIFIED_OFFLINE_SIGNED_DISTANCE_REFERENCE_ONLY", "mesh_cells": len(phi),
              "bulk_liquid_cells_with_correct_sign": int(liquid.sum()), "bulk_gas_cells_with_correct_sign": int(gas.sum()),
              "mixed_cells": int(len(phi)-liquid.sum()-gas.sum()), "distance_extrema_m": [float(phi.min()), float(phi.max())],
              "max_arc_zero_residual_m": zero, "liquid_area_per_unit_depth_m2": area,
              "native_restarts_or_steps": 0, "fluent_field_convention_verified": False,
              "scope": "Positive liquid convention belongs to this geometric reference. Native phase convention and supported field initialization require verification before transport.",
              "native_source_path": str(SOURCE), "native_source_sha256": source_digest}
    with (HERE / "ANALYTIC_LEVEL_SET_REFERENCE.json").open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
