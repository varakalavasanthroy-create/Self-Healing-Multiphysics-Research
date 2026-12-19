"""Plot admitted MATLAB V04 evidence without launching a solver."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


HERE = Path(__file__).resolve().parent
OUT = HERE / "MATLAB_PLOTS"
RESULT = json.loads((HERE / "MATLAB_V04_RESULTS.json").read_text(encoding="utf-8"))
assert RESULT["regression_assertions"] == "PASS"
OUT.mkdir()
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

rows = RESULT["G01_native_geometry_cavity_checks"]
palette = ("#215d7a", "#ca7940")
fig, axes = plt.subplots(1, 2, figsize=(8.7, 3.7), layout="constrained")
for color, row in zip(palette, rows, strict=True):
    level = row["level"]
    ring = np.genfromtxt(HERE/f"MATLAB_G01_L{level}_INNER_SHELL.csv", delimiter=",", names=True)
    axes[0].plot(ring["centers"], ring["meanRadial"]*1e9,
                 color=color, linewidth=1.4, marker="o", markersize=3.3, label=f"L{level}")
    v = [row["native_pressure_Pa"], row["pressure_from_first_variation_Pa"],
         row["pressure_from_deformed_geometry_Pa"]]
    axes[1].plot(range(3), np.asarray(v)/1e3,
                 color=color, linewidth=1.4, marker="o", markersize=4, label=f"L{level}")
axes[0].set(xlim=(0,180), xlabel="Polar angle from +Y (degrees)",
            ylabel="Mean inner-surface radial displacement (nm)", title="G01 inner-surface motion")
axes[0].set_xticks([0, 45, 90, 135, 180])
axes[0].legend(frameon=False)
axes[1].set(xticks=range(3), xticklabels=("MAPDL", "Linear volume\nvariation", "Deformed volume\nquadrature"),
            ylabel="Sealed-core pressure increment (kPa)", title="Cavity pressure cross-check")
axes[1].legend(frameon=False)
fig.savefig(OUT/"G01_MODE_I_CAVITY_COMPARISON.png", dpi=190, facecolor="white")
plt.close(fig)

flow = np.genfromtxt(HERE/"MATLAB_A03_CONDITIONAL_SLIT.csv", delimiter=",", names=True)
mask = (flow["time_s"] < 31e-9)
fig, axes = plt.subplots(1,2,figsize=(8.8,3.65),layout="constrained")
axes[0].plot(flow["time_s"][mask]*1e9, flow["conditional_front_m"][mask]*1e9,
             color=palette[0], linewidth=1.8)
axes[0].axvline(15, linestyle="--", color="#555", linewidth=1)
axes[0].text(15.8, 9, "A03 last qualified time", color="#444")
axes[0].set(xlim=(0,30), xlabel="Time (ns)", ylabel="Conditional front position (nm)",
            title="Prewetted parallel-slit limit")
values = RESULT["A03_analytical_scales"]
axes[1].bar(["10 µm slit", "20 µm vent", "Static planar\ndrop"],
            [values["neck_capillary_pressure_Pa"], values["vent_capillary_pressure_Pa"],
             values["independent_planar_droplet_jump_Pa"]], color=[palette[0], palette[0], palette[1]])
axes[1].set(ylabel="Ideal pressure scale (Pa)", title="Separate capillary references")
fig.savefig(OUT/"A03_ANALYTICAL_CAPILLARY_REFERENCES.png", dpi=190, facecolor="white")
plt.close(fig)
