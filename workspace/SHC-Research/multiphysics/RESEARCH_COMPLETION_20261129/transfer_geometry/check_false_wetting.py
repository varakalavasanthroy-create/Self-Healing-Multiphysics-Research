"""Quantify the error from adding a disconnected crack to the G01 fluid volume."""

import csv
import json
import math

from scipy.optimize import brentq

from reconstruct_open_crack import HERE, MULTIPHYSICS, NATIVE, REPLAY, digest, read


def main():
    plan_file = MULTIPHYSICS / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10/FULL_NEWTON_RETRY/MECHANICAL_V10_PLAN.json"
    archived_fluid = NATIVE / "v09_hydro_readback.csv"
    archived_geometry = HERE / "G01_V11_EXTERNAL_CRACK_GEOMETRIC_VOLUME.csv"
    historical = read(REPLAY)
    assert digest(archived_fluid) == historical["hashes_verified"][archived_fluid.name]
    plan = read(plan_file)
    with archived_fluid.open(encoding="utf-8", newline="") as source:
        fluid = list(csv.DictReader(source))
    with archived_geometry.open(encoding="utf-8", newline="") as source:
        crack = list(csv.DictReader(source))
    p0, bulk, gas = (plan[key] for key in ("absolute_initial_pressure_Pa", "retained_liquid_bulk_modulus_Pa",
                                         "conditional_initial_gas_volume_fraction"))
    minimum = plan["predeclared_acceptance"]["actual_positive_pressure_screen_min_Pa"]
    tolerance = plan["predeclared_acceptance"]["eos_pressure_from_native_geometry_max_difference_Pa"]
    initial = float(fluid[0]["original_volume_m3"])

    def pressure(change):
        def balance(value):
            return initial * ((1. - gas) * math.expm1(-(value-p0)/bulk) + gas * (p0/value-1.)) - change
        return brentq(balance, 100., 150000., xtol=1e-9)

    rows = []
    for h, c in zip(fluid, crack, strict=True):
        assert int(float(h["set"])) == int(c["native_set"])
        cavity_change = float(h["current_volume_m3"]) - initial
        exterior = float(c["swept_signed_volume_m3"])
        native = p0 + float(h["hdsp_Pa"])
        recovered = pressure(cavity_change)
        if abs(native - recovered) > tolerance:
            raise ValueError("Existing EOS comparison tolerance exceeded")
        invalid = pressure(cavity_change + exterior)
        rows.append({"support_separation_nm": float(c["applied_separation_nm"]), "native_cavity_only_absolute_Pa": native,
                     "recovered_cavity_only_absolute_Pa": recovered, "cavity_only_absolute_error_Pa": abs(native-recovered),
                     "invalid_crack_volume_added_absolute_Pa": invalid, "invalid_volume_effect_Pa": invalid-recovered,
                     "capacity_to_native_cavity_increment_ratio": exterior/cavity_change if cavity_change else None,
                     "historic_pressure_screen_Pa": minimum, "invalid_counterfactual_below_historic_pressure_screen": invalid < minimum})
    with (HERE / "DISCONNECTED_VOLUME_NEGATIVE_CONTROL.csv").open("x", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    outcome = {"status": "VERIFIED_NEGATIVE_CONTROL_NEITHER_WETTING_NOR_PRESSURE_PREDICTION",
               "observed_topology": "Cavity and external Mode I crack remain disconnected",
               "application": "Adding disconnected crack volume to the conditional on-axis EOS is an intentionally invalid handoff.",
               "terminal": rows[-1], "source_sha256": {file.name: digest(file) for file in (plan_file, archived_fluid, archived_geometry)}}
    with (HERE / "DISCONNECTED_VOLUME_NEGATIVE_CONTROL.json").open("x", encoding="utf-8") as output:
        json.dump(outcome, output, indent=2)
    print(json.dumps(rows[-1], indent=2))


if __name__ == "__main__":
    main()
