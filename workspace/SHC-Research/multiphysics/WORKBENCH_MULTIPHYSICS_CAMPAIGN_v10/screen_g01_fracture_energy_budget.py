"""Bound the conditional finite crack area at the saved G01 displacement."""

import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASELINE = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09")


def read(path):
    with path.open(encoding="utf-8-sig") as stream:
        return json.load(stream)


def source_record(path):
    with path.open("rb") as stream:
        return {
            "path": path.relative_to(HERE.parent).as_posix(),
            "sha256": hashlib.file_digest(stream, "sha256").hexdigest(),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE / "G01_CONDITIONAL_FRACTURE_ENERGY_BUDGET.json")
    args = parser.parse_args()
    sources = [
        BASELINE / "MECHANICAL_V09_READBACK.json",
        HERE / "MATERIAL_DATA/G01_PMMA_MATERIAL_MODEL.json",
        HERE / "G01_PMMA_INTERFACE_V10.json",
    ]
    static, material, interface = map(read, sources)
    state = static["states"][-1]
    models = material["available_checks_for_same_model"]
    thickness = material["target"]["capsule_thickness_m"]
    bound = state["solid_elastic_energy_J"] + state["reconstructed_core_potential_J"]
    assert state["support_separation_m"] == 50e-9 or abs(state["support_separation_m"] / 50e-9 - 1) < 1e-12
    assert state["relative_work_energy_error"] < 1e-3
    assert state["gap_certificate"]["continuum_guarded_nonnegative"]
    energies = {
        "matrix_low_comparator": models["mode_I_neat_epoxy_comparator_G_plane_strain_J_m2"][0],
        "PMMA_bulk_plane_strain_comparator": models["PMMA_bulk_comparator_GIc_plane_strain_J_m2"],
        "PMMA_bulk_plane_stress_comparator": models["PMMA_bulk_comparator_GIc_plane_stress_J_m2"],
        "PMMA_epoxy_interface_mode_I_coupon_comparator": models["epoxy_PMMA_interface_coupon_G1c_J_m2"],
    }
    rows = [
        {"comparison": key, "conditional_cost_J_m2": cost,
         "max_projected_crack_area_if_all_energy_released_m2": bound / cost}
        for key, cost in energies.items()
    ]
    # Illustrative dimensional limits for specific projected crack geometries.
    rows[0]["max_front_width_for_6um_rectangular_ligament_path_m"] = bound / energies["matrix_low_comparator"] / 6e-6
    for row in rows[1:3]:
        row["max_trace_length_for_straight_through_shell_crack_m"] = (
            row["max_projected_crack_area_if_all_energy_released_m2"] / thickness
        )
    results = {
        "case": "G01_C01_M1",
        "last_saved_stationary_support_separation_m": state["support_separation_m"],
        "native_solid_elastic_energy_J": state["solid_elastic_energy_J"],
        "reconstructed_core_potential_J": state["reconstructed_core_potential_J"],
        "sum_stored_mechanical_energy_J": bound,
        "native_L0_bonded_area_m2": interface["meshes"][0]["total_bonded_area_m2"],
        "screen": rows,
        "role": "Independent conservative work budget. Under fixed supports, no dead-load work, and a conservative intact-model reference, an event cannot release more than all stored solid plus cavity mechanical energy. Division by a uniform candidate fracture cost gives an upper bound, not a released or measured area.",
        "limitations": "No initiation decision, target toughness or connected path follows. Smaller defects may be possible, the cost data describe dissimilar coupon conditions, and pressurization, preload or unmodelled external work could change the budget. No mixed-mode cohesive law is inferred.",
        "sources": [source_record(path) for path in sources],
    }
    with args.out.open("x", encoding="utf-8") as stream:
        json.dump(results, stream, indent=2)
        stream.write("\n")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
