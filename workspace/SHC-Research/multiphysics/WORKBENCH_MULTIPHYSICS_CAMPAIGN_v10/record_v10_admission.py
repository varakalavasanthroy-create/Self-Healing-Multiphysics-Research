"""Record the single epoxy–PMMA project's admissions from verified native inputs."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
V09 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09")


def read(path):
    with path.open(encoding="utf-8-sig") as stream:
        return json.load(stream)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-successful-retry", action="store_true",
                        help="Admit no new loaded fields after a documented unsuccessful retry.")
    args = parser.parse_args()
    registry = HERE / "UPDATED_240_CASE_REGISTRY.csv"
    for prior in (registry.name, "MODE_I_NUMERICAL_ADMISSION.json"):
        assert sha(HERE / prior) == sha(V09 / prior)
    with registry.open(encoding="utf-8-sig", newline="") as stream:
        ids = {row["case_id"] for row in csv.DictReader(stream)}
    frozen = read(HERE / "DETERMINISTIC_GATE_READBACK.json")
    assert len(ids) == frozen["candidates"]["candidate_count"] == 240
    assert frozen["contact"]["outcome"] == "REJECTED" and frozen["contact"]["threshold"] == .05
    assert frozen["candidates"]["historical_conditional_capsule_cases"] == 4
    assignment = read(HERE / "PMMA_ASSIGNMENT_AUDIT.json")
    assert assignment["one_project_target"]["shell"] == "PMMA"
    material = read(HERE / "MATERIAL_DATA/G01_PMMA_MATERIAL_MODEL.json")
    assert material["target"]["shell"] == "PMMA"
    failure = read(HERE / "G01_PMMA_MODIFIED_NEWTON_FAILURE.json")
    assert failure["outcome"] == "REJECTED_MODIFIED_NEWTON_CONSTITUTIVE_STAGNATION"
    fluid = read(HERE / "FLUENT_V10_READ_ONLY_GATE.json")
    assert fluid["source_state"]["continuation"] == "REJECTED"
    assert fluid["source_state"]["time_s"] == 15e-9
    retry = HERE / "FULL_NEWTON_RETRY"
    execution_log = (retry / "MECHANICAL_NATIVE_SOLVE.log").read_text()
    output = HERE / "G01_PMMA_SHELL_SENSITIVITY.json"
    if args.no_successful_retry:
        assert "Mechanical completion state: SolveFailed" in execution_log
        assert not output.exists()
        sensitivity = {"decision": "REJECTED", "reason": "Full Newton native solve did not converge."}
    else:
        assert "Mechanical completion state: Solved" in execution_log
        result = read(output)
        assert result["PMMA_E_Pa"] == 2.386e9 and result["PMMA_nu"] == .37
        assert len(result["states"]) == 5
        for item in result["native_files"]:
            path = HERE / item["path"]
            assert path.stat().st_size == item["bytes"] and sha(path) == item["sha256"]
        sensitivity = {
            "decision": ("FINITE_FIXED_CRACK_NUMERICAL_SENSITIVITY_ONLY"
                         if all(value for key, value in result["checks"].items()
                                if key != "strict_all_saved_gap_certificate")
                         else "NATIVE_CONVERGED_SCIENTIFIC_CHECK_INCOMPLETE"),
            "raw_checks": result["checks"],
            "evidence": output.name,
            "stationary_support_separation_m": result["states"][-1]["support_separation_m"],
        }
    saved_stages = {
        "1": "ANALYTICAL_MODELS_VERIFIED_IN_SCOPE",
        "2": "HISTORICAL_AND_FIXED_CRACK_SENSITIVITY",
        "3": "PROVENANCE_AND_FILE_INTEGRITY_CHECKED",
        "4": "HOMOGENEOUS_GLOBAL_REFERENCE_VERIFIED_IN_SCOPE",
        "5": "STATIONARY_WEIGHTED_WINDOWS_ONLY",
        "6": "ORIGINAL_REJECTED_LIMITED_10NM_MODE_I_RETAINED",
        "7": "BLOCKED_UNCALIBRATED_TARGET_LAW_AND_POINTWISE_DRIVING_FORCE",
        "8": "BLOCKED_PMMA_AND_INTERFACE_FAILURE_LAWS",
        "9": "BLOCKED_NO_PHYSICAL_BREACH_OR_CONNECTED_APERTURE",
        "10": "A03_REJECTED_BEYOND_15NS_NO_PRODUCTION_ADMISSION",
        "11": "PRESCRIBED_GEOMETRY_VERIFICATION_ONLY",
        "12": "BLOCKED_ACTUAL_DCPD_CATALYST_GRADE_AND_KINETICS",
        "13": "BLOCKED_HEALED_MATERIAL_RESPONSE",
        "14": "SENSITIVITY_ONLY_NO_MATCHED_EXPERIMENTS",
    }
    admission = {
        "project": "SHC-Research, one original epoxy–PMMA project",
        "target": material["target"],
        "retained_elastic_assignments": material["retained_assignments"],
        "Gate_6A_original": frozen["contact"],
        "existing_stationary_Mode_I_10nm_admission": "RETAINED",
        "Gate_6A_general_revised_method": "NOT_APPROVED",
        "PMMA_sensitivity": sensitivity,
        "preserved_first_modified_Newton_attempt": failure["outcome"],
        "historical_conditional_structural_cases": 4,
        "registered_candidates": 240,
        "physical_capsule_fracture_admitted_cases": 0,
        "rupture_admitted_cases": 0,
        "hydraulically_connected_cases": 0,
        "production_Fluent_admitted_cases": 0,
        "experimentally_validated_cases": 0,
        "A03_saved_checkpoint_time_s": fluid["source_state"]["time_s"],
        "remaining_Mode_II_III_mixed": "BLOCKED_UNQUALIFIED_ACTIVE_CONTACT_AND_LOCAL_FRACTURE",
        "stage_status": saved_stages,
        "registry_sha256": sha(registry),
    }
    with (HERE / "SCIENTIFIC_ADMISSION_STATUS.json").open("x", encoding="utf-8") as stream:
        json.dump(admission, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    print(json.dumps({"candidate_count": len(ids), "sensitivity": sensitivity,
                      "A03_time_s": fluid["source_state"]["time_s"]}, indent=2))


if __name__ == "__main__":
    main()
