"""Plot the saved native sealed-slit comparison using the frozen volume scale."""

import csv
import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np


HERE = Path(__file__).resolve().parent
V02 = HERE.parent / "ACTUAL_CAPSULE_SHELL_FRACTURE/v02"
SOURCE = V02 / "retry_inward/NATIVE_CAVITY_PRESSURE_WORK_COMPARISON.csv"


def main():
    decision = json.loads((V02 / "NATIVE_SEALED_SLIT_DECISION.json").read_text(encoding="utf-8-sig"))
    record = next(item for item in decision["native_evidence"] if item["path"] == SOURCE.relative_to(V02).as_posix())
    assert record["sha256"] == hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    with SOURCE.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 40 and decision["status"] == "FAILED_FIXED_TOPOLOGY"

    def column(key):
        return np.array([float(row[key]) for row in rows])

    time = column("time")
    exact = column("reference_cavity_volume_m3")
    native = column("native_cavity_volume_m3")
    scale = np.max(np.abs(exact - exact[0]))
    residual = 100.0 * (native - exact) / scale
    assert np.isclose(np.max(np.abs(residual)) / 100.0, decision["metrics"]["delta_volume_relative_error_vs_exact_max_abs_delta"])
    fig, (pressure, work, volume) = plt.subplots(1, 3, figsize=(10.3, 3.65), layout="constrained", sharex=True)
    plt.rcParams["pdf.fonttype"] = 42
    obs = "#226884"
    ref = "#202830"
    pressure.plot(time, column("reference_gauge_pressure_Pa") / 1000, "--", color=ref, linewidth=1.4, label="Reference")
    pressure.plot(time, column("native_pressure_gauge_Pa") / 1000, "o", ms=2.9, color=obs, label="ANSYS")
    pressure.set_ylabel("Gauge pressure (kPa)")
    pressure.set_title("Pressure", loc="left")
    pressure.legend(frameon=False, fontsize=8)
    work.plot(time, column("reference_gauge_potential_J") * 1e15, "--", color=ref, linewidth=1.4)
    work.plot(time, column("integrated_native_reaction_work_J") * 1e15, "o", ms=2.9, color=obs)
    work.set_ylabel("Integrated gauge work (fJ)")
    work.set_title("Work", loc="left")
    volume.plot(time, residual, "o", ms=3, color=obs)
    volume.axhspan(-0.01, 0.01, facecolor="#e7ad55", label="Frozen ±0.01%")
    volume.axhline(0, lw=0.8, color="#8f601c")
    volume.set_ylim(-0.66, 0.66)
    volume.set_ylabel("Volume error / peak ΔV (%)")
    volume.set_title("Reported volume resolution", loc="left")
    volume.legend(frameon=False, fontsize=8, loc="upper right")
    for axis in (pressure, work, volume):
        axis.set_xlabel("Normalized load history")
        axis.grid(axis="y", alpha=0.2, color="#717e85")
        axis.spines[["top", "right"]].set_visible(False)
    fig.savefig(HERE / "figures/mechanics_sealed_slit.png", dpi=310)
    fig.savefig(HERE / "figures/mechanics_sealed_slit.pdf")
    print(f"Verified and plotted {len(rows)} native states from a pinned CSV")


if __name__ == "__main__":
    main()
