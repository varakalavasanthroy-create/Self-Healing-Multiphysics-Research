"""Record V11 conclusions after native readback while preserving historical approvals."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
V10 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10")


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def main():
    fixture_path = HERE / "INTER204_VERIFICATION_02/INTER204_NATIVE_LAW_VERIFICATION.json"
    structural_path = HERE / "G01_COHESIVE_NATIVE_READBACK.json"
    fluid_path = HERE / "WALL_ALIGNED_FIXTURE/NATIVE_01/EXECUTION.json"
    fixture, structural, fluid = (load(path) for path in (fixture_path, structural_path, fluid_path))
    previous = load(V10 / "SCIENTIFIC_ADMISSION_STATUS.json")
    historical = load(HERE / "DETERMINISTIC_GATE_READBACK.json")
    assert fixture["status"] == "PASS_NATIVE_ELEMENT_CONSTITUTIVE_FIXTURE" and fixture["native_saved_sets"] == 40
    assert len(structural["states"]) == 5 and structural["checks"]["native_five_states"]
    assert fluid["fixture_decision"] == "REJECTED_ONE_STEP_SCREEN"
    assert fluid["A03_checkpoint_s"] == 15e-9 and not fluid["A03_time_advanced_s"]
    assert previous["Gate_6A_original"]["outcome"] == historical["contact"]["outcome"] == "REJECTED"
    for name in ("UPDATED_240_CASE_REGISTRY.csv", "MODE_I_NUMERICAL_ADMISSION.json"):
        assert (HERE / name).read_bytes() == (V10 / name).read_bytes()
    status = dict(previous)
    status["stage_status"] = dict(previous["stage_status"])
    status["stage_status"]["7"] = "CONDITIONAL_50NM_G01_NATIVE_COHESIVE_SCREEN_PHYSICAL_GROWTH_UNQUALIFIED"
    status["stage_status"]["10"] = "V11_WALL_FIXTURE_REJECTED_A03_15NS_NO_PRODUCTION_ADMISSION"
    status["existing_stationary_Mode_I_10nm_admission"] = previous["existing_stationary_Mode_I_10nm_admission"]
    status["stationary_Mode_I_admission_sha256"] = hashlib.sha256(
        (HERE / "MODE_I_NUMERICAL_ADMISSION.json").read_bytes()).hexdigest()
    status["V11_G01_conditional_matrix_plane"] = {
        "executed": True,
        "new_physical_admission": False,
        "case": "G01_C01_M1",
        "native_result_decision": structural["decision"],
        "checks": structural["checks"],
        "evidence": structural_path.relative_to(HERE).as_posix(),
        "native_constitutive_fixture": fixture_path.relative_to(HERE).as_posix(),
    }
    status["V11_Fluent_wall_aligned_test"] = {
        "executed": True, "checkpoint_time_s": 15e-9, "A03_time_advanced_s": 0,
        "fixture_decision": fluid["fixture_decision"], "checks": fluid["checks"],
        "evidence": fluid_path.relative_to(HERE).as_posix(),
    }
    with (HERE / "SCIENTIFIC_ADMISSION_STATUS_V11.json").open("x", encoding="utf8") as stream:
        json.dump(status, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    print("PASS: 14 scientific stage decisions recorded with no physical gate promotion.")


if __name__ == "__main__":
    main()
