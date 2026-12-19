"""Prepare a checked, typed data snapshot for the single V10 validation workbook."""

import argparse
import csv
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
V09 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09")
RETRY = HERE / "FULL_NEWTON_RETRY"
RETRY_RESULT = HERE / "G01_PMMA_SHELL_SENSITIVITY.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def csv_rows(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.reader(stream))


def source(path):
    return path.relative_to(ROOT).as_posix()


def numeric_cells(rows, names, decimals=()):
    columns = {name: rows[0].index(name) for name in names}
    for row in rows[1:]:
        for name, index in columns.items():
            if not row[index]:
                row[index] = None
            else:
                row[index] = float(row[index]) if name in decimals else int(row[index])
    return rows


def get_retry():
    log = RETRY / "MECHANICAL_NATIVE_SOLVE.log"
    transcript = log.read_text(errors="replace") if log.is_file() else ""
    if not RETRY_RESULT.is_file():
        if "Mechanical completion state: Solved" in transcript:
            return "Solved. Independent readback pending", None
        if "SolveFailed" in transcript:
            return "Failed. No admitted loaded result", None
        if "Solution.Solve(True)" in transcript:
            return "Native solve running", None
        return "Awaiting native solve", None
    result = load(RETRY_RESULT)
    assert "Mechanical completion state: Solved" in transcript
    assert result["PMMA_E_Pa"] == 2.386e9 and result["PMMA_nu"] == 0.37
    assert len(result["states"]) == 5 and len(result["native_files"]) == 4
    assert abs(result["states"][-1]["support_separation_m"] - 5e-8) < 1e-16
    for record in result["native_files"]:
        actual = (HERE / record["path"]).resolve(strict=True)
        assert actual.is_relative_to(RETRY)
        assert actual.stat().st_size == record["bytes"] and digest(actual) == record["sha256"]
    checks = result["checks"]
    quantitative = set(checks) - {"strict_all_saved_gap_certificate"}
    if all(checks[name] for name in quantitative):
        status = ("Loaded sensitivity verified" if all(checks.values()) else
                  "Loaded sensitivity verified. Unloaded gap check failed")
    else:
        status = "Solved. One or more verification checks failed"
    return status, result


