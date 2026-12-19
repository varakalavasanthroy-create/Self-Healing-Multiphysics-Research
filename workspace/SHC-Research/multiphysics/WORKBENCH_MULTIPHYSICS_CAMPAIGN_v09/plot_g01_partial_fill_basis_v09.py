"""Plot archived-basis nonlinear G01 validation quantities and conditional scope."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
evidence = HERE / "G01_PARTIAL_FILL_BASIS_RESPONSE.csv"
with evidence.open(newline="", encoding="utf8") as stream:
    rows = list(csv.DictReader(stream))

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
fig, panels = plt.subplots(2, 2, figsize=(9.6, 6.1), layout="constrained")
colors = ("#416278", "#b56238", "#1b806c")
styles = ("o-", "s--", "D-.")
for index, (style, color) in enumerate(zip(styles, colors)):
    data = [row for row in rows if int(row["level"]) == index]
    def col(key):
        return np.array([float(row[key]) for row in data])

    separation = col("separation_m") * 1e9
    for ax, key, factor, label in zip(panels.flat,
        ("pressure_absolute_Pa", "maximum_common_projected_signed_gap_m",
         "shell_max_element_mean_stress_principal_Pa", "central_window_G_J_m2"),
        (1e-3, 1e9, 1e-6, 1.),
        ("Absolute pressure (kPa)", "Projected opening (nm)",
         "Peak element-mean shell stress (MPa)", "Central-window energy (J/m²)")):
        ax.plot(separation, factor*col(key), style, color=color, label=f"L{index}",
                markersize=4.5, linewidth=1.2)
        ax.set(xlabel="Support separation (nm)", ylabel=label)
        ax.grid(alpha=.22)
panels[0,0].legend(frameon=False, ncol=3)
fig.suptitle("G01 stationary partial-fill sensitivity using archived ANSYS response fields\n"
             "100 ppm initial gas volume, 101.325 kPa initial absolute pressure, isothermal gas",fontsize=12)
with (HERE / "G01_PARTIAL_FILL_BASIS_DIAGNOSTICS.png").open("xb") as f:
    fig.savefig(f, format="png", dpi=220)
plt.close(fig)