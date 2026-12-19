"""Build a measured stationary fracture comparison and a separate literature sensitivity."""
import csv
import json
from math import sqrt
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent


def main():
    data = json.loads((HERE/"G01_L1_NATIVE_AREA.json").read_text())
    front = json.loads((HERE/"G01_ALONG_FRONT_WINDOW_SUMMARY.json").read_text())
    source = HERE.parents[1]/"research/engineering/v20261106_01/PARAMETER_EVIDENCE_REGISTER.csv"
    with source.open(encoding="utf-8-sig",newline="") as stream:
        inputs = list(csv.reader(stream))
    toughness = next(row for row in inputs if "matrixKIc" in row)
    fracture_energy = next(row for row in inputs if "virginGIc" in row)
    assert "ASSUMED" in toughness and "ASSUMED" in fracture_energy
    assert "550000" in toughness
    conditional_Gc = 550000.**2 * (1-.35**2) / 3.4e9
    upper_G = front["all_L1_range_J_m2"][1]
    ratio = sqrt(conditional_Gc / upper_G)
    screening = {"kind": "UNCALIBRATED_NEAT_EPOXY_COMPARATOR",
                 "fixture_K_Ic_Pa_sqrt_m":550000,"fixture_plane_strain_G_Ic_J_m2":conditional_Gc,
                 "largest_archived_L1_weighted_G_J_m2":upper_G,
                 "G_over_fixture":upper_G/conditional_Gc,
                 "linear_elastic_displacement_scaling_factor":ratio,
                 "nominal_relative_displacement_if_same_elastic_scaling_holds_m":ratio*1e-8,
                 "restriction":("Hypothetical extrapolation. The source labels the fixture uncalibrated. "
                                 "The load estimate does not establish physical absence of growth or "
                                 "validate the much larger loading range.")}
    with (HERE/"G01_CONDITIONAL_INITIATION_SCREEN.json").open("x",encoding="utf8") as stream:
        json.dump(screening,stream,indent=2)
    fig, ax = plt.subplots(figsize=(8.6,4.4),layout="constrained")
    xs = [entry["advance_nm"] for entry in data["matches"]]
    for key,label,style in (
        ("native_stationary_window_G_J_m2","Native re-equilibrated L1", "o-"),
        ("reaction_half_work_G_J_m2","Native L1 reaction half-work","x--"),
        ("fixed_field_G_J_m2","L1 fixed displacement field","s:"),
    ):
        ax.plot(xs,[1000*entry[key] for entry in data["matches"]],style,label=label)
    ax.scatter([200],[1000*data["mesh_reference_L0_J_m2"]],marker="^",color="black",
               label="Native re-equilibrated L0")
    ax.set(xlabel="Symmetric advance amplitude (nm)",ylabel="Stationary energy release (mJ/m²)",
           title="G01 coupled Mode I · Center crack-front window",xticks=[100,200])
    ax.grid(alpha=.25)
    ax.legend(loc="best")
    fig.savefig(HERE/"G01_NATIVE_MESH_AMPLITUDE_COMPARISON.png",dpi=180)
    plt.close(fig)
    print(json.dumps(screening,indent=2))


if __name__=="__main__":
    main()
