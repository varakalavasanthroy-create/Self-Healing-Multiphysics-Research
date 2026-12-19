"""Screen the conditional cavity floor and virgin-law onset without changing a native load."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

from stage7_workbench import HERE, V11, digest, read


def fit(displacement_m, pressure_gauge, response):
    scaled = np.column_stack((displacement_m / 50e-9, pressure_gauge / 50e3))
    coefficients, _, rank, singular_values = np.linalg.lstsq(scaled, response, rcond=None)
    assert rank == 2
    return coefficients / np.array([50e-9, 50e3]), float(singular_values[0] / singular_values[-1])


def compute(output, refined=None):
    exact_path = HERE / "G01_NATIVE_EXACT_OPENING_MARGIN.json"
    coarse_path = V11 / "G01_COHESIVE_NATIVE_READBACK.json"
    cavity_plan = V11.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10") / "FULL_NEWTON_RETRY/MECHANICAL_V10_PLAN.json"
    exacts, coarse, parameters = (read(path) for path in (exact_path, coarse_path, cavity_plan))
    original = coarse["states"]
    p0 = parameters["absolute_initial_pressure_Pa"]
    gas = parameters["conditional_initial_gas_volume_fraction"]
    bulk = parameters["retained_liquid_bulk_modulus_Pa"]
    v0 = parameters["native_nominal_total_volume_m3"]
    if refined:
        info = read(refined)
        states = info["states"]
        v0 = info["initial_quadratic_cavity_volume_m3_from_native_coordinates"]
        p = np.array([s["conditional_native_cavity_absolute_pressure_Pa"] for s in states])
        volumes = np.array([s["independent_quadratic_surface_volume_change_m3"] for s in states])
        peaks = np.array([s["max_exact_face_opening_m"] for s in states])
    else:
        p = np.array([s["conditional_native_absolute_pressure_Pa"] for s in original])
        volumes = np.array([s["displacement_reconstructed_volume_change_m3"] for s in original])
        peaks = np.array([s["max_exact_face_opening_m"] for s in exacts["states"]])
    load = np.array([s["support_separation_m"] for s in original])
    pressure = p[1:] - p0
    v0 = float(v0)
    onset_m = exacts["frozen_virgin_opening_onset_m"]
    p_floor = read(V11 / "G01_COHESIVE_WORKBENCH/G01_COHESIVE_WORKBENCH_PLAN.json")[
        "frozen_comparison_checks"]["positive_cavity_pressure_floor_Pa"]
    assert np.all(np.diff(load) > 0) and np.all(np.diff(p) < 0)

    def eos(s):
        return (1 - gas) * np.expm1(-(s - p0) / bulk) + gas * np.expm1(np.log(p0 / s))

    def load_at_pressure(s, coeff):
        return (eos(s) - coeff[1] * (s - p0)) / coeff[0]

    responses = np.column_stack((volumes[1:] / v0, peaks[1:]))
    # Hold out the 50 nm point to test the two-field response within the solved range.
    train_result = [fit(load[1:-1], pressure[:-1], responses[:-1, j]) for j in range(2)]
    volume_test, opening_test = (item[0] for item in train_result)
    p_test = brentq(lambda s: load_at_pressure(s, volume_test) - load[-1], 10e3, p0)
    opening_test_m = opening_test @ np.array([load[-1], p_test - p0])
    volume_all, opening_all = (fit(load[1:], pressure, responses[:, j])[0] for j in range(2))
    assert volume_all[0] > 0 and volume_all[1] > 0
    floor_load = load_at_pressure(p_floor, volume_all)

    def opening_at_pressure(s):
        return opening_all @ np.array([load_at_pressure(s, volume_all), s - p0])

    candidate_pressure = (brentq(lambda s: opening_at_pressure(s) - onset_m, p_floor, p0)
                          if opening_at_pressure(p_floor) >= onset_m else None)
    analysis = {
        "status": "CONDITIONAL_ELASTIC_SCREEN_ONLY",
        "mesh_status": "refined" if refined else "coarse",
        "sources": {path.as_posix(): digest(path) for path in (exact_path, coarse_path, cavity_plan, *([refined] if refined else []))},
        "cavity_reference_volume_m3": v0,
        "holdout_50nm_actual_pressure_Pa": float(p[-1]),
        "holdout_50nm_predicted_pressure_Pa": p_test,
        "holdout_50nm_pressure_error_Pa": float(p_test - p[-1]),
        "holdout_50nm_opening_relative_error": float(opening_test_m / peaks[-1] - 1),
        "normalized_fit_condition_number": train_result[0][1],
        "historical_pressure_floor_Pa": p_floor,
        "extrapolated_support_separation_at_floor_m": floor_load,
        "extrapolated_peak_opening_at_floor_m": float(opening_at_pressure(p_floor)),
        "extrapolated_virgin_onset_pressure_Pa": candidate_pressure,
        "extrapolated_virgin_onset_support_separation_m": (load_at_pressure(candidate_pressure, volume_all)
                                                         if candidate_pressure is not None else None),
        "next_native_load_approved": False,
        "scope": "A fitted intact linear structural response couples to the same conditional closed-cavity EOS. Cavity state, law, load, and onset outside the saved range are extrapolated. This does not qualify target propagation, actual cavitation, or a higher Workbench load.",
    }
    with output.open("x", encoding="utf8") as file:
        json.dump(analysis, file, indent=2, allow_nan=False)
        file.write("\n")
    print(json.dumps(analysis, indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--refined", type=Path)
    cli.add_argument("--output", type=Path, default=HERE / "G01_CONDITIONAL_VIRGIN_LAW_ENVELOPE.json")
    opts = cli.parse_args()
    compute(opts.output, opts.refined)
