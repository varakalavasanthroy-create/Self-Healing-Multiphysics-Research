"""Replay the existing research workflow evaluator without scheduling workers."""

import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10")
ENGINE = HERE.parent / "toolchain_integration_20261116_01/research_workflow/run_dry.py"


def main():
    for name in ("UPDATED_240_CASE_REGISTRY.csv", "MODE_I_NUMERICAL_ADMISSION.json"):
        assert (HERE / name).read_bytes() == (PREVIOUS / name).read_bytes(), name
    result = runpy.run_path(str(ENGINE))["evaluate"]()
    assert result["candidates"]["candidate_count"] == 240
    assert result["candidates"]["historical_conditional_capsule_cases"] == 4
    assert result["contact"]["outcome"] == "REJECTED"
    assert result["new_solver_processes"] == 0
    with (HERE / "DETERMINISTIC_GATE_READBACK.json").open("x", encoding="utf8") as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps({"original_Gate_6A": result["contact"]["outcome"], "candidate_count": 240,
                      "registry_and_Mode_I_admission_identical": True, "read_only_evaluator": True}))


if __name__ == "__main__":
    main()
