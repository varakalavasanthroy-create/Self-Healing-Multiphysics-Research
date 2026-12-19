"""Plot the archived original triangles and V11 mesh with identical viewport and units."""

import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import numpy as np

HERE = Path(__file__).resolve().parent
V07 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07")
sys.path.insert(0, str(V07))
from meniscus_geometry_v07 import MESH


def main():
    fixture = HERE / "WALL_ALIGNED_FIXTURE"
    reference = json.loads((fixture / "REPORT.json").read_text(encoding="utf8"))
    with np.load(MESH) as old:
        legacy = (old["points"] * 1e6, old["triangles"], old["centres"] * 1e6)
    with np.load(fixture / "MIXED_TOPOLOGY.npz") as new:
        candidate = (
            new["points"] * 1e6,
            [new["cell_nodes"][a:b] for a, b in zip(new["offsets"][:-1], new["offsets"][1:])],
            new["centres"] * 1e6,
        )
    fig, axes = plt.subplots(2, 1, figsize=(10, 5.7), sharex=True, sharey=True, layout="constrained")
    for (points, cells, centers), ax, label in zip(
        [legacy, candidate], axes, ["V07 reference mesh", "V11 candidate mesh"],
    ):
        visible = np.flatnonzero((centers[:, 0] >= -141) & (centers[:, 0] <= -94))
        polygons = [points[cells[i]] for i in visible]
        colors = ["#0a8f78" if len(polygon) == 4 else "#f1f5f8" for polygon in polygons]
        ax.add_collection(PolyCollection(polygons, facecolors=colors, edgecolors="#456379", linewidths=.35))
        for contact in reference["fields"]["fluid_wall_contact_x_m"]:
            ax.axvline(contact * 1e6, ls="--", lw=.8, color="#9b5024")
        ax.set(xlim=(-140, -95), ylim=(-10.4, 10.4), aspect="equal", ylabel="y (µm)", title=label)
    axes[-1].set_xlabel("x (µm)")
    fig.suptitle("Static meniscus mesh comparison · same wall and pressure-outlet geometry", fontsize=13)
    output = fixture / "WALL_ALIGNED_MESH_COMPARISON.png"
    with output.open("xb") as stream:
        fig.savefig(stream, format="png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
