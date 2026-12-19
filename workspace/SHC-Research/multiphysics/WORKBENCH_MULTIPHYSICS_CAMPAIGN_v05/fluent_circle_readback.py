"""Compare the native initialized-circle evidence without opening a solver."""
import argparse
import csv
import hashlib
import json
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from circle_cell_geometry import HERE, RADIUS

V04 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04")/"A03_STATIC_INTERFACE_02"
SOURCE = HERE/"A03_CIRCULAR_GEOMETRY_01"
REFERENCE = .032/RADIUS
ITERATION = re.compile(r"^\s*(\d+)\s+(\d+\.\d+e[+-]\d+)\s+(\d+\.\d+e[+-]\d+)\s+"
                       r"(\d+\.\d+e[+-]\d+)\s+\d+:\d+:\d+",re.M|re.I)


def metric_rows(folders):
    records = []
    for label,folder in folders:
        evidence = json.loads((folder/"EXECUTION.json").read_text())
        native = evidence["native"]
        tx = (folder/"native.trn").read_text(errors="replace")
        assert re.search(rf"!\s+{native['last_iteration']}\s+solution is converged",tx) or not native["passed"]
        assert tx.endswith("Done.\n") or "Writing results." in tx
        for name,pin in evidence.get("artifact_sha256",{}).items():
            with (folder/name).open("rb") as stream:
                assert hashlib.file_digest(stream,"sha256").hexdigest() == pin
        native_state = np.load(folder/"circle_step01.npz")
        radius = np.linalg.norm(native_state["xy_m"],axis=1)
        pressure,volume,alpha = (native_state[key] for key in ("pressure_Pa","volume_per_depth_m2","alpha"))
        pure_liq = (radius < .6*RADIUS) & (alpha > .99)
        pure_gas = (radius > 1.4*RADIUS) & (radius < 2*RADIUS) & (alpha < .01)
        jump = np.median(pressure[pure_liq])-np.median(pressure[pure_gas])
        err = abs(jump/REFERENCE-1)
        assert abs(jump-evidence["terminal"]["pressure_jump_Pa"]) < 1e-8
        c = native_state["phase2_SV_VOF_CURVATURE"]
        active = (.01 < alpha) & (alpha < .99)
        assert active.any()
        records.append({"case":label, "cells":len(radius), "pressure_jump_Pa":float(jump),
                        "reference_pressure_jump_Pa":REFERENCE,"relative_pressure_error":float(err),
                        "pressure_criterion_pass":bool(err <= .05), "continuity_residual":native["residuals"][0],
                        "native_convergence":native["passed"], "full_diagnostic_pass":evidence["diagnostic_passed"],
                        "peak_speed_m_s":evidence["terminal"]["peak_speed_m_s"],
                        "mean_abs_curvature_m_inv":float(abs(c[active]).mean()),
                        "median_abs_curvature_m_inv":float(np.median(abs(c[active]))),
                        "curvature_rms_relative_magnitude_error":float(np.linalg.norm(abs(c[active])*RADIUS-1)/np.sqrt(active.sum())),
                        "mixed_samples_for_curvature":int(active.sum()),
                        "liquid_area_m2":float(volume @ alpha)})
    return records


def pressure_region_sensitivity(folder):
    with np.load(folder/"circle_step01.npz") as native:
        r = np.linalg.norm(native["xy_m"],axis=1)/RADIUS
        p, alpha = (native[name] for name in ("pressure_Pa","alpha"))
    samples = []
    for inside, outer0, outer1 in ((.4,1.3,1.6),(.6,1.4,2.),(.8,1.6,2.4)):
        inner = (r<inside) & (alpha>.99)
        outer = (r>outer0) & (r<outer1) & (alpha<.01)
        assert inner.sum()>10 and outer.sum()>10
        pi, po = p[inner],p[outer]
        delta = float(np.median(pi)-np.median(po))
        samples.append({"liquid_max_radius_over_r":inside,"gas_radius_interval_over_r":[outer0,outer1],
                        "liquid_point_count":int(inner.sum()),"gas_point_count":int(outer.sum()),
                        "median_pressure_jump_Pa":delta,"relative_pressure_error":abs(delta/REFERENCE-1),
                        "liquid_p05_p95_Pa":np.percentile(pi,[5,95]).tolist(),
                        "gas_p05_p95_Pa":np.percentile(po,[5,95]).tolist()})
    return samples


