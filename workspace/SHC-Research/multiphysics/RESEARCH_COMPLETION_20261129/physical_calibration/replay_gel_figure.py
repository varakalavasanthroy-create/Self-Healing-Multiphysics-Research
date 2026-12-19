"""Independently reduce the primary G2 DCPD rheometry plot, with scope retained."""

import csv
import json
from hashlib import sha256
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIGURE = HERE / "ao5c09864_0004.jpg"
DOI = "10.1021/acsomega.5c09864"
RAW_BUNDLE_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12756721/supplementaryFiles"
EXPERIMENT = "Fig. 4 comparison of crossover gel time in neat DCPD with dissolved second-generation Grubbs catalyst"
SOURCE_XML = ROOT / "research/literature/v20261107_01/rheokinetics.xml"
X_TICKS = [85.5, 161.5, 236.5, 312.5, 388.5, 464.5, 539.5, 615.5]
Y_TICKS = [386.5, 292.5, 197.5, 103.5, 8.5]
SEED_CENTRES = {
    0.04: [(281, 183), (315, 142), (386, 103), (500, 48)],
    0.12: [(281, 249), (315, 227), (386, 179), (461, 140)],
    0.20: [(350, 248), (386, 215), (423, 194), (461, 170)],
    0.30: [(386, 293), (423, 268), (461, 240), (500, 223)],
}
GAS_CONSTANT = 8.31446261815324
READING_ERROR_PX = 3.0


def locate_marker(raster, centre, loading):
    col, row = centre
    window = raster[row-8:row+9, col-8:col+9]
    r, g, b = np.moveaxis(window, -1, 0)
    if loading == 0.04:
        inclusion = window.max(axis=2) < 80
    elif loading == 0.12:
        inclusion = (r > 150) & (r - g > 90) & (r - b > 90)
    elif loading == 0.20:
        inclusion = (g > 150) & (g - r > 85) & (g - b > 85)
    else:
        inclusion = (b > 100) & (b - r > 80) & (b - g > 70)
    thick = inclusion.sum(axis=0) >= 5
    assert thick.sum() >= 3, (loading, centre, inclusion.sum())
    y, x = np.where(inclusion & thick)
    return float(col - 8 + np.mean(x)), float(row - 8 + np.mean(y))


def regression(x, y, group, common):
    levels = sorted(np.unique(group))
    offsets = (group[:, None] == levels).astype(float)
    slope_columns = x[:, None] if common else offsets * x[:, None]
    return np.column_stack((offsets, slope_columns)), np.linalg.lstsq(
        np.column_stack((offsets, slope_columns)), y, rcond=None
    )[0]


def leave_temperature_out(matrix, y, temperature):
    estimate = np.empty_like(y)
    for level in sorted(set(temperature)):
        test = temperature == level
        fit = np.linalg.lstsq(matrix[~test], y[~test], rcond=None)
        assert fit[2] == matrix.shape[1]
        estimate[test] = matrix[test] @ fit[0]
    return estimate


def rmse(actual, estimate):
    return float(np.sqrt(np.mean((actual - estimate) ** 2)))


