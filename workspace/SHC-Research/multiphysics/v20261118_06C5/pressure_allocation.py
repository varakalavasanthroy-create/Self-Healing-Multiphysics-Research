"""Quantify pressure identifiability and the contribution of boundary reaction allocation."""

import csv
import math

from common import HERE, csvout, load, save


def main():
    with (HERE / "NATIVE_MULTIPLIER_EQUATION_MAP.csv").open(newline="", encoding="utf-8") as stream:
        source = list(csv.DictReader(stream))
    ref = 3.4e9 * 0.65 / (1.35 * 0.30) * .001
    raw = load(HERE / "ORIGINAL_CONTACT_RAW_SAMPLES.json")
    groups = {}
    rows = []
    for r in source:
        name, key = r["classification"], r["lower_node"]
        a = float(r["basis_area_m2"])
        entries = raw[key]
        p = sum(v["pressure_Pa"] for v in entries) / len(entries)
        lower, upper, delta = None, None, None
        per_area_force = None
        gap_penalty_screen = None
        if name == "BOTH_NORMAL_DISPLACEMENTS_PRESCRIBED":
            lower = float(r["lower_native_RFy_N"]) - float(r["lower_bulk_y_N"])
            upper = float(r["upper_native_RFy_N"]) - float(r["upper_bulk_y_N"])
            delta = (lower - upper) / (2 * a)
            per_area_force = abs(lower + upper)
            gap_penalty_screen = max(abs(v["signed_pene_m"] * v["native_KN_slot"] * 1e6) for v in entries)
        rows.append({"lower_node": key, "upper_node": r["upper_node"], "classification": name,
                     "basis_area_m2": a, "native_pressure_Pa": p,
                     "native_mean_pressure_times_area_N": p * a, "conditional_affine_pressure_times_area_N": ref * a,
                     "solver_support_minus_bulk_lower_N": lower, "solver_support_minus_bulk_upper_N": upper,
                     "pressure_implied_by_solver_support_minus_bulk_Pa": delta,
                     "imbalance_of_two_inferred_force_sides_N": per_area_force,
                     "simple_KN_times_saved_PENE_diagnostic_Pa": gap_penalty_screen,
                     "scope": "Indirect from the saved support reaction allocation. The free equations do not determine this pressure." if delta is not None else r["pressure_allocation"]})
        group = groups.setdefault(name, dict(pairs=0, area=0., raw_repr_force=0., affine_face_force=0.))
        group["pairs"] += 1
        group["area"] += a
        group["raw_repr_force"] += p * a
        group["affine_face_force"] += ref * a
    errors = [abs(r["pressure_implied_by_solver_support_minus_bulk_Pa"] - r["native_pressure_Pa"])
              for r in rows if r["pressure_implied_by_solver_support_minus_bulk_Pa"] is not None]
    delta_load_on_fixed = [abs(r["conditional_affine_pressure_times_area_N"] - r["native_mean_pressure_times_area_N"])
                           for r in rows if r["classification"] == "BOTH_NORMAL_DISPLACEMENTS_PRESCRIBED"]
    data = {
        "groups": groups,
        "physical_face_area_m2": sum(g["area"] for g in groups.values()),
        "reference_affine_pressure_Pa": ref,
        "conditional_face_force_N": sum(g["affine_face_force"] for g in groups.values()),
        "unsmoothed_Q1_pressure_integral_N": sum(g["raw_repr_force"] for g in groups.values()),
        "solver_support_minus_bulk_inferred_max_abs_pressure_difference_Pa": max(errors),
        "max_opposing_reallocated_support_force_per_duplicate_N": max(delta_load_on_fixed),
        "norm_of_opposite_fixed_traction_shift_N": math.sqrt(2 * sum(v * v for v in delta_load_on_fixed)),
        "on_same_node_rows": "Equal/opposite force contributions cancel even when prescribed DOFs are retained.",
        "on_fixed_duplicate_rows": "Arbitrary pressure variations leave free equilibrium invariant and shift prescribed reactions by equal and opposite nodal terms. The native reactions identify the solver's own small allocation when the independent bulk field is subtracted.",
        "method": "Q1 nodal basis surface areas. Native CONTA174 pressures and reconstructed nodal force use identical paired normal directions. No raw pressure smoothing.",
    }
    csvout(HERE / "NATIVE_BOUNDARY_REACTION_ALLOCATION.csv", rows)
    save(HERE / "PRESSURE_ALLOCATION_QUANTITIES.json", data)
    print(data)


if __name__ == "__main__":
    main()
