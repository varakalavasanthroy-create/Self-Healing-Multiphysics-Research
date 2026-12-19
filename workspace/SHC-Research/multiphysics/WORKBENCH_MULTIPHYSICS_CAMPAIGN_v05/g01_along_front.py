"""Map weighted-open-crack driving force over the interior of G01's actual front."""
import csv
import json

from g01_local_diagnostics import (
    BASE, CASE, HERE, RADII, STAGE, Trace, discrete_area_derivative, front_segments,
)
import matplotlib.pyplot as plt
import numpy as np


def available_profiles(trace):
    profiles = []
    for center in 1e-6 * np.arange(-130, 131, 10):
        for half in (12.5e-6, 25e-6):
            exclusion = min(center - half - trace.zlo, trace.zhi - center - half)
            if exclusion < 2*RADII.max():
                continue
            profiles.extend((r, center, half) for r in RADII)
    return tuple(profiles)


def evaluate(level, name):
    trace = Trace(BASE/name,level)
    with np.load(STAGE / "meshes" / f"L{level}" / "mesh.npz") as data:
        c = data["tet"] - 1
        epoxy = data["material"] == 1
    front, lengths = front_segments(trace)
    profiles = available_profiles(trace)
    # Limit memory call by call without changing the supported profile set.
    values, weights = [], []
    for begin in range(0,len(profiles),20):
        gf, _, lq = discrete_area_derivative(
            trace.xyz,trace.front_x,c,trace.base_u,epoxy,front,lengths,profiles[begin:begin+20])
        values.extend(gf)
        weights.extend(lq)
    return profiles, np.array(values), np.array(weights), (trace.zlo, trace.zhi)