def main():
    pixels = np.asarray(Image.open(FIGURE).convert("RGB"), dtype=int)
    assert pixels.shape == (487, 633, 3)
    assert DOI in SOURCE_XML.read_text(encoding="utf-8")
    x_map = np.polyfit(X_TICKS, 2.7 + np.arange(8) * 0.1, 1)
    y_map = np.polyfit(Y_TICKS, np.arange(-2, 7, 2), 1)
    assert max(abs(np.polyval(x_map, X_TICKS) - (2.7 + np.arange(8) * 0.1))) < 0.001
    assert max(abs(np.polyval(y_map, Y_TICKS) - np.arange(-2, 7, 2))) < 0.02
    observations = []
    for loading, seeds in SEED_CENTRES.items():
        for col, row in seeds:
            marker_x, marker_y = locate_marker(pixels, (col, row), loading)
            x = np.polyval(x_map, marker_x)
            ln_time = np.polyval(y_map, marker_y)
            inferred_c = 1000.0 / x - 273.15
            nominal_c = 5.0 * round(inferred_c / 5.0)
            assert abs(inferred_c - nominal_c) < 0.6, (loading, inferred_c, nominal_c)
            observations.append({"catalyst_wt_pct": loading, "marker_x_px": marker_x,
                                 "marker_y_px": marker_y, "x_1000_over_T_K": x,
                                 "inferred_temperature_C": inferred_c, "nearest_5C_used_for_grouped_holdouts": nominal_c,
                                 "digitized_ln_time_min": ln_time, "digitized_time_min": float(np.exp(ln_time))})
    x = np.array([rec["x_1000_over_T_K"] for rec in observations])
    y = np.array([rec["digitized_ln_time_min"] for rec in observations])
    group = np.array([rec["catalyst_wt_pct"] for rec in observations])
    temperature = np.array([rec["nearest_5C_used_for_grouped_holdouts"] for rec in observations])
    assert len(y) == 16
    common_matrix, common = regression(x, y, group, True)
    separate_matrix, separate = regression(x, y, group, False)
    common_withheld = leave_temperature_out(common_matrix, y, temperature)
    separate_withheld = leave_temperature_out(separate_matrix, y, temperature)
    # Assess graphic-reading effects alone with ±3 px independent perturbations.
    rng = np.random.default_rng(560984)
    draw_slopes = []
    for _ in range(2000):
        perturb_x = x + x_map[0] * rng.uniform(-READING_ERROR_PX, READING_ERROR_PX, len(x))
        perturb_y = y + y_map[0] * rng.uniform(-READING_ERROR_PX, READING_ERROR_PX, len(y))
        _, coefficient = regression(perturb_x, perturb_y, group, True)
        draw_slopes.append(float(coefficient[-1] * GAS_CONSTANT))
    low, high = np.quantile(draw_slopes, (0.025, 0.975))
    # An independently published point from the same article at a temperature
    # without a 0.04 wt% marker in Figure 4 is an internal consistency check.
    assert not np.any((group == 0.04) & (temperature == 55))
    expected_55 = float(np.exp(common[0] + common[-1] * 1000.0 / (273.15 + 55.0)))
    observed_55 = 19.7
    for idx, record in enumerate(observations):
        record["common_slope_predicted_time_min"] = float(np.exp(common_matrix[idx] @ common))
        record["common_slope_holdout_time_min"] = float(np.exp(common_withheld[idx]))
        record["separate_slope_holdout_time_min"] = float(np.exp(separate_withheld[idx]))

    log_plot, (axis, residual) = plt.subplots(1, 2, figsize=(9.0, 4.0), layout="constrained")
    palette = ["#254b70", "#ba522e", "#257360", "#6e639d"]
    for (i, (loading, style)) in enumerate(zip(sorted(SEED_CENTRES), palette)):
        keep = group == loading
        axis.errorbar(x[keep], y[keep], xerr=abs(READING_ERROR_PX*x_map[0]),
                      yerr=abs(READING_ERROR_PX*y_map[0]), color=style, fmt="o", capsize=2,
                      label=f"{loading:.2f} wt%")
        lat = np.linspace(x[keep].min(), x[keep].max(), 100)
        axis.plot(lat, common[i] + common[-1]*lat, linewidth=1.15, color=style)
        residual.scatter(temperature[keep], common_withheld[keep]-y[keep], color=style)
    axis.legend(frameon=False, fontsize=8)
    axis.set_xlabel("Inverse temperature (1000/K)")
    axis.set_ylabel("ln(gel time/min)")
    axis.set_title("A   Published point locations and common slope", loc="left", fontsize=10)
    residual.axhline(0, color="#73777a", lw=1)
    residual.set_xlabel("Excluded temperature (°C)")
    residual.set_ylabel("Predicted minus digitized ln(time/min)")
    residual.set_title("B   Leave-one-temperature-out residual", loc="left", fontsize=10)
    for ax in (axis, residual):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.16)
    log_plot.savefig(HERE / "G2_DCPD_GEL_TIME_REPLAY.png", dpi=240)
    plt.close(log_plot)
    with (HERE / "G2_DCPD_FIGURE4_DIGITIZED.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=observations[0])
        writer.writeheader()
        writer.writerows(observations)
    decision = {"scope": EXPERIMENT, "source_doi": DOI, "source_repository": RAW_BUNDLE_URL,
                "source_fig4_sha256": sha256(FIGURE.read_bytes()).hexdigest(),
                "source_bundle_sha256": sha256((HERE / "rheokinetics_figure_source.zip").read_bytes()).hexdigest(),
                "source_xml_sha256": sha256(SOURCE_XML.read_bytes()).hexdigest(),
                "evidence_class": "GRAPHICALLY_REDUCED_PUBLISHED_COMPARATOR",
                "target_epoxy_pmma_cure_gate": "BLOCKED_UNCALIBRATED_FORMULATION_AND_CURE",
                "digitized_observations": len(y), "nominal_temperatures_C_by_group": {
                    f"{k:.2f}": [float(t) for t in temperature[group == k]] for k in sorted(SEED_CENTRES)},
                "x_axis_ticks_pixels": X_TICKS, "y_axis_ticks_pixels": Y_TICKS,
                "fig4_shared_slope_kJ_mol": float(common[-1]*GAS_CONSTANT),
                "fig4_shared_slope_digitization_only_95pct_range_kJ_mol": [float(low), float(high)],
                "fig4_independent_slopes_kJ_mol": {f"{k:.2f}": float(separate[4+i]*GAS_CONSTANT)
                                                    for i, k in enumerate(sorted(SEED_CENTRES))},
                "published_narrative_E_kJ_mol": [79.3, 1.0],
                "fit_rmse_ln_time_min": {"shared_slope": rmse(y, common_matrix @ common),
                                          "independent_slopes": rmse(y, separate_matrix @ separate)},
                "heldout_temperature_rmse_ln_time_min": {"shared_slope": rmse(y, common_withheld),
                                                           "independent_slopes": rmse(y, separate_withheld)},
                "figure1_check_0p04wtpct_55C": {"observed_crossover_min": observed_55,
                    "figure4_shared_slope_prediction_min": expected_55,
                    "relative_error": (expected_55 - observed_55) / observed_55,
                    "note": "Same-study, different plotted temperature. Does not certify independent batch validation."},
                "uncertainty_limit": "Graphic-reading sensitivity only. No specimen-level variance, raw fit weights or target uncertainty."}
    (HERE / "G2_DCPD_GEL_TIME_REPLAY.json").write_text(json.dumps(decision, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(decision, indent=2))


if __name__ == "__main__":
    main()
