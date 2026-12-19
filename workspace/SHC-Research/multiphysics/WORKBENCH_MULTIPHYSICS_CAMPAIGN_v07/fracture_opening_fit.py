"""Compare near-tip displacement jump fits to the archived fracture windows."""

import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
V05 = HERE.parent / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05"
V04 = HERE.parent / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04"
V06 = HERE.parent / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v06"
SAMPLES = V05 / "G01_OPENING_ASYMPTOTE_SCREEN.csv"
WINDOWS = V05 / "G01_ALONG_FRONT_WINDOW_J.csv"
BASELINE = V04 / "MECH_NATIVE_POSTPROCESS_SOLID_NODES.json"
MATLAB = V06 / "MATLAB_V06_RESULTS.json"
E, NU = 3.4e9, 0.35
EPRIME = E / (1.0 - NU**2)
MU = E / (2.0 * (1.0 + NU))
BANDS = ((0.5, 5.0), (1.0, 5.0), (2.0, 5.0), (2.0, 4.0), (3.0, 5.0))
HALF_WIDTH = 25.


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def fit(r_m, jumps_m, regular):
    """Fit jump/sqrt(r) with a constant or an intercept plus a linear r term."""
    scaled = jumps_m / np.sqrt(r_m[:, None])
    columns = [np.ones(r_m.size)]
    if regular:
        columns.append(r_m / (5e-6))
    design = np.column_stack(columns)
    solution, _, rank, _ = np.linalg.lstsq(design, scaled, rcond=None)
    assert rank == design.shape[1]
    residual = np.linalg.norm((design @ solution - scaled)[:, 0]) / np.linalg.norm(scaled[:, 0])
    return solution[0], float(residual)


def energies(coefficients):
    """Map opening, sliding and antiplane leading jump to apparent modal G."""
    factors = np.pi * np.array([EPRIME / 32, EPRIME / 32, MU / 16])
    return np.asarray(coefficients)**2 * factors


def fit_self_test():
    r = np.array([2., 3., 4., 5.]) * 1e-6
    intercept = np.array([1.e-6, 1.e-7, 5.e-8])
    regular = np.array([-0.3e-6, 0.2e-7, 2.e-8])
    jump = np.sqrt(r[:, None]) * (intercept + (r[:, None] / 5e-6) * regular)
    fit_coefficients, residual = fit(r, jump, regular=True)
    np.testing.assert_allclose(fit_coefficients, intercept, rtol=1e-12)
    np.testing.assert_allclose(energies(7 * intercept), 49 * energies(intercept))
    assert residual < 1e-12


def collect():
    samples = defaultdict(list)
    for row in read_csv(SAMPLES):
        key = (int(row["mesh_level"]), float(row["z_um"]))
        samples[key].append(tuple(float(row[name]) for name in (
            "r_um", "opening_y_m", "slip_x_m", "slip_z_m")))
    assert len(samples) == 98
    result = []
    for (mesh, z), values in sorted(samples.items()):
        arr = np.array(sorted(values))
        assert arr.shape == (6, 4)
        for lo, hi in BANDS:
            rows = arr[(arr[:, 0] >= lo) & (arr[:, 0] <= hi)]
            for regular in (False, True):
                coefficients, residual = fit(rows[:, 0] * 1e-6, rows[:, 1:], regular)
                gi, gii, giii = energies(coefficients)
                result.append({
                    "mesh_level": mesh, "z_um": z, "r_min_um": lo, "r_max_um": hi,
                    "fit": "sqrt_r_and_r3over2" if regular else "sqrt_r",
                    "r_count": len(rows), "opening_fit_RMS_fraction": residual,
                    "leading_opening_coefficient_sqrt_m": float(coefficients[0]),
                    "apparent_GI_J_m2": float(gi), "apparent_GII_J_m2": float(gii),
                    "apparent_GIII_J_m2": float(giii), "apparent_total_G_J_m2": float(gi + gii + giii),
                    "apparent_nonopening_fraction": float((gii + giii) / (gi + gii + giii)),
                })
    return result