def compare_initial(v04, native, angle_file):
    with np.load(v04/"circle_initial.npz") as old, np.load(native/"circle_initial.npz") as exact:
        assert np.array_equal(old["xy_m"],exact["xy_m"])
        assert np.array_equal(old["volume_per_depth_m2"],exact["volume_per_depth_m2"])
        area = old["volume_per_depth_m2"]
        old_liquid,exact_liquid = (float(state["alpha"] @ area) for state in (old,exact))
        report = {"v04_fluent_patch_fractional_cells":int(np.count_nonzero((old["alpha"]>0)&(old["alpha"]<1))),
                  "statically_initialized_new_fractional_cells":int(np.count_nonzero((exact["alpha"]>0)&(exact["alpha"]<1))),
                  "v04_discrete_area_relative_surplus":old_liquid/exact_liquid-1.,
                  "v04_vs_new_area_l1_difference_m2":float(abs(old["alpha"]-exact["alpha"]) @ area),
                  "v04_vs_new_area_l1_difference_relative_to_circle":float((abs(old["alpha"]-exact["alpha"]) @ area)/exact_liquid),
                  "v04_actual_liquid_area_m2":old_liquid,"geometric_liquid_area_m2":exact_liquid}
        fig,axes = plt.subplots(1,2,figsize=(9,4.5),layout="constrained")
        xy = exact["xy_m"]*1e6
        near = abs(np.linalg.norm(xy,axis=1)-30)<4.5
        norm = plt.Normalize(-.03,.03)
        m = axes[0].scatter(*xy[near].T,c=(old["alpha"]-exact["alpha"])[near],cmap="coolwarm",norm=norm,s=20)
        axes[0].set(title="Native V04 patch minus geometric liquid fraction",xlabel="x (µm)",ylabel="y (µm)",aspect="equal")
        fig.colorbar(m,ax=axes[0],label="Volume-fraction difference")
    for tag,branch in (("Uniform initial pressure","GEOMETRIC_UNIFORM_PRESSURE"),("Laplace initial jump","GEOMETRIC_PRESSURE_JUMP")):
        with np.load(SOURCE/branch/"circle_step01.npz") as state:
            sample = (state["alpha"]>.01)&(state["alpha"]<.99)
            center = state["xy_m"][sample]
            angles = np.rad2deg(np.arctan2(center[:,1],center[:,0]))
            c = abs(state["phase2_SV_VOF_CURVATURE"][sample])*RADIUS
            axes[1].scatter(angles,c,s=14,label=tag)
    axes[1].axhline(1.0,ls=":",c="k",label="Circle curvature")
    axes[1].set(title="Coarse-mesh curvature around the initialized circle",xlabel="Azimuth (degrees)",ylabel="|κ|R")
    axes[1].legend(fontsize=7)
    fig.savefig(angle_file,dpi=200)
    plt.close(fig)
    return report


def main(suffix):
    refined = [p for p in sorted(HERE.glob("A03_CIRCULAR_REFINED*/GEOMETRIC_PRESSURE_JUMP"))
               if (p/"EXECUTION.json").is_file()]
    level_set = [p for p in sorted(HERE.glob("A03_CIRCULAR_GEOMETRY_CLSVOF*/GEOMETRIC_PRESSURE_JUMP"))
                 if (p/"EXECUTION.json").is_file()]
    alternative = [p for p in sorted(HERE.glob("A03_CIRCULAR_GEOMETRY_MBFW*/GEOMETRIC_PRESSURE_JUMP"))
                   if (p/"EXECUTION.json").is_file()]
    uniform, pressure = [SOURCE/name for name in ("GEOMETRIC_UNIFORM_PRESSURE","GEOMETRIC_PRESSURE_JUMP")]
    folders = [("V04 native fractional patch",V04),("V05 exact geometry, uniform pressure",uniform),
               ("V05 exact geometry, Young–Laplace pressure",pressure)]
    folders.extend((f"Locally refined mesh, {p.parent.name}",p) for p in refined)
    folders.extend((f"Coarse coupled level-set model, {p.parent.name}",p) for p in level_set)
    folders.extend((f"Coarse modified pressure interpolation, {p.parent.name}",p) for p in alternative)
    rows = metric_rows(folders)
    eps = compare_initial(V04,pressure,HERE/f"FLUENT_CIRCLE_INITIAL_AND_CURVATURE{suffix}.png")
    with np.load(uniform/"circle_step01.npz") as left, np.load(pressure/"circle_step01.npz") as right:
        same = {name:bool(np.array_equal(left[name],right[name])) for name in
                ("alpha","phase2_SV_VOF_CURVATURE","net_mass_flux","liquid_net_flux")}
        pressure_difference = float(abs(left["pressure_Pa"]-right["pressure_Pa"]).max())
    report = {"interface_initialization_comparison":eps,"pressure_init_native_fields_identical":same,
              "uniform_vs_laplace_final_pressure_jump_difference_Pa":abs(rows[1]["pressure_jump_Pa"]-rows[2]["pressure_jump_Pa"]),
              "uniform_vs_laplace_max_native_pressure_difference_Pa":pressure_difference,
              "pressure_region_sensitivity":{label:pressure_region_sensitivity(folder) for label,folder in folders},
              "results":rows,"scope":"2D static interface diagnostic at 1.5 ns; separate from A03 transport"}
    with (HERE/f"FLUENT_CIRCLE_READBACK{suffix}.json").open("x",encoding="utf-8") as stream:
        json.dump(report,stream,indent=2,allow_nan=False)
    with (HERE/f"FLUENT_CIRCLE_READBACK{suffix}.csv").open("x",encoding="utf-8",newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=tuple(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(report,indent=2),flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suffix",default="")
    main(parser.parse_args().suffix)
