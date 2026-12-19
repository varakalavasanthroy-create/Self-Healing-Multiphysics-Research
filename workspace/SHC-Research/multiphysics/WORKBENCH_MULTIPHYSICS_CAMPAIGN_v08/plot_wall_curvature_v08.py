"""Plot matched Fluent curvature, pressure and velocity from native fixture fields."""

import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import Normalize, SymLogNorm
import numpy as np

from fluent_curvature_v08 import ARCHIVED, FIXTURE
from meniscus_geometry_v07 import HEIGHT, LOWER, UPPER, MESH, profile
from prepare_l2_meniscus_v07 import L2


def load_fields(folder, mesh_path):
    with np.load(folder / "endpoint.npz") as raw, np.load(mesh_path) as mesh:
        xy = raw["xy_m"]
        assert np.array_equal(xy, mesh["centres"])
        triangles = mesh["points"][mesh["triangles"]] * 1e6
        assert len(triangles) == len(xy)
        return xy, triangles, raw["alpha"], raw["pressure_Pa"], np.linalg.norm(
            raw["velocity_m_s"], axis=1
        ), raw["phase2_SV_VOF_CURVATURE"]


def field_summary(xy, alpha, pressure, speed, curvature, radius):
    x, y = xy.T / HEIGHT
    center = (LOWER + UPPER) / 2
    same_region = (x > LOWER - .7) & (x < UPPER + .55)
    mixed = same_region & (alpha > .01) & (alpha < .99)
    wall = abs(y) > .425
    for arc, side in (("left", x < center), ("right", x > center)):
        for region, distance in (("wall_1p5um", wall), ("interior", ~wall)):
            subset = mixed & side & distance
            if not np.any(subset):
                raise ValueError(f"No input cells for {arc} {region}")
            scaled = curvature[subset] * radius
            yield (
                arc, region, int(np.count_nonzero(subset)), float(np.count_nonzero(scaled < 0)),
                float(np.median(curvature[subset])), float(np.sqrt(np.mean((abs(scaled) - 1) ** 2))),
                float(pressure[subset].min()), float(pressure[subset].max()), float(speed[subset].max()),
            )


def main(folder, mesh):
    historical = FIXTURE / ARCHIVED[mesh]
    mesh_path = MESH if mesh == "l1" else L2
    available = [historical] if folder is None else [historical, folder]
    if folder is not None:
        result = json.loads((folder / "EXECUTION.json").read_text(encoding="utf-8"))
        actual = result["endpoint"]
        label = "V08 smoothing count 4"
    else:
        actual = json.loads((historical / "EXECUTION.json").read_text(encoding="utf-8"))["endpoint"]
        label = "V07 smoothing count 2"
    titles = (["V07 smoothing count 2", label] if folder is not None else [label])
    radius = 1.0 / actual["expected_curvature_m_inv"]
    runs = [load_fields(source, mesh_path) for source in available]
    xy, polygons, alpha = runs[0][:3]
    for other in runs[1:]:
        assert np.array_equal(xy, other[0]) and np.array_equal(polygons, other[1])

    window = (xy[:, 0] >= -145e-6) & (xy[:, 0] <= -92e-6)
    mixed = [window & (run[2] > .01) & (run[2] < .99) for run in runs]
    kappa_scale = max(1.0, max(float((abs(run[5][mask]) * radius).max()) for run, mask in zip(runs, mixed)))
    velocity_scale = max(float(run[4][window].max()) for run in runs)
    pressure_low = min(float(run[3][window].min()) for run in runs)
    pressure_high = max(float(run[3][window].max()) for run in runs)
    fig, axes = plt.subplots(len(runs), 3, figsize=(13, 3.4 * len(runs)), squeeze=False, layout="constrained")
    y = np.linspace(-.5, .5, 200)
    analytic_curve = [(x * HEIGHT * 1e6, y * HEIGHT * 1e6) for x in profile(y)]
    for i, ((_, _, _, pressure, speed, curvature), name) in enumerate(zip(runs, titles, strict=True)):
        specifications = (
            (curvature * radius, mixed[i], "Signed curvature / reference", "coolwarm",
             SymLogNorm(linthresh=1., vmin=-kappa_scale, vmax=kappa_scale)),
            (pressure, window, "Gauge pressure (Pa)", "viridis", Normalize(pressure_low, pressure_high)),
            (speed, window, "Velocity magnitude (m/s)", "magma", Normalize(0., velocity_scale)),
        )
        for ax, (scalar, mask, title, cmap, norm) in zip(axes[i], specifications, strict=True):
            collection = PolyCollection(polygons[mask], array=scalar[mask], cmap=cmap, norm=norm,
                                        edgecolors="face", linewidths=.1)
            ax.add_collection(collection)
            for x_curve, y_curve in analytic_curve:
                ax.plot(x_curve, y_curve, color=".6", ls="--", lw=.7)
            ax.set(xlim=(-145, -92), ylim=(-10.5, 10.5), aspect="equal", title=title, xlabel="x (µm)")
            if ax is axes[i, 0]:
                ax.set_ylabel(f"{name}\ny (µm)")
            fig.colorbar(collection, ax=ax, shrink=.86)
    fig.suptitle(f"{len(alpha):,}-cell static vent fixture at 1.5 ns | native Fluent fields")
    destination = folder if folder is not None else Path(__file__).resolve().parent
    prefix = "FIELD_COMPARISON" if folder is not None else f"{mesh.upper()}_V07_BASELINE_FIELDS"
    with (destination / f"{prefix}.png").open("xb") as image:
        fig.savefig(image, format="png", dpi=180)
    plt.close(fig)
    with (destination / f"{prefix}.csv").open("x", encoding="utf-8", newline="") as table:
        writer = csv.writer(table)
        writer.writerow([
            "source", "arc", "region", "cells", "signed_curvature_below_zero_cells", "median_signed_curvature_m_inv",
            "absolute_curvature_relative_rms", "min_gauge_pressure_Pa", "max_gauge_pressure_Pa", "peak_speed_m_s",
        ])
        for run, name in zip(runs, titles, strict=True):
            for row in field_summary(run[0], *run[2:], radius):
                writer.writerow((name, *row))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mesh", choices=ARCHIVED)
    parser.add_argument("--candidate", type=Path)
    args = parser.parse_args()
    main(args.candidate, args.mesh)
