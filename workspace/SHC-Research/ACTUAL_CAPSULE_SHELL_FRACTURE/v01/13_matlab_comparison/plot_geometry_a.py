"""Plot Geometry A surface stresses from the actual MATLAB MCP export."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    directory = parser.parse_args().directory
    source = directory / "GEOMETRY_A_MATLAB_ANGULAR_STRESSES.csv"
    output = directory / "GEOMETRY_A_MATLAB_ANGULAR_STRESSES.png"
    if output.exists():
        raise FileExistsError(output)
    series = defaultdict(list)
    with source.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            series[row["load_case"], row["surface"]].append(row)

    panels = {
        "virtual_Mode_I_uniform": ("Virtual Mode I incident tensor", "Angle from +z [°]"),
        "remote_3_MPa_uniaxial": ("Remote 3 MPa uniaxial tension", "Angle from +y [°]"),
    }
    components = {
        "max_principal_Pa": ("Maximum principal", "#1b2538"),
        "srr_Pa": ("Radial", "#005c91"),
        "stt_Pa": ("Meridional", "#a23128"),
        "spp_Pa": ("Hoop", "#678221"),
        "srt_Pa": ("Meridional shear", "#885392"),
    }
    styles = {"inner": "-", "outer": "--"}
    figure, axes = plt.subplots(2, 1, figsize=(8.0, 7.2), layout="constrained")
    for axis, (load_case, (title, angle_label)) in zip(axes, panels.items()):
        for surface, style in styles.items():
            rows = sorted(series[load_case, surface], key=lambda row: float(row["theta_deg"]))
            theta = [float(row["theta_deg"]) for row in rows]
            if len(theta) != 721 or theta[0] != 0 or theta[-1] != 180 or len(set(theta)) != len(theta):
                raise ValueError(f"Invalid MATLAB angular coverage for {load_case} {surface}")
            for field, (_, color) in components.items():
                axis.plot(theta, [float(row[field])/1e6 for row in rows], style, color=color, linewidth=1.3)
        axis.axhline(0, color="#555f68", linewidth=.6)
        axis.set(xlim=(0,180), xticks=list(range(0,181,30)), xlabel=angle_label, ylabel="PMMA stress [MPa]")
        axis.set_title(title, loc="left", fontsize=12)
        axis.grid(alpha=.2)

    component_handles = [
        Line2D([], [], color=color, label=label)
        for label, color in components.values()
    ]
    surface_handles = [Line2D([], [], color="#555f68", linestyle=style, label=surface.title())
                       for surface, style in styles.items()]
    figure.legend(handles=component_handles + surface_handles, loc="outside lower center", ncol=4, frameon=False)
    figure.suptitle("Geometry A — MATLAB intact elastic reference", x=.04, ha="left")
    figure.savefig(output, dpi=220)


if __name__ == "__main__":
    main()
