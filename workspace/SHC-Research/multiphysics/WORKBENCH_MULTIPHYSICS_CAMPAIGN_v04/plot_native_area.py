"""Plot the saved stationary energy estimates and the local support study."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
ref = json.loads((HERE / "G01_NATIVE_AREA_CROSSCHECK.json").read_text())
j = json.loads((HERE / "G01_LOCAL_DOMAIN_J.json").read_text())["z0_25um_profiles"]
virtual = np.genfromtxt(HERE / "G01_VIRTUAL_CRACK_AREA.csv", delimiter=",", names=True)
f, axes = plt.subplots(1, 2, figsize=(11.5, 4.4), layout="constrained")
for level, symbol in ((0, "o"), (1, "s")):
    row = sorted([x for x in j if x["mesh_level"] == level], key=lambda x: x["radial_support_um"])
    axes[0].plot([r["radial_support_um"] for r in row], [1000*r["J_order7_J_m2"] for r in row],
                 marker=symbol, label=f"L{level} domain estimate")
    values = virtual[virtual["mesh_level"] == level]
    axes[1].plot(values["advance_amplitude_m"]*1e6, values["negative_energy_derivative_J_m2"]*1000,
                 marker=symbol, label=f"L{level} fixed displacement field")
axes[1].scatter([.2], [1000*ref["re_equilibrated_native_G_J_m2"]], marker="D", color="black",
                zorder=3, label="L0 native equilibria")
axes[0].set(xlabel="Epoxy integration radius (µm)", ylabel="Window-averaged J (mJ/m²)", title="Domain sensitivity")
axes[1].set(xlabel="Magnitude of symmetric crack advance (µm)", ylabel="Stationary derivative (mJ/m²)",
            title="Independent crack-area perturbation")
for axis in axes:
    axis.grid(alpha=.24)
    axis.legend(loc="best", fontsize=9)
f.suptitle("G01 Mode I · Center crack-front window · Numerical diagnostics")
f.savefig(HERE / "G01_STATIONARY_FRACTURE_DIAGNOSTICS.png", dpi=180)
