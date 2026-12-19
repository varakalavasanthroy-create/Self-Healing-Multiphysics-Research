"""Plot the saved V11 cohesive response and V10 matched fixed-crack reference."""

import csv
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import numpy as np

from read_g01_cohesive_native import HERE, INTER_ID, STAGE, V10


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def plot():
    case = read(HERE / "G01_COHESIVE_NATIVE_READBACK.json")
    comparator = read(V10 / "G01_PMMA_SHELL_SENSITIVITY.json")
    material = read(HERE / "MATLAB_V11_FRACTURE_SCREEN.json")["cohesive_law"]
    final = case["states"][-1]
    file = HERE / "G01_COHESIVE_NATIVE_QUADRATURE.csv"
    with file.open(encoding="utf8", newline="") as data:
        final_records = [row for row in csv.DictReader(data) if int(row["set"]) == final["set"]]
    assert [int(row["element"]) for row in final_records] == list(np.repeat(INTER_ID, 3))
    opening = np.array([float(row["du_y_m"]) for row in final_records]).reshape(-1, 3)
    traction = np.array([float(row["reconstructed_normal_traction_Pa"]) for row in final_records]).reshape(-1, 3)
    topo = np.loadtxt(HERE / "G01_COHESIVE_FACETS.csv", delimiter=",", skiprows=1)
    with np.load(STAGE / "meshes/L0/mesh.npz") as source:
        corners = source["xyz"][topo[:, 4:7].astype(int)-1]
    assert np.array_equal(np.rint(topo[:, 0]).astype(int), INTER_ID)
    chart = corners[:, :, [2, 0]]*1e6
    chart[:, :, 1] += 96.
    fig = plt.figure(figsize=(11, 9), layout="constrained")
    gs = fig.add_gridspec(4, 2, height_ratios=[1.75, 1.75, 1, 1])
    for row, label, values, cmap in (
            (0, "Mean normal separation (pm)", opening.mean(axis=1)*1e12, "cividis"),
            (1, "Mean normal traction (MPa)", traction.mean(axis=1)*1e-6, "viridis")):
        ax = fig.add_subplot(gs[row, :])
        facets = PolyCollection(chart, array=values, cmap=cmap, linewidths=.25, edgecolor="#dae2e7")
        ax.add_collection(facets)
        ax.set(xlim=(-158, 158), ylim=(-.05, 3.28), xlabel="Along crack front z (µm)", ylabel="Advance (µm)")
        ax.set_title(label)
        ax.axhline(0, color="0.2", lw=.6)
        fig.colorbar(facets, ax=ax, pad=.01, aspect=28)
    ax = fig.add_subplot(gs[2:, 0])
    x = np.array([state["support_separation_m"] for state in case["states"]])*1e9
    pressure = "conditional_native_absolute_pressure_Pa"
    ax.plot(x, [state[pressure]/1000 for state in comparator["states"]], linestyle="--", color="#6b7682",
            marker="x", label="V10 fixed crack")
    ax.plot(x, [state[pressure]/1000 for state in case["states"]], marker="o", label="V11 cohesive plane", color="#007d70")
    ax.axhline(30, color="#9a4d28", linestyle=":", label="30 kPa screening floor")
    ax.set(xlabel="Support separation (nm)", ylabel="Conditional absolute pressure (kPa)", title="Cavity response")
    ax.grid(alpha=.25)
    ax.legend(fontsize=8)
    ax = fig.add_subplot(gs[2:, 1])
    ax.plot(x, [state["maximum_gauss_normal_traction_Pa_reconstructed"]/1e6 for state in case["states"]],
            marker="o", color="#007d70", label="Reconstructed Gauss peak")
    native = [state["native_RST_max_element_nodal_normal_traction_Pa"] for state in case["states"]]
    if any(value is not None for value in native):
        ax.plot(x, [value/1e6 if value is not None else np.nan for value in native],
                linestyle="--", marker="x", color="#333d65", label="Native RST nodal peak")
    ax.axhline(material["sigma_n_Pa"]/1e6, color="#9a4d28", linestyle=":", label="Conditional law peak")
    ax.set(xlabel="Support separation (nm)", ylabel="Normal traction (MPa)", title="Matrix-plane traction")
    ax.grid(alpha=.25)
    ax.legend(fontsize=8)
    fig.suptitle(f"G01 Mode I cohesive-plane verification  ·  {x[-1]:.0f} nm terminal support separation\n"
                 "Triangle colours reconstructed from native displacement. V11 retained the original PMMA shell and cavity.")
    with (HERE / "G01_COHESIVE_NATIVE_CONTOURS.png").open("xb") as stream:
        fig.savefig(stream, format="png", dpi=185)
    plt.close(fig)


if __name__ == "__main__":
    plot()
