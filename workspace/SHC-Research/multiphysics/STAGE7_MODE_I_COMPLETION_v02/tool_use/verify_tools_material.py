"""Execute read-only local MCP, detached token summarizer, and material evidence checks."""

import asyncio
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OPT = ROOT / "automation/token_efficiency_trials_20261129_01"
V11 = ROOT / "multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11"
V01 = ROOT / "multiphysics/STAGE7_MODE_I_COMPLETION_v01"
sys.path.insert(0, str(ROOT))
from scripts.mcp_probe import probe


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def record(name, value):
    with (HERE / name).open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)
        stream.write("\n")


def main():
    source = V01 / "refined/REFINED_NATIVE_READBACK.json"
    raw = source.read_text(encoding="utf-8")
    original_sha = digest(source)
    compressor_path = OPT / "alexgreensh/bash_compress.py"
    estimator_path = OPT / "alexgreensh/token_estimate.py"
    compressor = load_module("stage7_detached_compressor", compressor_path)
    estimator = load_module("stage7_detached_estimator", estimator_path)
    condensed = compressor._compress_json(raw)
    # The result only enumerates object keys. All numerical decisions are read
    # from the pinned original separately.
    assert condensed.startswith("JSON object (")
    assert len(condensed) < len(raw)
    with (HERE / "READBACK_NAVIGATION_SUMMARY.txt").open("x", encoding="utf-8") as stream:
        stream.write(condensed + "\n")
    exact = json.loads(raw)
    assert exact["physical_stage7_admitted"] is False
    assert not exact["checks"]["exact_opening_below_predamage_onset"]
    assert exact["checks"]["native_no_damage_on_saved_sets"]
    record("TOKEN_OPTIMIZER_EXECUTION.json", {
        "repo": "https://github.com/alexgreensh/token-optimizer",
        "pinned_commit": "9a8c35e209fdd9c62804e04bccfa5831acfd429c",
        "operation": "detached _compress_json and estimate_tokens",
        "purpose": "Key navigation before exact structured extraction",
        "raw_source_path": str(source), "raw_source_sha256": original_sha,
        "compressor_sha256": digest(compressor_path), "estimator_sha256": digest(estimator_path),
        "raw_estimated_tokens": estimator.estimate_tokens(raw),
        "summary_estimated_tokens": estimator.estimate_tokens(condensed),
        "summary_contains_numerical_evidence": False,
        "numerical_decision_from_original_only": {
            "whole_face_below_onset": exact["checks"]["exact_opening_below_predamage_onset"],
            "zero_native_damage_at_saved_sets": exact["checks"]["native_no_damage_on_saved_sets"],
            "physical_stage7_admitted": exact["physical_stage7_admitted"],
        },
        "global_configuration_or_hook_changes": False,
        "account_quota_change_measured": False,
    })
    assert digest(source) == original_sha

    calls = [
        ("shc_evidence", ROOT / "mcp/restricted_files.py",
         {"name": "read_research_evidence", "arguments": {"path": "docs/BLOCKERS.md"}}),
        ("shc_local_scientific_agents", ROOT / "mcp/local_scientific_agents.py",
         {"name": "scientific_role_context", "arguments": {"role": "structural"}}),
    ]
    for alias, server, call in calls:
        response = asyncio.run(asyncio.wait_for(probe(
            command=sys.executable, args=[str(server)], call=call,
        ), timeout=120))
        record(alias.upper() + "_MCP_READ.json", {
            "actual_protocol_operation": response,
            "server_source": str(server), "server_sha256": digest(server),
            "tool_request": call,
            "heavy_solver_launch_requested": False,
        })
        assert not response["call"].get("isError"), response

    verifier = load_module("stage7_axiom_smoke_verify", OPT / "axiom/verify_fixture.py")
    axiom = verifier.main()
    record("AXIOM_READ_ONLY_REVERIFICATION.json", axiom)

    formulation_path = ROOT / "models/analytical-v1/engineering_enhancement/framework/formulation/open_formulation.json"
    material_path = V11 / "MATERIAL_FRACTURE_TRACEABILITY.json"
    intake_path = ROOT / "multiphysics/RESEARCH_COMPLETION_20261129/physical_calibration/PHYSICAL_GATE_READBACK.json"
    formulation = json.loads(formulation_path.read_text(encoding="utf-8"))
    material = json.loads(material_path.read_text(encoding="utf-8"))
    intake = json.loads(intake_path.read_text(encoding="utf-8"))
    for item in intake["evidence"]:
        assert digest(ROOT / item["path"]) == item["sha256"]
    assert len(intake["data_table_rows"]) == 10
    assert sum(intake["data_table_rows"].values()) == 0
    assert intake["open_formulation_requirements"] == 9
    record("TARGET_MATERIAL_READBACK.json", {
        "target_formulation": formulation,
        "material_traceability_top_keys": list(material),
        "latest_intake_readback": intake,
        "source_sha256": {str(p): digest(p) for p in (formulation_path, material_path, intake_path)},
        "new_target_measurements_added": 0,
        "new_material_assumptions_added": False,
        "independent_experimental_validation": False,
    })
    instructions = [
        ROOT / "skills/material-property-verifier/SKILL.md",
        ROOT / "skills/simulation-failure-diagnosis/SKILL.md",
        ROOT / "skills/vendor/scientific-critical-thinking/SKILL.md",
        ROOT / "docs/BLOCKERS.md",
    ]
    record("REVIEWED_PROCEDURE_READBACK.json", {
        "source_sha256": {str(path): digest(path) for path in instructions},
        "applied_scope": ["material source applicability", "preserve null missing properties",
                          "distinguish numerical verification and physical validation"],
        "new_material_assignment": False,
        "scientific_admission_changed": False,
    })
    version = subprocess.run(["rtk", "--version"], text=True, encoding="utf-8", capture_output=True, check=True)
    gains = subprocess.run(["rtk", "gain"], text=True, encoding="utf-8", capture_output=True, check=True)
    record("RTK_EXECUTION.json", {
        "version": version.stdout.strip(), "aggregate_existing_session_gain": gains.stdout,
        "scope": "Aggregate RTK history. It is not additive with detached fixture token estimates.",
    })
    print(json.dumps({"status": "READ_ONLY_TOOL_CHECKS_COMPLETED",
                      "source_numerical_evidence_preserved": digest(source) == original_sha,
                      "actual_MCP_read_calls": len(calls)}, indent=2))


if __name__ == "__main__":
    main()
