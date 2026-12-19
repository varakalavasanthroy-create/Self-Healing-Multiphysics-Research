"""Compare saved probe solutions and parse terminal native continuity without a restart."""
import csv
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial import cKDTree

from fluent_interface_audit import HERE, V03, digest, load_inputs

sys.path.insert(0, str(V03))
from fluent_step_acceptance import ITERATION, terminal_step


def enriched(old, state):
    assert old["time_s"] == 15e-9 and state["time_s"] == 16.5e-9
    for key in ("xy_m", "volume_per_depth_m2"):
        assert np.array_equal(old[key], state[key])
    xy = state["xy_m"]
    volume = state["volume_per_depth_m2"]
    alpha = state["alpha"]
    dt = float(state["time_s"] - old["time_s"])
    mass_defect = volume * (state["density"] - old["density"]) / dt + state["net_mass_flux"]
    liquid_flux = float(state["liquid_net_flux"].sum())
    delta = float((alpha - old["alpha"]) @ volume)
    liquid_rel = (delta + dt*liquid_flux/state["constant_phase_densities"][1]) / (old["alpha"] @ volume)
    mixed = (alpha > 1e-8) & (alpha < 1 - 1e-8)
    nearby = cKDTree(xy[mixed]).query(xy)[0] < 2e-6
    absolute = abs(mass_defect)
    l1 = absolute.sum()
    sigma, _ = load_inputs()
    curvature = state["phase2_SV_VOF_CURVATURE"]
    assert np.array_equal(-curvature, state["phase1_SV_VOF_CURVATURE"])
    regions = {"crack_near_interface": nearby & (xy[:, 0] > 80e-6),
               "vent_near_interface": nearby & (xy[:, 0] < -80e-6)}
    region_data = {}
    for key, mask in regions.items():
        capillary_scale = sigma * abs(curvature[mask])
        region_data[key] = {
            "region_fraction_of_l1_mass_defect": float(absolute[mask].sum() / l1),
            "number_of_cells": int(mask.sum()),
            "max_abs_surface_tension_times_native_curvature_Pa": float(capillary_scale.max()),
            "near_interface_pressure_min_max_Pa": [float(state["pressure_Pa"][mask].min()),
                                                  float(state["pressure_Pa"][mask].max())],
        }
    return {"liquid_closure_relative": float(liquid_rel), "liquid_flux_kg_s_per_m": liquid_flux,
            "mixture_defect_L1_kg_s_per_m": float(l1), "mixture_defect_net_kg_s_per_m": float(mass_defect.sum()),
            "fraction_L1_within_2um_of_mixed_alpha": float(absolute[nearby].sum() / l1),
            "max_velocity_m_s": float(np.linalg.norm(state["velocity_m_s"], axis=1).max()),
            "regions": region_data}, mass_defect


def iterations(path):
    native = path.read_text(errors="replace")
    first = int(list(ITERATION.finditer(native))[0][1])
    data = {int(row[1]): float(row[2]) for row in ITERATION.finditer(native)}
    return native, [(key - first + 1, value) for key, value in data.items()]


def main():
    folders = [HERE / "A03_CSS_PROBE_01", HERE / "A03_ITERATION_PROBE_01"]
    data = []
    traces = []
    curves = []
    for folder in folders:
        old = dict(np.load(folder / "baseline.npz"))
        field = dict(np.load(folder / "step_11_failed.npz"))
        raw, trace = iterations(folder / "native.trn")
        data.append(enriched(old, field)[0])
        traces.append(trace)
        curves.append(field)
        data[-1]["native_terminal"] = terminal_step(raw, 16.5e-9)
        data[-1]["evidence_sha256"] = {
            name: digest(folder / name) for name in ("baseline.npz", "step_11_failed.npz",
                                                     "native.trn", "step_11_failed.cas.h5", "step_11_failed.dat.h5")}
    fields = ("alpha", "phase2_SV_VOF_CURVATURE", "pressure_Pa", "velocity_m_s", "net_mass_flux")
    identical = {name: np.array_equal(curves[0][name], curves[1][name]) for name in fields}
    record = {
        "last_qualified_time_s": 15e-9, "screen": 1e-5, "css": data[0], "baseline_more_iterations": data[1],
        "max_continuity_difference_for_shared_iterations": max(abs(a[1] - b[1])
                                                                for a, b in zip(*traces)),
        "bitwise_exported_field_agreement": identical,
        "capillary_scope": ("Surface tension times solver-stored curvature is a local pressure scale. "
                            "It does not reproduce the solver's discrete force or identify a spurious-current amplitude."),
        "solver_mcp": "PyFluent native settings API and GUI. MCP session_status was separately executed.",
    }
    (HERE / "A03_INTERFACE_CORRECTION.json").write_text(json.dumps(record, indent=2), encoding="utf8")
    with (HERE / "A03_NONLINEAR_TRACE.csv").open("x", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["method", "iteration_from_restart", "native_scaled_continuity"])
        for label, trace in zip(("CSS", "CSF"), traces):
            writer.writerows((label, index, value) for index, value in trace)
    fig, axis = plt.subplots(figsize=(8.6, 4.4), layout="constrained")
    for label, trace, style in zip(("CSF · 2400 iterations", "CSS · 400 iterations"),
                                   traces[::-1], ("-", "--")):
        i, residual = np.asarray(trace).T
        axis.plot(i, residual, style, label=label)
    axis.axhline(1e-5, color="black", lw=1, ls=":", label="Frozen acceptance threshold")
    axis.set(xlabel="Nonlinear iteration after the 15 ns checkpoint", ylabel="Native scaled continuity",
             title="A03 prescribed opening · Endpoint 16.5 ns", yscale="log")
    axis.set_ylim(8e-6, 4e-5)
    axis.legend()
    fig.savefig(HERE / "A03_NONLINEAR_CONVERGENCE.png", dpi=180)
    plt.close(fig)
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
