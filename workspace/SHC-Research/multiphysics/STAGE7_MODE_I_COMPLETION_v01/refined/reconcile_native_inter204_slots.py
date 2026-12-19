"""Match raw INTER204 RST slots to the archived corotational Gauss geometry."""

from hashlib import file_digest
from itertools import permutations
import json
from pathlib import Path

from ansys.mapdl import reader
import numpy as np


HERE = Path(__file__).resolve().parent
RAW_SLOT_TO_POINT = np.array([0, 1, 2, 2, 0, 1, 2, 2])


def sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def mapping(raw, expected_normal, expected_shear):
    normal = raw[:, :3, 0]
    shear = np.linalg.norm(raw[:, :3, 1:], axis=2)
    normal_error = abs(normal - expected_normal)
    shear_error = abs(shear - expected_shear)
    rms = {
        "".join(str(i+1) for i in order):
        float(np.sqrt(np.mean((normal[:, order] - expected_normal)**2)))
        for order in permutations(range(3))
    }
    assert np.array_equal(raw, raw[:, RAW_SLOT_TO_POINT])
    return {
        "raw_normal_maximum": float(normal.max()),
        "corotational_normal_maximum": float(expected_normal.max()),
        "positional_normal_error_absolute_maximum": float(normal_error.max()),
        "positional_normal_error_absolute_median": float(np.median(normal_error)),
        "raw_shear_magnitude_maximum": float(shear.max()),
        "corotational_shear_magnitude_maximum": float(expected_shear.max()),
        "positional_shear_magnitude_error_absolute_maximum": float(shear_error.max()),
        "positional_shear_magnitude_error_absolute_median": float(np.median(shear_error)),
        "normal_rms_error_by_candidate_slot_permutation": rms,
        "identity_has_smallest_normal_rms_error": min(rms,key=rms.get) == "123",
        "eight_slot_repeat_pattern_exact": True,
    }