def fresh_data(final):
    previous = load(V09 / "WORKBOOK_INPUT.json")
    old_registry = V09 / "UPDATED_240_CASE_REGISTRY.csv"
    registry_path = HERE / old_registry.name
    if registry_path.is_file():
        assert digest(registry_path) == digest(old_registry)
    registry = csv_rows(old_registry)
    assert registry == previous["registry"]
    assert len(registry) == 241 and len({row[0] for row in registry[1:]}) == 240

    materials = csv_rows(HERE / "MATERIAL_DATA/PMMA_PARAMETER_EVIDENCE.csv")
    assert len(materials) == 35 and len({row[0] for row in materials[1:]}) == 34
    for row in materials[1:]:
        try:
            row[3] = float(row[3])
        except ValueError:
            row[3] = row[3] or None
    assignments = numeric_cells(csv_rows(HERE / "PMMA_ASSIGNMENT_AUDIT.csv"),
                                ("matrix_mat_id", "matrix_E_Pa", "matrix_nu", "matrix_elements",
                                 "shell_mat_id", "shell_E_Pa", "shell_nu", "shell_elements",
                                 "core_bulk_modulus_Pa", "bytes"),
                                ("matrix_E_Pa", "matrix_nu", "shell_E_Pa", "shell_nu",
                                 "core_bulk_modulus_Pa"))
    assigned = load(HERE / "PMMA_ASSIGNMENT_AUDIT.json")
    verified = [row for row in assignments[1:] if row[3] == "CONFIRMED_EXPECTED_PMMA_ELASTIC_ASSIGNMENT"]
    assets = [row for row in assignments[1:] if row[3] == "UNASSIGNED_GEOMETRY_ASSET"]
    assert len(verified) == assigned["retained_g01_native_and_review_input_files"] == 61
    assert len(assets) == 12 and len(verified) + len(assets) == len(assignments) - 1
    assert len({row[18] for row in verified}) == assigned["distinct_material_confirmed_input_hashes"] == 31
    failure_path = HERE / "G01_PMMA_MODIFIED_NEWTON_FAILURE.json"
    failure = load(failure_path)
    for item in failure["evidence"]:
        path = (HERE / item["path"]).resolve(strict=True)
        assert path.is_relative_to(HERE)
        assert path.stat().st_size == item["bytes"] and digest(path) == item["sha256"]
    f = failure["last_volume_residual_m3"]
    assert f["last_value"] > f["limit"] and failure["last_admitted_solver_time_s"] == .1
    interface_path = HERE / "G01_PMMA_INTERFACE_V10.json"
    interface = load(interface_path)["meshes"]
    assert len(interface) == 3 and interface[0]["field_type"] == "V09_DIRECT_NATIVE_WORKBENCH_50NM"
    matlab_path = HERE / "MATLAB_V10_PMMA_RESULTS.json"
    matlab = load(matlab_path)
    fluent_path = HERE / "FLUENT_V10_READ_ONLY_GATE.json"
    fluid = load(fluent_path)
    gate_path = V09 / "SCIENTIFIC_ADMISSION_STATUS.json"
    gate = load(gate_path)
    assert gate["Gate_6A_original"] == "REJECTED"
    original = gate["Gate_6A_original_metrics"]
    retry_status, retry = get_retry()
    if final and retry is None and not retry_status.startswith("Failed"):
        raise RuntimeError("Final publication requires a terminal retry disposition and readback verification for a solved retry.")

    metrics = [["Evidence scope", "Metric", "Value", "Unit", "Reference or limit",
                "Decision", "Source record"]]

    def add(scope, metric, value, unit, reference, status, path):
        metrics.append([scope, metric, value, unit, reference, status, source(path)])

    add("Modified Newton", "Last cavity-volume residual", f["last_value"], "m³", f["limit"],
        "Rejected at 12.5 nm", failure_path)
    ratio_row = len(metrics) + 4
    add("Modified Newton", "Volume residual / frozen limit", None, "×", None, "Rejected", failure_path)
    add("Modified Newton", "Last converged solver time", failure["last_admitted_solver_time_s"],
        "s", None, "Unloaded reference", failure_path)
    add("Full Newton", "Retry disposition", None, None, None, retry_status,
        RETRY_RESULT if retry else RETRY / "MECHANICAL_NATIVE_SOLVE.log")
    if retry:
        s = retry["states"][-1]
        check = retry["checks"]
        fields = retry["terminal_interface_and_PMMA"]
        plan = load(RETRY / "MECHANICAL_V10_PLAN.json")["predeclared_acceptance"]
        for label, key, unit, limit, verdict in (
            ("Terminal absolute cavity pressure", "conditional_native_absolute_pressure_Pa", "Pa",
             plan["actual_positive_pressure_screen_min_Pa"], check["supported_positive_absolute_pressure"]),
            ("Terminal cavity volume increase", "native_cavity_volume_change_m3", "m³", None,
             check["native_fluid_mass_conserved"]),
            ("Terminal sampled crack opening", "max_sampled_signed_crack_gap_m", "m", None,
             check["loaded_sets_gap_certificate"]),
            ("Terminal work and energy error", "relative_work_energy_error", "fraction",
             plan["relative_external_work_energy_max"], check["energy_work"]),
        ):
            key_text = "Loaded states pass" if verdict else "Screen failed"
            add("Full Newton at 50 nm", label, s[key], unit, limit, key_text, RETRY_RESULT)
        add("Full Newton, all saved sets", "Maximum independent EOS pressure difference",
            max(abs(row["pressure_native_minus_independent_Pa"]) for row in retry["states"]), "Pa",
            plan["eos_pressure_from_native_geometry_max_difference_Pa"],
            "Verified conditional" if check["independent_EOS_pressure"] else "Screen failed", RETRY_RESULT)
        add("Full Newton", "Loaded sets with represented gap certificates",
            sum(row["gap_certificate"]["continuum_guarded_nonnegative"] for row in retry["states"][1:]),
            "sets", 4, "Accepted numerical check" if check["loaded_sets_gap_certificate"] else "Screen failed", RETRY_RESULT)
        add("Full Newton", "All saved sets strict gap certificate", check["strict_all_saved_gap_certificate"],
            None, True, "Accepted numerical check" if check["strict_all_saved_gap_certificate"] else "Raw check failed", RETRY_RESULT)
        for label, key, stat, unit in (
            ("PMMA peak Gauss principal tension", "PMMA_gauss_principal_stress_Pa", "max", "Pa"),
            ("PMMA peak Gauss principal elastic strain", "PMMA_gauss_principal_strain", "max", "m/m"),
            ("Bonded tensile traction, p99", "outer_projected_tensile_normal_Pa", "p99", "Pa"),
            ("Bonded shear traction, p99", "outer_projected_shear_Pa", "p99", "Pa"),
        ):
            add("Full Newton at 50 nm", label, fields[key][stat], unit, None, "Elastic demand only", RETRY_RESULT)
        for window in retry["weighted_epoxy_fracture"]["windows"]:
            add("Full Newton at 50 nm", f"Weighted epoxy K_I, radius {window['radius_um']:g} µm",
                window["interaction_KI_Pa_sqrt_m"], "Pa √m", None, "Stationary average only", RETRY_RESULT)
    for leaf in ("L1", "L2", "Linf"):
        add("Original contact Gate 6A", f"Full patch {leaf} pressure comparison", original["metrics"][leaf],
            "fraction", original["threshold"], "Rejected", gate_path)
    for mesh in interface:
        label = ("V09 direct Workbench L0" if mesh["mesh_level"] == 0 else
                 f"Archived stationary L{mesh['mesh_level']} reanalysis")
        for quantity, value, unit in (
            ("PMMA peak Gauss principal tension", mesh["PMMA_gauss_principal_stress_Pa"]["max"], "Pa"),
            ("PMMA peak Gauss principal elastic strain", mesh["PMMA_gauss_principal_strain"]["max"], "m/m"),
            ("Bonded tensile traction, p99", mesh["outer_projected_tensile_normal_Pa"]["p99"], "Pa"),
            ("Bonded shear traction, p99", mesh["outer_projected_shear_Pa"]["p99"], "Pa"),
            ("Raw one-sided traction jump RMS", mesh["outer_raw_stress_traction_side_mismatch_RMS_Pa"], "Pa"),
            ("Weak nodal interface force residual", mesh["mean_weak_interface_nodal_force_mismatch_relative"], "fraction"),
        ):
            add(label, quantity, value, unit, None, "Bonded elastic model", interface_path)
    add("MATLAB MCP", "Pressure-only inner hoop stress", matlab["shell_pressure_only_inner_hoop_Pa"],
        "Pa", None, "Unconfined shell reference", matlab_path)
    add("MATLAB MCP", "Pressure-only radial compliance increase", matlab["pressure_only_compliance_increase_lower_modulus"],
        "fraction", None, "2.386 vs 3.12 GPa, unconfined", matlab_path)
    add("MATLAB MCP", "Liquid-core acoustic-equivalent speed", matlab["liquid_equivalent_sound_speed_m_s"],
        "m/s", None, "Implied by input K and density", matlab_path)
    candidate = fluid["modified_face_pressure_trial"]
    limits = fluid["frozen_limits"]
    add("Fluent archived V04 CSS", "Terminal continuity", fluid["existing_css_probe"]["terminal"]["residuals"][0],
        "scaled", limits["original_continuity_momentum_limit"], "Rejected", fluent_path)
    add("Fluent archived V09", "Terminal continuity", candidate["native_continuity"],
        "scaled", limits["original_continuity_momentum_limit"], "Individual check passed", fluent_path)
    add("Fluent archived V09", "Largest relative pressure jump error", max(candidate["native_pressure_jump_errors"]),
        "fraction", limits["original_pressure_jump_relative_limit"], "Individual check passed", fluent_path)
    add("Fluent archived V09", "Relative increase in wall force residual",
        candidate["area_weighted_balance_rms"]["wall"]["relative_change"], "fraction", None,
        "Rejected for transfer", fluent_path)
    add("Fluent A03 retained", "Accepted checkpoint time", fluid["source_state"]["time_s"],
        "s", None, "No new trajectory admitted", fluent_path)

    stages = [previous["stages"][0].copy()]
    updates = {
        1: ("Verified in conditional scope", "MATLAB MCP PMMA pressure-only shell and cavity input scale.", matlab_path),
        2: (retry_status, "Original epoxy–PMMA model. Modified Newton rejected. Modulus sensitivity preserves the original load and cavity law.",
            RETRY_RESULT if retry else failure_path),
        3: ("Verified in scope", "240 case IDs retained. Native assignment audit covers 61 inputs and 31 unique hashes.",
            HERE / "PMMA_ASSIGNMENT_AUDIT.json"),
        6: ("Limited stationary Mode I", "Original Gate 6A rejected. Prior stationary 10 nm numerical admission retained in scope.",
            V09 / "MODE_I_NUMERICAL_ADMISSION.json"),
        7: ("Physical growth blocked", "Target epoxy cure and fracture law remain unidentified. Stationary weighted checks provide no local growth law.", gate_path),
        8: ("Physical rupture blocked", "G01 lower-modulus sensitivity and bonded force evidence. Capsule-scale rupture and interface laws remain unavailable.",
            HERE / "MATERIAL_DATA/G01_PMMA_MATERIAL_DECISION.md"),
        9: ("Transfer blocked", "Intact ligament and absent demonstrated hydraulic connection.", fluent_path),
        10: ("A03 rejected beyond 15 ns", "Archived contact-line force mismatch rejects transfer despite the bulk checks.", fluent_path),
        11: ("Conditional benchmarks only", "Prescribed-opening and vent benchmarks. No target release or crack-filling trajectory.", fluent_path),
        12: ("Curing blocked", "Original DCPD proposal retained. Grade, catalyst and target cure trajectory remain open.",
             HERE / "MATERIAL_DATA/G01_PMMA_MATERIAL_MODEL.json"),
        13: ("Recovery blocked", "Calibrated post-cure composite constitutive response remains unavailable.",
             HERE / "MATERIAL_DATA/G01_PMMA_MATERIAL_MODEL.json"),
        14: ("Awaiting experimental validation", "All 240 original cases and four recorded loading modes retained. No matched experiment establishes physical validation.", old_registry),
    }
    for stage, name, status, scope, evidence in previous["stages"][1:]:
        if stage in updates:
            status, scope, evidence_path = updates[stage]
            evidence = source(evidence_path)
        else:
            evidence = evidence if evidence.startswith("multiphysics/") else source(V09 / evidence)
        stages.append([stage, name, status, scope, evidence])
    assert [row[0] for row in stages[1:]] == list(range(1, 15))
    return {"stages": stages, "metrics": metrics, "materials": materials, "assignments": assignments,
            "registry": registry, "ratio_row": ratio_row, "retry_status": retry_status,
            "failure_ratio": f["ratio"], "registry_sha256": digest(old_registry)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--final", action="store_true")
    args = parser.parse_args()
    data = fresh_data(args.final)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"workbook_rows": {key: len(data[key]) - 1 for key in
                      ("stages", "metrics", "materials", "assignments", "registry")},
                      "retry_status": data["retry_status"], "registry_sha256": data["registry_sha256"]}))


if __name__ == "__main__":
    main()
