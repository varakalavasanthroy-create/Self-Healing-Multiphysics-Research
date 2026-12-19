"""Integrate new native results and pinned historical evidence in the V02 folder."""
from collections import Counter
import csv
import json
from pathlib import Path
import shutil

from verify_campaign import HERE, OLD, ROOT, json_at, rows, sha, verify


def write_json(name, value):
    with (HERE/name).open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)
        stream.write("\n")


def write_table(name, header, data):
    with (HERE/name).open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(data)


def integrate():
    proof = verify()
    result_matlab = json_at(HERE/"MATLAB_REFERENCE_RESULTS.json")
    prism = json_at(HERE/"PRISM_V02_NUMERICAL_RESULTS.json")
    hertz = json_at(HERE/"HERTZ_V02_NUMERICAL_RESULTS.json")
    slit = result_matlab["matchedSinglePhaseSlit"]
    history = json_at(OLD/"SCIENTIFIC_ADMISSION_STATUS.json")
    registry_path = OLD/"UPDATED_240_CASE_REGISTRY.csv"
    registry = rows(registry_path)
    assert dict(Counter(r["status"] for r in registry)) == history["registry"]
    current = (HERE/"UPDATED_240_CASE_REGISTRY.csv").open("xb")
    with current, registry_path.open("rb") as original:
        shutil.copyfileobj(original, current)
    assert sha(HERE/"UPDATED_240_CASE_REGISTRY.csv") == proof["registry_sha256"]

    updates = {
        1: ("VERIFIED_WITHIN_BENCHMARK_SCOPE",
            "New MATLAB MCP shell, Hertz, manufactured prism and slit references. Original suite results retained.",
            "MATLAB_REFERENCE_RESULTS.json"),
        3: ("VERIFIED_IN_SCOPE",
            "104 integration snapshots checked. Both new native Mechanical files match their archive copies.",
            "INTEGRATION_NUMERICAL_CHECKS.json"),
        6: ("BLOCKED_REVISED_METHOD_UNAPPROVED",
            "Hertz transmits force. Positive-opening variant meets terminal checks. Original full patch fails. Local 3D fracture scope and approval pending.",
            "STAGE6_CONTACT_QUALIFICATION.json"),
        10: ("CONDITIONAL_BENCHMARK_ONLY",
             "A02 reopened at 9 µs. Both diagnostic timesteps fail continuity at 16.5 ns. Zero capsule-release cases.",
             "FLUENT_PRESSURE_HALF_STEP_RESTART/PROBE_RESULT.json"),
    }
    for stage in history["stages"]:
        number = stage["stage"]
        if number in updates:
            stage["status"], stage["scope"], stage["evidence"] = updates[number]
    history["new_interactive_homogeneous_solves"] = 2
    history["new_fluent_diagnostic_runs"] = 2
    stage6 = dict(
        original_gate="REJECTED", revised_gate="PROPOSED_NOT_APPROVED", stage_6D="BLOCKED",
        original_pressure_full_patch=proof["existing_workflow_evaluation"]["contact"],
        original_prism=dict(last_perimeter_force_N=0.00011857705030544896,
                            frozen_limit_N=1e-5, outcome="REJECTED"),
        manufactured_open_prism=dict(
            status="PASSED_TERMINAL_OPENING_AND_FORCE_CHECKS", prescribed_boundary_variant=True,
            original_mesh_reused=True, all_path_convergence_verified=False, evidence="PRISM_V02_NUMERICAL_RESULTS.json"
        ),
        hertz=dict(status="N08_GRAPHICAL_REPRODUCTION_VERIFIED_IN_SCOPE",
                   evidence="HERTZ_V02_NUMERICAL_RESULTS.json",
                   historical_three_level_evidence="multiphysics/v20261118_06C6/HERTZ_QUALIFICATION.json"),
        contact_compatible_fracture_2d="VERIFIED_SCOPED_HOMOGENEOUS_2D_HISTORICAL",
        contact_compatible_fracture_3d="NOT_QUALIFIED",
        production_capsule_solves=0, approved_for_G01=False,
        experimental_validation="NONE",
    )
    stage_table = [["Stage", "Research stage", "Scientific status", "Evidence scope", "Evidence path"]]
    stage_table += [[s[k] for k in ("stage", "research_stage", "status", "scope", "evidence")] for s in history["stages"]]

    probe, half = proof["pressure_amg"], proof["half_step"]
    metrics = [
        ["Hertz pilot force", "HERTZ_V02_NUMERICAL_RESULTS.json", hertz["pilot_force_N"], "N", None, "Native measurement"],
        ["Hertz analytical force", "MATLAB_REFERENCE_RESULTS.json", result_matlab["hertz"]["force_N"], "N", None, "Half-space reference"],
        ["Hertz force disagreement", "MATLAB and native pilot", hertz["force_vs_matlab_relative"], "fraction", 0.08, "N08 screen"],
        ["Hertz pressure area L2 error", "Native Gauss trace and MATLAB", hertz["pressure_vs_reference_weighted_L2"], "fraction", 0.12, "N08 screen"],
        ["Hertz native terminal penetration", "HERTZ_V02_NUMERICAL_RESULTS.json", hertz["native_final_penetration_nm"], "nm", 1.5625, "N08 screen"],
        ["Original H3 terminal perimeter force", "Stage 6C6 H3 convergence export", stage6["original_prism"]["last_perimeter_force_N"], "N", 1e-5, "Fail"],
        ["Positive-opening variant force", "PRISM_V02_NUMERICAL_RESULTS.json", prism["contact_total_N"], "N", 1e-5, "Pass, terminal variant"],
        ["Positive-opening variant area L2 error", "Native pairing and MATLAB", prism["opening_error_relative"], "fraction", 0.2, "Pass, terminal variant"],
        ["Single-phase slit mass flow difference", "MATLAB and saved single-phase Fluent", slit["relativeFlowDifference"], "fraction", None, "Matched verification"],
        ["Fluent continuity at 16.5 ns, dt 1.5 ns", probe["source"], probe["terminal_continuity"], "scaled", 1e-5, "Fail"],
        ["Fluent continuity at 16.5 ns, dt 0.75 ns", half["source"], half["terminal_continuity"], "scaled", 1e-5, "Fail"],
    ]
    for name, value in stage6["original_pressure_full_patch"]["metrics"].items():
        metrics.append([f"Original full patch {name}", "Existing workflow deterministic replay", value,
                        "fraction", 0.05, "Fail"])
    with registry_path.open(encoding="utf-8-sig", newline="") as stream:
        raw_registry = list(csv.reader(stream))
    write_json("WORKBOOK_INPUT.json", dict(stages=stage_table,
               metrics=[["Quantity", "Evidence", "Value", "Unit", "Limit", "Disposition"], *metrics],
               registry=raw_registry))
    write_json("INTEGRATION_NUMERICAL_CHECKS.json", proof)
    write_json("SCIENTIFIC_ADMISSION_STATUS.json", history)
    write_json("STAGE6_CONTACT_QUALIFICATION.json", stage6)
    write_table("FAILURE_REGISTER.csv", ["Item", "Status", "Observed", "Required", "Evidence"], [
        ("Original cylinder", "REJECTED", "Full-patch errors 12.7341532%, 17.4856842%, 55.1986318%",
         "Each ≤5%", "INTEGRATION_NUMERICAL_CHECKS.json"),
        ("Original prism H3", "REJECTED", "118.577 µN terminal residual force at zero reference gap points",
         "≤10 µN", "H3_ARCHIVED_ACTIVE_PERIMETER.csv"),
        ("Revised method", "PROPOSED_NOT_APPROVED",
         "Changed manufactured load uses identical topology and no initial opening. Native warnings persist.",
         "Review scope and qualify contact-aware 3D fracture before case admission", "STAGE6_CONTACT_QUALIFICATION.json"),
        ("Fluent 1.5 ns / 0.75 ns", "STOPPED_AT_NATIVE_NONCONVERGENCE",
         "Continuity 1.6452e-5 / 1.0189e-5 at 16.5 ns, reversed flow on 15 outlet faces",
         "≤1e-5 and verified conservation", half["source"]),
        ("Fluent grid/timestep studies", "INCOMPLETE", "No common accepted comparison endpoint",
         "Run the existing grids and timesteps to matched qualified times", "INTEGRATION_NUMERICAL_CHECKS.json"),
        ("G01 release", "BLOCKED", "Intact approximately 6 µm ligament and no admitted rupture",
         "Qualified fracture, real breach and verified connectivity", "SCIENTIFIC_ADMISSION_STATUS.json"),
        ("Experimental validation", "PENDING_EXPERIMENTAL_EVIDENCE", "No matched data",
         "Independent target experiments", "SCIENTIFIC_ADMISSION_STATUS.json"),
    ])


if __name__ == "__main__":
    integrate()