def main():
    plan_path = HERE / "G01_COHESIVE_WORKBENCH_PLAN.json"
    report_path = HERE / "REFINED_NATIVE_READBACK.json"
    geometry_path = HERE / "REFINED_COHESIVE_QUADRATURE_DIAGNOSTICS.json"
    points_path = HERE / "REFINED_INTEGRATION_POINTS.csv"
    plan, report, geometry = map(read_json, (plan_path, report_path, geometry_path))
    native = next(row for row in report["sources"] if row["path"].lower().endswith(".rst"))
    rst = Path(native["path"])
    result_hash = sha(rst)
    assert result_hash == native["sha256"] == geometry["sources"][rst.as_posix()]
    assert rst.stat().st_size == native["bytes"]
    assert sha(report_path) == geometry["sources"][report_path.as_posix()]
    assert sha(plan_path) == geometry["sources"][plan_path.as_posix()]
    saved = reader.read_binary(rst)
    assert saved.nsets == len(report["states"]) == len(geometry["states"]) == 5
    facets = plan["cohesive_elements"]
    expected_ids = np.arange(plan["cohesive_first_element"], plan["cohesive_first_element"]+facets)
    points = np.genfromtxt(points_path, delimiter=",", names=True)
    assert len(points) == saved.nsets * facets * 3

    states = []
    for index, reference in enumerate(report["states"]):
        data = points[points["set"]==index+1].reshape(facets, 3)
        assert np.array_equal(data["element"], np.repeat(expected_ids[:,None],3,axis=1))
        assert np.array_equal(data["quadrature_point"], np.tile(np.arange(1,4),(facets,1)))
        obtained = {}
        reconciliation = {}
        for kind, normal_name, shear_name in (
            ("ENS", "virgin_normal_traction_Pa", "virgin_shear_traction_Pa"),
            ("EEL", "normal_opening_m", "shear_jump_m"),
        ):
            element_ids, values, _ = saved.element_solution_data(index,kind)
            assert np.array_equal(element_ids[-facets:], expected_ids)
            slots = np.stack([np.asarray(value).reshape(8,3) for value in values[-facets:]])
            assert np.isfinite(slots).all()
            reconciliation[kind] = mapping(slots, data[normal_name], data[shear_name])
            obtained[kind] = slots[:, :3]
        if index > 0:
            assert all(row["identity_has_smallest_normal_rms_error"] for row in reconciliation.values())
        # Raw traction/separation pairs are checked in their native local
        # coordinates. Current Gauss areas use the separately reconstructed
        # deformed midplane and the same documented three-point rule.
        energy = float(np.sum(.5*np.einsum("fqi,fqi->fq", obtained["ENS"], obtained["EEL"]) *
                              data["current_surface_weight_m2"]))
        total = reference["native_solid_energy_J"]+reference["reconstructed_cavity_energy_J"]+energy
        work_error = abs(reference["external_support_work_J"]-total)/total if index else None
        states.append({
            "saved_set": index+1,
            "support_separation_m": reference["support_separation_m"],
            "normal_opening_to_virgin_onset": reconciliation["EEL"]["raw_normal_maximum"] /
                                              geometry["virgin_opening_threshold_m"],
            "paired_raw_slot_cohesive_elastic_energy_J": energy,
            "paired_raw_slot_plus_solid_and_cavity_relative_work_energy_error": work_error,
            "native_reported_nonzero_damage_rows": reference["native_damage_nonzero_rows"],
            "ENS_Pa": reconciliation["ENS"],
            "EEL_m": reconciliation["EEL"],
        })
    limits = plan["frozen_comparison_checks"]
    output = {
        "scope": "Read-only saved-state reconciliation, conditional G01 law and refined triangular INTER204 archive.",
        "source_RST": {"path":rst.as_posix(),"bytes":rst.stat().st_size,"sha256":result_hash},
        "source_sha256": {path.name:sha(path) for path in (plan_path,report_path,geometry_path,points_path)},
        "positions": {
            "facet_count": facets,
            "geometric_points_per_facet": 3,
            "geometric_points_per_saved_state": 3*facets,
            "position_matches_for_both_record_types": len(states)*3*facets,
            "native_slots_in_1based_geometric_point_order": (RAW_SLOT_TO_POINT+1).tolist(),
            "geometric_barycentric_coordinates": geometry["quadrature_coordinates_barycentric"],
            "comparison": "Compare the first three raw slots directly in the same facet and same geometric point order. Also test all five alternate point permutations and check exact repeat slots. No sorting or back-interpolation.",
        },
        "virgin_opening_threshold_m": geometry["virgin_opening_threshold_m"],
        "all_saved_virgin_and_zero_damage": all(row["normal_opening_to_virgin_onset"]<1 and
                                                not row["native_reported_nonzero_damage_rows"] for row in states),
        "frozen_shear_limit_Pa": limits["maximum_shear_to_peak_normal_traction_fraction_for_Mode_I_interpretation"] *
                                  plan["law_C1_to_C5"][0],
        "frozen_maximum_relative_work_energy_error": limits["maximum_relative_work_energy_error"],
        "states": states,
        "limits": "The observed positional pattern applies to this source RST, element configuration and reader. Shear comparisons use magnitude without deriving a global in-plane basis. The work comparison combines raw local traction and separation with independently reconstructed current areas. Pointwise whole-face initiation, mesh or stiffness convergence, unsaved states and physical calibration require separate evidence.",
        "reference": [
            "https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_INTER204.html",
            "https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_thry/thy_el204.html",
        ],
    }
    with (HERE / "REFINED_RAW_INTER204_SLOT_RECONCILIATION.json").open("x", encoding="utf-8") as stream:
        json.dump(output,stream,indent=2,allow_nan=False)
        stream.write("\n")
    print(json.dumps(states[-1],indent=2))


if __name__ == "__main__":
    main()
