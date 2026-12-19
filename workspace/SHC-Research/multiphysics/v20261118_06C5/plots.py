"""Render the 45-pair original cylinder map and native flat contact cycle."""

import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from common import HERE, csvout


def rows(name):
    with (HERE / name).open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def main():
    folder = HERE / "FIGURES"
    folder.mkdir(exist_ok=False)
    r = rows("NATIVE_MULTIPLIER_EQUATION_MAP.csv")
    classes = [
        ("ACTIVE", "Active multiplier (21)", "o", "#0b5786"),
        ("BOTH_NORMAL_DISPLACEMENTS_PRESCRIBED", "Both normal DOFs prescribed (19)", "s", "#d9741e"),
        ("SAME_NODE_ZERO_JUMP", "Shared crack front (5)", "x", "#222222"),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.1), width_ratios=[1, 1], layout="constrained")
    for cls, label, marker, color in classes:
        selected = [v for v in r if v["classification"] == cls]
        x = [float(v["x_m"]) * 1000 for v in selected]
        z = [float(v["z_m"]) * 1000 for v in selected]
        native = np.array([float(v["native_pressure_max_Pa"]) for v in selected])
        axes[0].scatter(x, z, marker=marker, color=color, label=label, s=38)
        axes[1].scatter(x, z, marker=marker, color=color, s=38, label=f"{native.min():.7g} to {native.max():.7g} Pa")
        for v, xx, zz in zip(selected, x, z):
            if cls != "ACTIVE":
                axes[0].annotate(v["lower_node"], (xx, zz), xytext=(-9, 6), textcoords="offset points", fontsize=6)
    for ax in axes:
        ax.set(xlabel="Crack-plane x (mm)", ylabel="Front coordinate z (mm)", aspect="equal")
        ax.grid(alpha=.17)
        ax.legend(loc="lower center", bbox_to_anchor=(.5, -.34), frameon=False, fontsize=8)
    axes[0].set_title("Native equation membership")
    axes[1].set_title("Unsmoothed saved pressure ranges")
    fig.suptitle("Original cylinder at the final result set")
    fig.savefig(folder / "ORIGINAL_CYLINDER_45_INTERFACE_PAIRS.png", dpi=180)
    plt.close(fig)

    baseline = rows("FLAT_CYCLE_NATIVE_TIME_SERIES.csv")
    corrected = rows("FLAT_CYCLE_TNOP24_NATIVE_TIME_SERIES.csv")
    fig, ax = plt.subplots(2, 1, figsize=(8.5, 5.8), sharex=True, layout="constrained")
    for data, case, color in [(baseline, "Default TNOP", "#a34826"), (corrected, "TNOP = 1 Pa", "#176794")]:
        t = [float(r["time"]) for r in data]
        ax[0].plot(t, [float(r["native_target_RFy_N"]) for r in data], label=case, color=color)
        ax[1].plot(t, [float(r["geometric_min_gap_m"]) * 1e6 for r in data], label=case, color=color)
    for a in ax:
        a.grid(alpha=.24)
        a.axhline(0, color="#555555", linewidth=.7, alpha=.55)
    ax[0].set_ylabel("Target normal reaction (N)")
    ax[0].legend(frameon=False)
    ax[1].set_ylabel("Minimum geometric gap (µm)")
    ax[1].set_xlabel("Ramp parameter (native TIME)")
    fig.suptitle("Flat contact through compression, sliding and unloading")
    fig.savefig(folder / "FLAT_CYCLE_NORMAL_FORCE_AND_GAP.png", dpi=180)
    plt.close(fig)
    csvout(HERE / "FIGURE_INDEX.csv", [
        {"figure": "FIGURES/ORIGINAL_CYLINDER_45_INTERFACE_PAIRS.png", "input": "NATIVE_MULTIPLIER_EQUATION_MAP.csv",
         "scope": "All 45 candidates. Duplicate, prescribed, and shared pair classes."},
        {"figure": "FIGURES/FLAT_CYCLE_NORMAL_FORCE_AND_GAP.png", "input": "FLAT_CYCLE*_NATIVE_TIME_SERIES.csv",
         "scope": "Native POST1 and restored deformed gap. Display does not qualify general pressure stability."},
    ])


if __name__ == "__main__":
    main()
