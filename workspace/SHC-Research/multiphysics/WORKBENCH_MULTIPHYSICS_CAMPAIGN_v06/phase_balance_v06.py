"""Time quadrature of native endpoint fluxes. All quantities are per unit depth."""
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
V05 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05")


def write_json(path, value):
    with path.open("x", encoding="utf-8") as f:
        json.dump(value, f, indent=2, allow_nan=False, default=lambda x: x.item())


def balance(previous, current, parent=None):
    t0, t1 = float(previous["time_s"]), float(current["time_s"])
    dt = t1 - t0
    assert dt > 0
    area = current["volume_per_depth_m2"]
    assert np.array_equal(previous["volume_per_depth_m2"], area)
    assert np.array_equal(previous["xy_m"], current["xy_m"])
    density = current["constant_phase_densities"]
    assert np.array_equal(previous["constant_phase_densities"], density)
    xy = current["xy_m"]
    interface = np.zeros(len(area), dtype=bool)
    for field in (previous, current):
        alpha = field["alpha"]
        interface |= (alpha > 1e-8) & (alpha < 1-1e-8) & (xy[:, 0] < 0.0)
    if interface.any():
        near = cKDTree(xy[interface]).query(xy)[0] <= 2e-6
    else:
        near = np.zeros(len(area), dtype=bool)
    phases = {}
    residual_arrays = {}
    for name, rho, f_key in (("liquid", density[1], "liquid_net_flux"),
                             ("gas", density[0], "gas_net_flux")):
        old_vf, new_vf = previous["alpha"], current["alpha"]
        if name == "gas":
            old_vf, new_vf = 1-old_vf, 1-new_vf
        m0, m1 = area * old_vf * rho, area * new_vf * rho
        delta = area * (new_vf-old_vf) * rho
        old_rate, new_rate = previous[f_key], current[f_key]
        residuals = {"left": delta + dt*old_rate, "right": delta + dt*new_rate,
                     "trapezoid": delta + .5*dt*(old_rate+new_rate)}
        record = {"inventory_start_kg_m": float(m0.sum()), "inventory_end_kg_m": float(m1.sum()),
                  "inventory_change_kg_m": float(delta.sum()), "endpoint_flux_variation_L1_kg_m":
                  float((dt*abs(new_rate-old_rate)).sum()), "quadrature": {}}
        for rule, residual in residuals.items():
            residual_arrays[name+"_"+rule+"_kg_m"] = residual
            record["quadrature"][rule] = {
                "global_net_kg_m": float(residual.sum()), "global_L1_kg_m": float(abs(residual).sum()),
                "vent_band_L1_kg_m": float(abs(residual[near]).sum()),
                "global_net_relative_to_initial_inventory": float(residual.sum()/m0.sum())}
            if parent is not None:
                parent_terms = np.bincount(parent, weights=residual)
                record["quadrature"][rule]["parent_aggregated_global_L1_kg_m"] = float(abs(parent_terms).sum())
                parent_vent = np.unique(parent[near])
                record["quadrature"][rule]["parent_aggregated_vent_L1_kg_m"] = float(
                    abs(parent_terms[parent_vent]).sum())
        phases[name] = record
    return {"start_s": t0, "end_s": t1, "vent_band_cells": int(near.sum()),
            "phases": phases}, residual_arrays


def refined_diagnostic():
    folder = V05 / "A03_CONTINUATION_VENT_REFINEMENT_03"
    with np.load(folder/"refined_start_15ns.npz") as start, np.load(folder/"step_11_failed.npz") as end:
        previous, current = dict(start), dict(end)
    assert float(previous["time_s"]) == 15e-9 and abs(float(current["time_s"])-16.5e-9) < 1e-15
    parent = previous["parent"]
    for field in (previous,current):
        field["gas_net_flux"] = field["net_mass_flux"]-field["liquid_net_flux"]
    result, arrays = balance(previous,current,parent)
    result["gas_flux_origin"] = "Native mixture field minus native liquid field, both previously native face-registered."
    result["scope"] = "Postprocessing of V05 rejected refined-mesh endpoint. Two-snapshot integration, not VOF internal transport."
    write_json(HERE/"V05_REFINED_PHASE_BALANCE_READBACK.json",result)
    np.savez_compressed(HERE/"V05_REFINED_PHASE_RESIDUALS.npz", parent=parent, xy_m=current["xy_m"], **arrays)
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    refined_diagnostic()
