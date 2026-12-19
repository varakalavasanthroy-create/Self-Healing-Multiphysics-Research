"""Plot native G01 cohesive-opening extracts and the frozen onset scale."""

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent


def plot(output, refined, quadrature):
    coarse = json.loads((HERE / "G01_NATIVE_EXACT_OPENING_MARGIN.json").read_text())
    steps = coarse["states"]
    load = [row["support_separation_m"] * 1e9 for row in steps]
    maximum = [row["max_exact_face_opening_m"] * 1e12 for row in steps]
    bound = [row["original_Bernstein_upper_m"] * 1e12 for row in steps]
    threshold = coarse["frozen_virgin_opening_onset_m"] * 1e12
    figure, axis = plt.subplots(figsize=(7.4, 4.7), layout="constrained")
    axis.plot(load, maximum, "o-", linewidth=1.8, label="Original mesh, exact face maximum", color="#20527b")
    axis.plot(load, bound, "o--", linewidth=1.2, label="Original mesh, Bernstein upper bound", color="#5e9abe")
    if refined:
        data = json.loads(refined.read_text())
        axis.plot([row["support_separation_m"] * 1e9 for row in data["states"]],
                  [row["max_exact_face_opening_m"] * 1e12 for row in data["states"]],
                  "s-", linewidth=1.6, label="Matched refinement, exact face maximum", color="#6c4288")
    if quadrature:
        states = json.loads(quadrature.read_text())["states"]
        axis.plot([row["support_separation_m"] * 1e9 for row in states],
                  [row["deformed_midplane_normal_quadrature_maximum_m"] * 1e12 for row in states],
                  "^-.", linewidth=1.4, label="Matched refinement, integration-point maximum", color="#287c58")
    axis.axhline(threshold, linestyle=":", color="#a0414a", label=f"Conditional onset at {threshold:.2f} pm")
    axis.set(xlabel="Prescribed support separation (nm)", ylabel="Normal opening on the cohesive plane (pm)",
             title="G01 Mode I cohesive opening at saved native states", xticks=load)
    axis.set_ylim(bottom=-3)
    axis.grid(axis="y", linewidth=.6, alpha=.25)
    axis.legend(loc="upper center", bbox_to_anchor=(.5, -.14), ncols=2, fontsize=8.5, frameon=False)
    figure.savefig(output, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(figure)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "G01_SAVED_STATE_OPENING_MARGIN.png")
    parser.add_argument("--refined", type=Path)
    parser.add_argument("--quadrature", type=Path)
    args = parser.parse_args()
    assert not args.output.exists()
    plot(args.output, args.refined, args.quadrature)
