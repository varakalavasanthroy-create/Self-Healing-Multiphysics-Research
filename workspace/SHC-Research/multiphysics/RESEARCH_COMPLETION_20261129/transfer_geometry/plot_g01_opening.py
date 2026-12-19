"""Plot the external crack geometry reconstructed from saved V11 nodal data."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np


HERE = Path(__file__).resolve().parent


def main():
    with (HERE / "G01_V11_EXTERNAL_CRACK_GEOMETRIC_VOLUME.csv").open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))[1:]

    def values(key):
        return np.array([float(row[key]) for row in rows])

    load = values("applied_separation_nm")
    measured = values("swept_signed_volume_m3")
    plane = values("reference_plane_opening_integral_m3")
    fig, (vol, err) = plt.subplots(1, 2, figsize=(9.1, 3.6), layout="constrained")
    vol.plot(load, measured * 1e15, "o-", color="#27657d", lw=1.8)
    vol.set_ylabel("External crack geometric volume (pL)")
    vol.set_title("Capped deformed face pair volume", loc="left")
    err.plot(load, 100. * (plane / measured - 1.), "o-", color="#925b26", lw=1.8)
    err.set_ylabel("Reference-plane integral bias (%)")
    err.set_title("Geometric correction", loc="left")
    for axis in (vol, err):
        axis.set_xlabel("Support separation (nm)")
        axis.set_xticks(load)
        axis.grid(axis="y", alpha=0.25)
        axis.spines[["top", "right"]].set_visible(False)
    fig.savefig(HERE / "G01_V11_EXTERNAL_CRACK_GEOMETRIC_VOLUME.png", dpi=275)
    plt.close(fig)


if __name__ == "__main__":
    main()
