"""Build the V06 scientific register, workbook inputs and engineering figures from receipts."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import SymLogNorm
import numpy as np

HERE = Path(__file__).resolve().parent
V05 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, value):
    with path.open("x", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)


def flux_rows(folder):
    evidence = read(folder/"PHASE_FLUX_EVIDENCE.json")
    for phase, balance in evidence["phase_balances"]["phases"].items():
        b = evidence["boundary_flux"]["gas_vent"][phase]
        checks = balance["quadrature"]["trapezoid"]
        yield [f"Vent integrated {phase} flux", folder.name, b["trapezoid_net_kg_m"], "kg/m", "", "Endpoint quadrature"]
        yield [f"Global {phase} closure", folder.name, checks["global_net_kg_m"], "kg/m", "", "Endpoint quadrature"]
        yield [f"Vent-band {phase} cellwise L1", folder.name, checks["vent_band_L1_kg_m"], "kg/m", "", "Endpoint quadrature"]


def plot_energy(mat, result):
    fig, ax = plt.subplots(figsize=(7.0,4.4), layout="constrained")
    d = np.linspace(0, 10, 101)
    ax.plot(d, result["V04_G_10nm_J_m2"]*(d/10)**2*1e3, lw=1.5, color="#3a5363",
            label="Quadratic curve anchored to V04 L0")
    ax.scatter(mat["separation_nm"], 1e3*np.array(mat["G_J_m2"]), marker="s", s=62,
               color="#0b7a69", label="V06 L0 native pair", zorder=4)
    ax.scatter(10, mat["baseline_L1_10nm_window_G_J_m2"]*1e3, s=65, color="#ae4e27",
               label="V05 L1 admitted stationary window", zorder=4)
    ax.scatter(10, mat["L0_10nm_G_J_m2"]*1e3, s=45, edgecolors="#3a5363",
               facecolors="white", label="V04 L0 native anchor", zorder=3)
    ax.set(xlabel="Prescribed relative support displacement (nm)",
           ylabel="Window-averaged energy release (mJ/m²)", xlim=(-.1,10.5),
           title="G01 Mode I stationary crack-energy check")
    ax.grid(axis="y", alpha=.25)
    ax.legend(loc="upper left", frameon=False)
    fig.savefig(HERE/"G01_STATIONARY_ENERGY_SCALING.png", dpi=175)
    plt.close(fig)


def plot_flux(folders):
    if not folders:
        return
    colors = []
    samples = []
    for folder in folders:
        with np.load(folder/"LOCAL_PHASE_BALANCE.npz") as values:
            xy = values["xy_m"]*1e6
            field = values["liquid_trapezoid_kg_m"]
        with np.load(folder/"BASELINE_FIELDS.npz") as values:
            alpha = values["alpha"]
        mixed = (alpha > 1e-8) & (alpha < 1-1e-8) & (xy[:, 0] < -80)
        anchor = np.mean(xy[mixed], axis=0)
        view = (abs(xy[:, 0]-anchor[0]) < 10) & (abs(xy[:, 1]-anchor[1]) < 16)
        samples.append((xy[view], field[view], xy[mixed], folder))
        colors.append(float(abs(field[view]).max()))
    vmax = max(colors)
    fig, axes = plt.subplots(1,len(samples), figsize=(4.8*len(samples)+.7,4.6), squeeze=False,
                             layout="constrained", sharex=True, sharey=True)
    for ax, (xy, field, interface, folder) in zip(axes[0], samples):
        image = ax.scatter(*xy.T, c=field, s=19, cmap="coolwarm",
                           norm=SymLogNorm(linthresh=vmax*.025, vmin=-vmax,vmax=vmax))
        ax.scatter(*interface.T, facecolors="none", edgecolors="#161616", s=17, linewidth=.55,
                   label="Partially filled cells at 15 ns")
        ax.set_aspect("equal", adjustable="box")
        title = "Implicit VOF with Compressive" if "IMPLICIT" in folder.name else "Explicit VOF every iteration"
        ax.set(title=title, xlabel="x (µm)", ylabel="y (µm)")
        ax.legend(frameon=True, loc="upper right", fontsize=7)
    fig.colorbar(image, ax=axes.ravel().tolist(), label="Liquid mass imbalance per cell (kg/m)")
    fig.suptitle("A03 vent at 16.5 ns · endpoint flux quadrature")
    fig.savefig(HERE/"A03_VENT_LIQUID_PHASE_BALANCE.png", dpi=175)
    plt.close(fig)


def main():
    historical = read(V05/"SCIENTIFIC_ADMISSION_STATUS.json")
    status = dict(historical)
    mode = read(HERE/"MODE_I_NUMERICAL_ADMISSION.json")
    native = read(HERE/"G01_V06_SCALING.json")
    mat = read(HERE/"MATLAB_V06_RESULTS.json")
    full_v06_cfd = sorted(p for p in HERE.glob("A03_VOF_*") if p.is_dir())
    completed = [p for p in full_v06_cfd if (p/"PHASE_FLUX_EVIDENCE.json").is_file()]
    cfd = [{"evidence": p.joinpath("EXECUTION.json").relative_to(HERE).as_posix(),
            **read(p/"EXECUTION.json")} for p in completed]
    current = {"status": "CONTINUATION_REJECTED",
               "qualified_time_s": max(x["last_qualified_time_s"] for x in cfd),
               "frozen_continuity": 1e-5, "qualified_predecessor_s": 15e-9, "trials": cfd,
               "exact_internal_time_integrated_flux": "UNEXPORTED",
               "mesh_or_timestep_convergence": "BLOCKED_PENDING_ADMITTED_CONTINUATION"}
    if current["qualified_time_s"] > 15e-9:
        current["status"] = "ONE_DIAGNOSTIC_ENDPOINT_ADMITTED"
    status.update(Gate_6A_revised="GENERAL_METHODOLOGY_NOT_APPROVED",
                  G01_opening_application_6D=mode["opening_only_stationary_method"],
                  G01_Mode_I_local_fracture={**historical["G01_Mode_I_local_fracture"],
                      "scope": mode["method_scope"], "admission_record": "MODE_I_NUMERICAL_ADMISSION.json",
                      "scientific_dependencies": ["Target fracture calibration and qualified local driving quantities for Stage 7"]},
                  G01_stage_7_propagation="BLOCKED_TARGET_MATERIAL_AND_POINTWISE_FRACTURE",
                  independent_A03=current, experimental_validation="NONE")
    status["G01_reduced_load_scaling"] = {"status":native["coarse_stationary_diagnostic"],
                                         "evidence":"G01_V06_SCALING.json",
                                         "extends_10nm_methodology_approval": False}
    with (HERE/"UPDATED_240_CASE_REGISTRY.csv").open(encoding="utf-8-sig", newline="") as stream:
        registry = list(csv.reader(stream))
    assert len(registry) == 241 and len(set(x[0] for x in registry[1:])) == 240
    assert status["counts"]["candidates"] == 240 and status["counts"]["production_CFD_admitted"] == 0
    write(HERE/"SCIENTIFIC_ADMISSION_STATUS.json",status)
    workbook = read(V05/"WORKBOOK_INPUT.json")
    workbook["stages"][1][3:] = ["V06 MATLAB MCP verifies the native energy partition and tests a conditional epoxy fracture comparator.",
                                  "MATLAB_V06_RESULTS.json"]
    workbook["stages"][2][3:] = ["V06 reuses the intact G01 model with its sealed 1.5 GPa liquid cavity.",
                                  "G01_V06_SCALING.json"]
    workbook["stages"][6][2:] = [mode["opening_only_stationary_method"],
                                  "User approval covers the stationary 10 nm opening-only calculation. Original Gate 6A remains rejected.",
                                  "MODE_I_NUMERICAL_ADMISSION.json"]
    workbook["stages"][7][3:] = ["Matched target epoxy fracture resistance and pointwise numerical indicators are unresolved.",
                                  "EPOXY_FRACTURE_PROPERTY_EVIDENCE.csv"]
    workbook["stages"][10][3:] = [f"Prescribed-opening A03. Latest qualified time {current['qualified_time_s']*1e9:.3g} ns.",
                                   "SCIENTIFIC_ADMISSION_STATUS.json"]
    workbook["stages"][11][3:] = ["Native endpoint phase flux and independent time quadrature. No rupture-driven flow.",
                                   cfd[0]["evidence"]]
    workbook["registry"] = registry
    for row in native["results"]:
        d = row["support_separation_nm"]
        workbook["metrics"].append([f"G01 L0 window G at {d:g} nm", "V06 Workbench native paired equilibria",
                     row["native_G_J_m2"], "J/m²", row["quadratic_G_J_m2"], "Verified in scope"])
        workbook["metrics"].append([f"G01 L0 cavity contribution at {d:g} nm", "V06 MATLAB MCP independent partition",
                     mat["cavity_G_J_m2"][mat["separation_nm"].index(d)], "J/m²", "", "Numerical contribution"])
    for folder, data in zip(completed, cfd):
        workbook["metrics"].append(["A03 continuity at 16.5 ns", folder.name, data["native"]["residuals"][0],
                                    "dimensionless", 1e-5, "Pass" if data["passed"] else "Fail"])
        workbook["metrics"].extend(flux_rows(folder))
    write(HERE/"WORKBOOK_INPUT.json",workbook)
    plot_energy(mat,native)
    plot_flux(completed)
    print(f"Built 14 stage rows, {len(workbook['metrics'])-1} metrics and {len(registry)-1} unchanged candidate rows.")


if __name__ == "__main__":
    main()