def summarize(rows):
    reference_window = next(
        row for row in read_csv(WINDOWS)
        if float(row["center_um"]) == 0.0
        and np.isclose(float(row["half_width_um"]), HALF_WIDTH)
        and np.isclose(float(row["radius_um"]), 5.25)
    )
    center_diagnostics = []
    for mesh in (0, 1):
        reference = float(reference_window[f"L{mesh}_J_J_m2"])
        for lo, hi in BANDS:
            for law in ("sqrt_r", "sqrt_r_and_r3over2"):
                group = [row for row in rows if row["mesh_level"] == mesh
                         and row["r_min_um"] == lo and row["r_max_um"] == hi
                         and row["fit"] == law and abs(row["z_um"]) <= HALF_WIDTH]
                assert len(group) == 11
                z = np.array([row["z_um"] for row in group])
                weight = np.clip(1.0 - (z / HALF_WIDTH)**2, 0.0, None)**3
                # Uniform z grid and zero endpoint weight imply trapezoidal quadrature.
                averages = {
                    col: float(np.average([row[col] for row in group], weights=weight))
                    for col in ("apparent_GI_J_m2", "apparent_GII_J_m2", "apparent_GIII_J_m2",
                                "apparent_total_G_J_m2", "opening_fit_RMS_fraction")
                }
                center_diagnostics.append({
                    "mesh_level": mesh, "r_min_um": lo, "r_max_um": hi, "fit": law,
                    "energy_derivative_central_J_m2": reference, **averages,
                    "signed_difference_fraction_of_energy_derivative": averages["apparent_total_G_J_m2"] / reference - 1.0,
                })
    return center_diagnostics


def core_pressure_screen():
    terminal = json.loads(BASELINE.read_text(encoding="utf-8"))["states"][-1]
    pressure10 = terminal["core_pressure_increment_Pa"]
    slope = pressure10 / 10.
    comparator = json.loads(MATLAB.read_text(encoding="utf-8"))
    critical = np.ravel(comparator["formal_relative_support_displacement_nm"])
    examples = (12., 15., 20., 30., 50.)
    return {
        "native_L0_pressure_increment_Pa_at_10_nm": pressure10,
        "frozen_response_slope_Pa_per_nm": slope,
        "hypothetical_initial_absolute_pressure_Pa": 101325.,
        "extrapolated_displacement_nm_at_zero_absolute_pressure": -101325. / slope,
        "illustrative_displacement_nm": examples,
        "linearized_pressure_increments_Pa": [slope * u for u in examples],
        "literature_comparator_screen_displacement_nm": [float(critical.min()), float(critical.max())],
        "corresponding_unqualified_pressure_increment_Pa": [float(slope * critical.min()), float(slope * critical.max())],
        "qualification_note": "Target initial pressure, vapor pressure, gas content and nucleation behavior are unqualified. The hypothetical zero absolute pressure is a warning benchmark. It does not determine cavitation or a valid tensile load threshold.",
    }


def main():
    fit_self_test()
    rows = collect()
    summary = {
        "status": "SCREEN_ONLY_POINTWISE_FRACTURE_UNQUALIFIED",
        "scope": "Saved unmodified G01 Mode I paired displacement jumps, 10 nm separation, archived L0 and L1.",
        "weights": "Approximate continuous axial virtual extension weight (1 - (z/H)^2)^3 with H = 25 um and samples spaced 5 um. The comparison derivative uses the V05 FE-integrated discrete weight.",
        "sources_sha256": {str(path.relative_to(HERE.parent)): hashlib.sha256(path.read_bytes()).hexdigest()
                           for path in (SAMPLES, WINDOWS, BASELINE, MATLAB)},
        "fit_rows": len(rows),
        "center_window_fit_comparison": summarize(rows),
        "conditional_core_pressure_screen": core_pressure_screen(),
    }
    with (HERE / "G01_OPENING_FIT_SENSITIVITY.csv").open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with (HERE / "G01_OPENING_FIT_SENSITIVITY.json").open("x", encoding="utf-8") as stream:
        json.dump(summary, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
