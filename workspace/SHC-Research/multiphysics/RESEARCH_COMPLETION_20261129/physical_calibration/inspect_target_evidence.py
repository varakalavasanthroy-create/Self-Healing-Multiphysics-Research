"""Recheck frozen experimental intake and separate comparator work from target evidence."""

import csv
import json
from hashlib import sha256
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ENHANCEMENT = ROOT / "models/analytical-v1/engineering_enhancement"
TEMPLATES = ENHANCEMENT / "priority_validation/calibration_experiments/templates"
STATUS = ENHANCEMENT / "phase11_calibration/PHASE11_STATUS.json"
FORMULATION = ENHANCEMENT / "framework/formulation/open_formulation.json"
TARGET_INPUT = ROOT / "config/matlab18_target_inputs.template.json"
ADMISSION = ROOT / "ACTUAL_CAPSULE_SHELL_FRACTURE/v01/20_validation/SCIENTIFIC_ADMISSION_STATUS.json"
V12 = ROOT / "multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v12/TARGET_INTAKE_AND_CURE_ENERGY_SCREEN.json"
REPLAY = HERE / "G2_DCPD_GEL_TIME_REPLAY.json"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main():
    committed_state = read_json(STATUS)
    formulation = read_json(FORMULATION)
    capture = read_json(ADMISSION)
    case_registry = ADMISSION.with_name("UPDATED_240_CASE_REGISTRY.csv")
    previous_intake = read_json(V12)
    replay = read_json(REPLAY)
    assert committed_state["new_experimental_observations"] == 0
    assert committed_state["target_parameters_fitted"] == 0
    assert committed_state["held_out_experimental_validation"] == "NOT_STARTED"
    assert formulation["target"] == {"matrix": "epoxy", "shell": "PMMA", "proposed_core": "DCPD"}
    assert all(v is None for v in formulation["dcpd"].values())
    assert all(v is None for v in formulation["metathesis_catalyst"].values())
    assert replay["evidence_class"] == "GRAPHICALLY_REDUCED_PUBLISHED_COMPARATOR"
    data_templates = {x.name: len(records(x)) for x in sorted(TEMPLATES.glob("*.csv"))
                      if x.name != "formulation_evidence.csv"}
    assert len(data_templates) == 10 and all(row_count == 0 for row_count in data_templates.values())
    formulation_rows = records(TEMPLATES / "formulation_evidence.csv")
    assert len(formulation_rows) == 9 and all(row["status"] == "OPEN" for row in formulation_rows)
    rows = records(case_registry)
    assert len(rows) == len({r["case_id"] for r in rows}) == capture["candidate_count"] == 240
    assert sha256(case_registry.read_bytes()).hexdigest() == capture["registry_sha256"]
    assert capture["experimentally_validated_candidates"] == 0
    assert {"source_pins", "target_intake", "screen"} <= set(previous_intake)

    gates = {
        "7": {"status": "PHYSICAL_ACTIVATION_CALIBRATION_OPEN", "target_dependency": "Identified epoxy batch and cure with fracture path and local traction-separation evidence matched to the modeled stress and loading."},
        "8": {"status": "TARGET_SHELL_AND_INTERFACE_CALIBRATION_OPEN", "target_dependency": "Thin PMMA capsule geometry and paired failure measurements at the relevant rate and stress state, plus curved epoxy–PMMA interface separation response."},
        "12": {"status": "TARGET_CURE_CALIBRATION_OPEN", "comparator_advanced": REPLAY.name,
               "target_dependency": "Phase-specific DCPD formulation, catalyst identity/activity/loading/location, and same-batch conversion-time, thermal and rheology histories. Define observation model and gel criterion."},
        "13": {"status": "TARGET_MECHANICAL_RECOVERY_OPEN", "target_dependency": "Matched virgin/damaged/healed fracture specimens by mode, independently measured healed constitutive behavior, bonded area and interface resistance."},
        "14": {"status": "TARGET_HELD_OUT_VALIDATION_OPEN", "target_dependency": "Independent formulation-matched batches, instrument calibration and uncertainty, prespecified tolerances, and traceable raw measurements."},
    }
    def pin(path):
        return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256(path.read_bytes()).hexdigest()}

    result = {"scope": "Frozen G01 target experimental intake, designated project Phase11 versions and v12 baseline. New G2 literature reduction has comparator scope only.",
              "formulation_status": formulation["status"], "data_table_rows": data_templates,
              "open_formulation_requirements": len(formulation_rows), "target_observations": committed_state["new_experimental_observations"],
              "calibrated_target_parameters": committed_state["target_parameters_fitted"],
              "candidate_count": len(rows), "target_independent_experimental_validations": capture["experimentally_validated_candidates"],
              "gates": gates, "evidence": [pin(p) for p in (STATUS, FORMULATION, TARGET_INPUT, ADMISSION, V12, REPLAY, case_registry)]}
    (HERE / "PHYSICAL_GATE_READBACK.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Verified {len(rows)} identities, {len(formulation_rows)} open formulation rows, and {sum(data_templates.values())} observations in the ten specified tables.")


if __name__ == "__main__":
    main()