def main():
    profiles, coarse, left_weight, bounds = evaluate(0,CASE[0])
    fine_profiles, fine, right_weight, fine_bounds = evaluate(1,CASE[1])
    assert profiles == fine_profiles
    assert np.allclose(bounds,fine_bounds,rtol=0,atol=1e-16)
    rows = []
    for i,(radius, center, half) in enumerate(profiles):
        rows.append(dict(center_um=center*1e6, half_width_um=half*1e6,radius_um=radius*1e6,
                         exclusion_um=min(center-half-bounds[0],bounds[1]-center-half)*1e6,
                         L0_J_J_m2=float(coarse[i]), L1_J_J_m2=float(fine[i]),
                         L0_L1_fraction_of_L1=float(abs(coarse[i]/fine[i]-1)),
                         L0_effective_front_weight_length_um=float(left_weight[i]*1e6),
                         L1_effective_front_weight_length_um=float(right_weight[i]*1e6)))
    group = sorted(set((r["center_um"],r["half_width_um"]) for r in rows))
    diagnostics = []
    for group_key in group:
        radial = [r for r in rows if group_key==(r["center_um"],r["half_width_um"])]
        assert len(radial)==len(RADII)
        low = [r["L0_J_J_m2"] for r in radial]
        high = [r["L1_J_J_m2"] for r in radial]
        diagnostics.append({"center_um":group_key[0],"half_width_um":group_key[1],
                            "L0_radial_spread_fraction":(max(low)-min(low))/low[-1],
                            "L1_radial_spread_fraction":(max(high)-min(high))/high[-1],
                            "max_refinement_change_fraction":max(r["L0_L1_fraction_of_L1"] for r in radial)})
    reference_radius = float(RADII.max()*1e6)
    best = [r for r in rows if r["radius_um"]==reference_radius]
    secondary_width = [r for r in best if np.isclose(r["half_width_um"],12.5)]
    primary_width = [r for r in best if np.isclose(r["half_width_um"],25)]
    short = {r["center_um"]:r["L1_J_J_m2"] for r in secondary_width}
    width_sensitivity = [abs(short[r["center_um"]]/r["L1_J_J_m2"]-1) for r in primary_width]
    detail = {
        "front_native_endpoints_um":list(map(lambda x:float(x)*1e6,bounds)),
        "scope":"Local front-window averages for the intact G01 capsule in the archived Mode I solution. Weight is normalized by integrated linear front advance, with the physical crack area measured once.",
        "window_count_per_mesh":len(rows),
        "configured_minimum_outer_axial_clearance_um":2*reference_radius,
        "minimum_actual_outer_axial_clearance_um":min(r["exclusion_um"] for r in rows),
        "primary_window_center_range_um":[primary_width[0]["center_um"],primary_width[-1]["center_um"]],
        "secondary_window_center_range_um":[secondary_width[0]["center_um"],secondary_width[-1]["center_um"]],
        "primary_L1_range_J_m2":[min(r["L1_J_J_m2"] for r in primary_width),
                                max(r["L1_J_J_m2"] for r in primary_width)],
        "all_L1_range_J_m2":list(map(float,(fine.min(),fine.max()))),
        "max_refinement_change_fraction":float(max(r["L0_L1_fraction_of_L1"] for r in rows)),
        "max_refinement_change_fraction_primary_R5p25":max(r["L0_L1_fraction_of_L1"] for r in primary_width),
        "max_L0_radial_spread_fraction":max(r["L0_radial_spread_fraction"] for r in diagnostics),
        "max_L1_radial_spread_fraction":max(r["L1_radial_spread_fraction"] for r in diagnostics),
        "max_L1_window_width_sensitivity_fraction_at_R5p25":max(width_sensitivity),
        "quantification":"Differences report finite-element mesh and support sensitivity. No asymptotic error order or uncertainty interval is inferred from two levels. Endpoint physics sits outside this comparison.",
    }
    with (HERE/"G01_ALONG_FRONT_WINDOW_J.csv").open("x",newline="",encoding="utf8") as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with (HERE/"G01_ALONG_FRONT_WINDOW_SENSITIVITY.csv").open("x",newline="",encoding="utf8") as f:
        writer = csv.DictWriter(f,fieldnames=list(diagnostics[0]))
        writer.writeheader()
        writer.writerows(diagnostics)
    with (HERE/"G01_ALONG_FRONT_WINDOW_SUMMARY.json").open("x",encoding="utf8") as f:
        f.write(json.dumps(detail,indent=2)+"\n")
    figure, axs = plt.subplots(2,1,figsize=(10,7),sharex=True,layout="constrained")
    for key, label, marker in (("L0_J_J_m2","L0 · 25 µm half-width","o"),
                               ("L1_J_J_m2","L1 · 25 µm half-width","s")):
        axs[0].plot([r["center_um"] for r in primary_width],[1e3*r[key] for r in primary_width],
                    marker=marker,markersize=3,label=label)
    axs[0].plot([r["center_um"] for r in secondary_width],[1e3*r["L1_J_J_m2"] for r in secondary_width],
                linestyle=":",label="L1 · 12.5 µm half-width")
    axs[0].set_ylabel("Window-average J (mJ/m²)")
    axs[0].set_title("G01 Mode I · Epoxy-only discrete configurational derivative · R = 5.25 µm")
    axs[0].legend()
    for h, style in ((25,"-"),(12.5,":")):
        selected = [r for r in diagnostics if np.isclose(r["half_width_um"],h)]
        axs[1].plot([r["center_um"] for r in selected],[100*r["L1_radial_spread_fraction"] for r in selected],
                    linestyle=style,label=f"L1 radial sensitivity · H = {h:g} µm")
    axs[1].plot([r["center_um"] for r in primary_width],
                [100*r["L0_L1_fraction_of_L1"] for r in primary_width],label="L0 to L1 · R = 5.25 µm, H = 25 µm")
    axs[1].legend()
    axs[1].set_xlabel("Axial center z (µm)")
    axs[1].set_ylabel("Relative difference (%)")
    for a in axs:
        a.grid(alpha=.25)
    figure.savefig(HERE/"G01_ALONG_FRONT_WINDOW_J.png",dpi=180)
    print(json.dumps(detail,indent=2))


if __name__ == "__main__":
    main()
