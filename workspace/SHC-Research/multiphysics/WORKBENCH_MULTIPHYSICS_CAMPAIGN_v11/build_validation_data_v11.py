"""Build the consolidated validation dataset from recorded V11 and prior evidence."""

import argparse
from collections import Counter
import csv
from hashlib import file_digest
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
V10 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10")
V09 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09")
V07 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07")
MATLAB = HERE / "MATLAB_V11_FRACTURE_SCREEN.json"
MATERIAL = HERE / "MATERIAL_FRACTURE_TRACEABILITY.json"
FLUENT = HERE / "WALL_ALIGNED_FIXTURE"
COHESIVE = HERE / "INTER204_VERIFICATION"
G01_RESULT = HERE / "G01_COHESIVE_NATIVE_READBACK.json"
V11_ADMISSIONS = HERE / "SCIENTIFIC_ADMISSION_STATUS_V11.json"
REGISTRY = "UPDATED_240_CASE_REGISTRY.csv"
MODE_I = "MODE_I_NUMERICAL_ADMISSION.json"
V10_DECISIONS = V10 / "SCIENTIFIC_ADMISSION_STATUS.json"
EXPECTED_REGISTRY = "ce6951fa6debd727936a77cdff116b1b76745c411532f6796a4a3d47aaf7dea3"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    with path.open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


def evidence(path):
    return path.relative_to(ROOT).as_posix()


def prior_identity(copy):
    for name in (REGISTRY, MODE_I):
        original = V10 / name
        original_bytes = original.read_bytes()
        assert original_bytes == (V09 / name).read_bytes(), name
        output = HERE / name
        if copy and not output.exists():
            with output.open("xb") as stream:
                stream.write(original_bytes)
        if output.exists():
            assert original_bytes == output.read_bytes(), name

    with (V10 / REGISTRY).open(newline="", encoding="utf-8-sig") as stream:
        registry = list(csv.reader(stream))
    assert registry[0][0] == "case_id"
    ids = [row[0] for row in registry[1:]]
    assert len(ids) == len(set(ids)) == 240
    assert Counter(case.rsplit("_", 1)[-1] for case in ids) == {f"M{k}": 60 for k in range(1, 5)}
    states = [dict(zip(registry[0], row, strict=True)) for row in registry[1:]]
    solved = [case["case_id"] for case in states if case["solved"] == "True"]
    assert solved == [f"G01_C01_M{k}" for k in range(1, 5)]
    assert all(case["fracture_admitted"] == case["CFD_admitted"] == "False" for case in states)
    assert all(case["experimental_validation"] == "PENDING_EXPERIMENTAL_EVIDENCE" for case in states)

    prior = read(V10_DECISIONS)
    assert sha(V10 / REGISTRY) == prior["registry_sha256"] == EXPECTED_REGISTRY
    assert prior["Gate_6A_original"]["outcome"] == "REJECTED"
    assert prior["Gate_6A_original"]["threshold"] == 0.05
    assert prior["existing_stationary_Mode_I_10nm_admission"] == "RETAINED"
    assert prior["preserved_first_modified_Newton_attempt"] == "REJECTED_MODIFIED_NEWTON_CONSTITUTIVE_STAGNATION"
    assert not prior["PMMA_sensitivity"]["raw_checks"]["strict_all_saved_gap_certificate"]
    assert prior["PMMA_sensitivity"]["raw_checks"]["loaded_sets_gap_certificate"]
    assert prior["A03_saved_checkpoint_time_s"] == 15e-9
    for name, digest in read(V10 / MODE_I)["evidence_sha256"].items():
        assert sha(V10.parent / name) == digest, name
    if V11_ADMISSIONS.is_file():
        final = read(V11_ADMISSIONS)
        assert final["registry_sha256"] == EXPECTED_REGISTRY
        assert final["Gate_6A_original"] == prior["Gate_6A_original"]
        assert final["existing_stationary_Mode_I_10nm_admission"] == prior["existing_stationary_Mode_I_10nm_admission"]
        assert not final["V11_G01_conditional_matrix_plane"]["new_physical_admission"]
        assert final["V11_Fluent_wall_aligned_test"]["A03_time_advanced_s"] == 0
        for key in (
            "physical_capsule_fracture_admitted_cases", "rupture_admitted_cases", "hydraulically_connected_cases",
            "production_Fluent_admitted_cases", "experimentally_validated_cases",
        ):
            assert final[key] == prior[key] == 0
    return registry, prior


def validation_metrics(prior, overlays):
    rows = [[
        "Evidence scope", "Quantity", "Reference", "Analyzed or observed", "Unit", "Decision", "Source record",
    ]]

    def add(scope, label, reference, observed, unit, status, path):
        rows.append([scope, label, reference, observed, unit, status, evidence(path)])
        return len(rows) + 3

    ml = read(MATLAB)
    law = ml["cohesive_law"]
    path = V10 / "G01_PMMA_SHELL_SENSITIVITY.json"
    native = read(path)
    state = native["states"][-1]
    terminal = native["terminal_interface_and_PMMA"]
    assert ml["target"] == "Original G01 epoxy and PMMA capsule"
    add("V11 MATLAB", "Bilinear Mode I opening law peak traction", None, law["sigma_n_Pa"] / 1e6, "MPa",
        "Bulk tensile strength surrogate", MATLAB)
    add("V11 MATLAB", "Opening at maximum tensile traction", None, law["delta_peak_m"] * 1e9, "nm",
        "Numerical initial stiffness", MATLAB)
    add("V11 MATLAB", "Opening at complete separation", None, law["delta_end_m"] * 1e6, "µm",
        "Conditional constitutive input", MATLAB)
    add("V11 MATLAB", "Traction–separation area", law["fracture_energy_J_m2"],
        law["analytical_traction_area_J_m2"], "J/m²", "Checked by MATLAB quadrature", MATLAB)
    ratio_row = add("V11 MATLAB", "50 nm fixed-crack weighted energy against matrix resistance",
                    law["fracture_energy_J_m2"], ml["screen"]["weighted_G_screen_J_m2"][-1],
                    "J/m²", "Weighted result and comparator", MATLAB)
    ratio = ml["screen"]["weighted_G_screen_J_m2"][-1] / law["fracture_energy_J_m2"]
    formula_row = add("V11 MATLAB", "Ratio of the preceding weighted energy to matrix resistance", None, None,
                      "", "Linear screening only", MATLAB)
    add("V11 MATLAB", "Nominal estimated support separation at comparator toughness", None,
        ml["screen"]["critical_support_separation_screen_m"][1] * 1e6, "µm",
        "Extrapolated screening outside cavity evidence", MATLAB)
    add("V11 MATLAB", "Characteristic cohesive length E′Gc/T²", 6.0,
        ml["screen"]["characteristic_length_EprimeGc_over_strength_squared_m"] * 1e6, "µm",
        "Comparison with intact ligament", MATLAB)
    add("V10 Workbench at 50 nm", "Support separation", None, state["support_separation_m"] * 1e9, "nm",
        "Archived conditional fixed-crack equilibrium", path)
    add("V10 Workbench at 50 nm", "Maximum projected crack opening", None,
        state["max_sampled_signed_crack_gap_m"] * 1e9, "nm", "Archived native displacement recovery", path)
    add("V10 Workbench at 50 nm", "Absolute conditional cavity pressure", None,
        state["conditional_native_absolute_pressure_Pa"] / 1e3, "kPa", "Archived coupled cavity", path)
    add("V10 Workbench at 50 nm", "Peak PMMA principal tensile stress", None,
        terminal["PMMA_gauss_principal_stress_Pa"]["max"] / 1e6, "MPa", "Archived native Gauss-point recovery", path)
    add("V10 Workbench at 50 nm", "Work–energy discrepancy", None,
        state["relative_work_energy_error"] * 100, "%", "Archived numerical check", path)
    add("V10 Workbench", "Strict unloaded all-set gap check", None, None, "",
        "Failed on a negative roundoff-scale unloaded gap", path)
    add("V10 Workbench", "First modified-Newton attempt", None, None, "",
        "Rejected at 12.5 nm. Full-Newton retry converged.", V10 / "G01_PMMA_MODIFIED_NEWTON_FAILURE.json")
    for quantity, reading in prior["Gate_6A_original"]["metrics"].items():
        add("Archived original Gate 6A", f"Full-patch pressure difference {quantity}", 5.0, reading * 100, "%",
            "Rejected", V10_DECISIONS)
    mesh = read(FLUENT / "REPORT.json")
    add("V11 Fluent mesh preparation", "Cells in matched fixture", 14981, mesh["mesh_cells"], "cells",
        "Exact original exterior retained", FLUENT / "REPORT.json")
    add("V11 Fluent mesh preparation", "Wall-aligned quadrilaterals", 0, mesh["wall_quadrilateral_cells"], "cells",
        "Local conformal remesh", FLUENT / "REPORT.json")
    add("V11 Fluent mesh preparation", "Analytical initialization liquid area", mesh["geometric_liquid_area_per_unit_depth_m2"],
        mesh["initialized_liquid_area_per_unit_depth_m2"], "m²", "Conservative offline initializer", FLUENT / "REPORT.json")
    add("V11 Fluent mesh preparation", "Minimum quadrilateral angle", None,
        mesh["minimum_corner_deg_quadrilaterals"], "deg", "Checked on generated mesh", FLUENT / "REPORT.json")
    old_fixture = V07 / "FLUENT_STATIC_VENT_MENISCUS/CASE/EXECUTION.json"
    old_readback = read(old_fixture)
    old_end = old_readback["endpoint"]
    old_continuity = old_readback["terminal"]["residuals"][0]
    for label, reference, observed, unit, check in (
        ("Scaled continuity residual", 1e-5, old_continuity, "scaled", "Original triangle baseline"),
        ("Left gas-to-liquid pressure jump", ml["meniscus_fixture_pressure_jump_Pa"],
         old_end["gas_minus_liquid_pressure_jumps_Pa"][0], "Pa", "Original triangle baseline"),
        ("Right gas-to-liquid pressure jump", ml["meniscus_fixture_pressure_jump_Pa"],
         old_end["gas_minus_liquid_pressure_jumps_Pa"][1], "Pa", "Original triangle baseline"),
        ("Relative RMS curvature error in interface cells", None,
         old_end["mixed_cell_curvature_abs_rms_relative"], "fraction", "Original triangle baseline"),
        ("Peak vent velocity", None, old_end["peak_vent_velocity_m_per_s"], "m/s", "Original triangle baseline"),
    ):
        add("V07 Fluent meniscus", label, reference, observed, unit, check, old_fixture)
    add("Fluent A03", "Last accepted checkpoint", 15.0, 15.0, "ns", "Preserved checkpoint",
        V10 / "FLUENT_V10_READ_ONLY_GATE.json")

    topology_path = HERE / "G01_COHESIVE_TOPOLOGY.json"
    if topology_path.is_file():
        topology = read(topology_path)
        band = next(item for item in topology["bounded_strips"] if item["facet_count"] == topology["cohesive_elements"])
        for label, reference, observed, unit in (
            ("Prospective epoxy-only cohesive facets", None, topology["cohesive_elements"], "facets"),
            ("Original crack-front node coverage", topology["initial_intact_shared_front_nodes"],
             topology["original_tip_nodes_allowed_to_open_only_through_cohesive_law"], "nodes"),
            ("Maximum planned initial cohesive-band advance", None, band["geometric_advance_max_um"], "µm"),
            ("Conservative separation from the PMMA solid", None,
             topology["conservative_x_clearance_to_pmma_solid_m"] * 1e6, "µm"),
        ):
            add("V11 G01 geometry", label, reference, observed, unit, "Prospective topology verified offline", topology_path)
    across_meshes = HERE / "G01_PROSPECTIVE_COHESIVE_PLANE.json"
    if across_meshes.is_file():
        for level, info in read(across_meshes)["levels"].items():
            add("V11 G01 geometry", f"{level} candidate faces inside nominal 5 µm band", None,
                info["selected_epoxy_face_count"], "facets", "Exact clipping and area differ by mesh", across_meshes)
    plane_traction = HERE / "G01_ARCHIVED_TRACTION_ON_PROSPECTIVE_PLANE.json"
    if plane_traction.is_file():
        traction = read(plane_traction)["states"][-1]
        add("V10 fields on V11 prospective plane", "Terminal sampled normal tensile peak", law["sigma_n_Pa"] / 1e6,
            traction["normal_tension_peak_one_side_Pa"] / 1e6, "MPa", "Fixed-crack field sampled on both sides", plane_traction)
        add("V10 fields on V11 prospective plane", "Terminal area-averaged signed plane traction", None,
            traction["signed_average_plane_normal_Pa"] / 1e6, "MPa", "Independent archived field readback", plane_traction)
        add("V10 fields on V11 prospective plane", "Terminal peak averaged shear traction", None,
            traction["peak_average_shear_Pa"] / 1e6, "MPa", "Independent archived field readback", plane_traction)
        add("V10 fields on V11 prospective plane", "One-sided normal traction jump RMS", None,
            traction["one_sided_normal_jump_RMS_Pa"] / 1e6, "MPa", "Recovery discrepancy", plane_traction)
    rejected_import = COHESIVE / "WORKBENCH_CONFIGURATION.log"
    if rejected_import.is_file():
        if "Traceback" in rejected_import.read_text(encoding="utf-8-sig"):
            add("V11 Workbench setup", "First INTER204 fixture import", None, None, "",
                "Import failed. Original setup preserved.", rejected_import)
    preview = HERE / "INTER204_VERIFICATION_02/MECHANICAL_PRE_SOLVE_RECEIPT.json"
    if preview.is_file():
        receipt = read(preview)
        if receipt["status"] == "PASS":
            add("V11 Workbench setup", "Quadratic solid elements registered in Mechanical", 2,
                receipt["elements_quadratic_SOLID187"], "elements", "Native solver preview verified", preview)
    g01_preview = HERE / "G01_COHESIVE_WORKBENCH/G01_MECHANICAL_PRE_SOLVE_RECEIPT.json"
    if g01_preview.is_file():
        receipt = read(g01_preview)
        assert receipt["status"] == "PASS" and receipt["verified_constitutive"]
        for label, key, unit in (
            ("Solid nodes in the native preview", "solid_nodes", "nodes"),
            ("Solid elements in the native preview", "solid_elements", "elements"),
            ("Unchanged PMMA elements", "projected_untouched_pmma_elements", "elements"),
            ("Cavity elements specified", "expected_cavity_elements", "elements"),
            ("Cohesive elements specified", "expected_matrix_inter204_elements", "elements"),
            ("Pressure–volume table rows", "preserved_PV_rows", "rows"),
        ):
            add("V11 G01 Workbench input", label, None, receipt[key], unit, "Native solver preview verified", g01_preview)
        if receipt.get("regenerated_Engineering_Data_UUIDs"):
            equal = receipt.get("physical_material_records_equal_to_V10")
            assert equal is True
            add("V11 G01 Workbench input", "Engineering Data source-model comparison", None, None, "",
                "Material records match V10 after parsing regenerated Workbench UUID metadata", g01_preview)
    for mechanical_guard in sorted(HERE.glob("INTER204_VERIFICATION_02/MECHANICAL_NATIVE_SOLVE*.log")):
        message = mechanical_guard.read_text(encoding="utf-8-sig")
        if "Shared resource guard stopped execution" in message:
            add("V11 Workbench setup", "INTER204 solve dispatch", None, None, "",
                "Blocked by the shared resource guard before solving", mechanical_guard)
    resource = HERE / "RESOURCE_GUARD_SCREEN_01.json"
    if resource.is_file():
        limits = read(resource)
        for label, name, requirement in (("Available RAM at first native launch check", "free_RAM_GiB", "required_RAM_GiB"),
                                          ("Available C: space at first native launch check", "free_C_GiB", "required_C_GiB")):
            add("V11 resource preflight", label, limits[requirement], limits[name], "GiB",
                "Blocked at first screen" if limits[name] < limits[requirement] else "Passed first screen", resource)

    results = sorted(HERE.glob("INTER204_VERIFICATION*/INTER204_NATIVE_LAW_VERIFICATION.json"))
    for result_path in results:
        plan = read(result_path.parent / "INTER204_VERIFICATION_PLAN.json")
        result = read(result_path)
        status = result["status"]
        thresholds = plan["frozen_verification"]
        for key, label, limit_key, unit in (
            ("native_saved_sets", "Saved sets", "expected_complete_substeps", "sets"),
            ("max_relative_normal_reaction_error_over_peak", "Maximum normal-reaction error / peak",
             "max_normal_reaction_error_over_peak", "fraction"),
            ("max_relative_residual_force_error_over_peak", "Maximum balance error / peak",
             "max_force_balance_error_over_peak", "fraction"),
            ("relative_total_energy_error", "Work integration relative error", "max_relative_total_energy_error", "fraction"),
            ("observed_fracture_work_J_m2", "Fracture work", None, "J/m²"),
        ):
            if key in result:
                reference = thresholds[limit_key] if limit_key else plan["normal_energy_J_per_m2"]
                add("V11 native INTER204 verification", label, reference, result[key], unit, status, result_path)
    if not results:
        add("V11 INTER204 verification", "Pure Mode I law verification", None, None, "",
            "Native result unavailable", COHESIVE / "INTER204_VERIFICATION_PLAN.json")
    else:
        for result_path in results:
            result = read(result_path)
            if "peak_native_traction_Pa" in result:
                add("V11 native INTER204 verification", "Peak tensile traction from reactions", law["sigma_n_Pa"] / 1e6,
                    result["peak_native_traction_Pa"] / 1e6, "MPa", result["status"], result_path)
            if "native_reaction_inferred_damage_at_half_opening" in result:
                add("V11 native INTER204 verification", "Damage at half opening inferred from native reactions", None,
                    result["native_reaction_inferred_damage_at_half_opening"], "fraction", "Constitutive fixture", result_path)

    if G01_RESULT.is_file():
        result = read(G01_RESULT)
        states = result["states"]
        assert states and result["decision"]
        status = ("Conditional 50 nm numerical screen"
                  if result["decision"] == "SCOPED_50NM_MODE_I_COHESIVE_NUMERICAL_SCREEN_PHYSICAL_ADMISSION_UNCHANGED"
                  else result["decision"])
        terminal = states[-1]
        add("V11 native G01 cohesive plane", "Saved Workbench states", None, len(states), "sets", status, G01_RESULT)
        for key, label, unit, scale in (
            ("conditional_native_absolute_pressure_Pa", "Terminal conditional absolute cavity pressure", "kPa", 1e-3),
            ("native_cavity_volume_change_m3", "Terminal cavity volume change", "m³", 1),
            ("native_minus_independent_EOS_pressure_Pa", "Terminal native-minus-independent equation-of-state pressure", "Pa", 1),
            ("maximum_gauss_normal_traction_Pa_reconstructed", "Terminal maximum Gauss normal traction reconstructed", "MPa", 1e-6),
            ("native_RST_max_element_nodal_normal_traction_Pa", "Terminal maximum RST element nodal normal traction", "MPa", 1e-6),
            ("native_max_element_nodal_normal_traction_Pa", "Terminal maximum ETABLE element nodal normal traction", "MPa", 1e-6),
            ("peak_opening_fraction", "Terminal opening upper bound relative to the cohesive peak", "fraction", 1),
            ("native_raw_damage_energy_max", "Terminal maximum raw native damage energy field", "native field", 1),
            ("relative_work_energy_error", "Terminal relative work–energy error", "fraction", 1),
            ("crack_face_sampled_opening_max_m", "Terminal maximum sampled crack-face opening", "nm", 1e9),
            ("maximum_solid_deformation_m", "Terminal maximum solid deformation", "nm", 1e9),
        ):
            value = terminal.get(key)
            if value is not None:
                add("V11 native G01 cohesive plane", label, None, value * scale, unit, status, G01_RESULT)
        comparison = result["comparison_terminal_V10"]
        archived_peak = native["terminal_interface_and_PMMA"]["PMMA_gauss_principal_stress_Pa"]["max"] / 1e6
        add("V11 native G01 cohesive plane", "Terminal peak PMMA principal tensile stress",
            archived_peak, comparison["shell_peak_principal_MPa"], "MPa", "Matched numerical scope", G01_RESULT)
        for check, outcome in result["checks"].items():
            if isinstance(outcome, bool):
                add("V11 native G01 cohesive plane", check.replace("_", " "), None, None, "",
                    "Pass" if outcome else "Failed", G01_RESULT)

    for attempt in sorted(FLUENT.glob("NATIVE_*/EXECUTION.json")):
        result = read(attempt)
        endpoint = result["endpoint"]
        scope = f"V11 Fluent {attempt.parent.name}"
        for index, label in enumerate(("Left", "Right")):
            reference = ml["meniscus_fixture_pressure_jump_Pa"]
            add(scope, f"{label} pressure-jump relative error", 0.05,
                endpoint["absolute_relative_jump_errors"][index], "fraction", result["fixture_decision"], attempt)
            add(scope, f"{label} gas-to-liquid pressure jump", reference,
                endpoint["gas_minus_liquid_pressure_jumps_Pa"][index], "Pa", "Native bulk medians", attempt)
        for region, value in result["relative_force_rms_changes"].items():
            add(scope, f"{region.replace('_', ' ')} relative force imbalance change", 0.0, value, "fraction",
                result["fixture_decision"], attempt)
        add(scope, "Relative RMS curvature error in interface cells", None,
            endpoint["mixed_cell_curvature_abs_rms_relative"], "fraction", result["fixture_decision"], attempt)
        add(scope, "Peak vent velocity", old_end["peak_vent_velocity_m_per_s"], endpoint["peak_vent_velocity_m_per_s"], "m/s",
            result["fixture_decision"], attempt)
        add(scope, "Scaled continuity residual", 1e-5, result["terminal"]["residuals"][0], "scaled",
            result["fixture_decision"], attempt)
        for name, value in result["checks"].items():
            add(scope, name.replace("_", " "), None, None, "", "Pass" if value else "Failed", attempt)
        phase_record = attempt.parent / "PHASE_FLUX_EVIDENCE.json"
        if phase_record.is_file():
            for phase, inventory in read(phase_record)["cell_balance"]["phases"].items():
                add(scope, f"{phase.title()} phase inventory per unit depth",
                    inventory["inventory_start_kg_m"], inventory["inventory_end_kg_m"], "kg/m",
                    "Two saved phase states", phase_record)
    projection_path = HERE / "FIXED_FORCE_PRESSURE_PROJECTION_V11.json"
    if projection_path.is_file():
        cases = read(projection_path)["cases"]
        old = {entry["wall_face_pressure_free"]: entry for entry in cases["V07_triangular"]["results"]}
        for entry in cases["V11_wall_quadrilateral"]["results"]:
            free = entry["wall_face_pressure_free"]
            wall = "free" if free else "pinned"
            add("V11 fixed-force projection", f"Irreducible pressure-force residual with wall pressure {wall}",
                old[free]["weighted_remainder_fraction"] * 100, entry["weighted_remainder_fraction"] * 100,
                "%", "Independent analytical arc-band operator check", projection_path)
    angle_path = HERE / "WALL_ANGLE_NATIVE_V11.json"
    if angle_path.is_file():
        fitted = read(angle_path)
        for name, arc in fitted["samples"]["new_native"]["arcs"].items():
            values = arc["whole_arc"]["wall_apparent_angles_deg"]
            for index, (_wall_y, value) in enumerate(sorted(values.items())):
                wall = ("lower", "upper")[index]
                add("V11 Fluent geometric readback", f"{name.title()} arc apparent angle at {wall} wall",
                    fitted["imposed_angle_deg"], value, "deg", "Whole-arc fit to native saved phase fractions", angle_path)

    for row in overlays.get("metrics", []):
        assert len(row) == len(rows[0])
        assert (ROOT / row[-1]).is_file(), row[-1]
        rows.append(row)
    formula = {"cell": f"D{formula_row}", "formula": f"=D{ratio_row}/C{ratio_row}", "expected": ratio}
    return rows, formula


def stage_rows(overlays):
    prior = read(V10 / "UNIFIED_VALIDATION_DATA.json")["stages"]
    rows = [list(row) for row in prior]
    rows[1][2:] = ["Verified in conditional scope",
                   "MATLAB R2026a verified the triangular Mode I law and calculated the stationary energy screening.",
                   evidence(MATLAB)]
    rows[3][3] = "All 240 case IDs and their evidence preserved. Four historical conditional structural solves."
    rows[4][2] = "Open global reference verified"
    rows[5][2] = "Stationary weighted windows only"
    rows[7][2:] = ["Physical growth blocked",
                   "Conditional matrix law prepared. Target constitutive calibration and local propagation admission remain open.",
                   evidence(MATERIAL)]
    rows[10][3:] = ["The independent static wall-aligned fixture retains the original geometry and phase inventory. A03 remains at 15 ns.",
                    evidence(FLUENT / "REPORT.json")]
    completed_fixtures = sorted(FLUENT.glob("NATIVE_*/EXECUTION.json"))
    if completed_fixtures:
        latest = completed_fixtures[-1]
        decision = read(latest)["fixture_decision"]
        statement = ("The latest wall-aligned fixture failed its frozen one-step checks. A03 remains at 15 ns."
                     if decision == "REJECTED_ONE_STEP_SCREEN" else
                     "The latest wall-aligned fixture passed its one-step screen. A03 remains at 15 ns pending transfer review.")
        rows[10][3:] = [statement, evidence(latest)]
    topology = HERE / "G01_COHESIVE_TOPOLOGY.json"
    if topology.is_file():
        rows[7][3:] = ["Mapped 211 prospective epoxy facets covering the original crack front. Target calibration and propagation admission remain open.",
                       evidence(topology)]
    fixtures = sorted(HERE.glob("INTER204_VERIFICATION*/INTER204_NATIVE_LAW_VERIFICATION.json"))
    if fixtures and read(fixtures[-1])["status"] == "PASS_NATIVE_ELEMENT_CONSTITUTIVE_FIXTURE":
        rows[7][2:] = ["Constitutive fixture passed. Physical growth blocked",
                       "The native pure Mode I element recovered the conditional traction law. G01 propagation and target material calibration remain open.",
                       evidence(fixtures[-1])]
    g01_preview = HERE / "G01_COHESIVE_WORKBENCH/G01_MECHANICAL_PRE_SOLVE_RECEIPT.json"
    if g01_preview.is_file():
        rows[7][3:] = ["The validated native Workbench preview includes a 211-facet epoxy strip, unchanged PMMA and the coupled cavity. Physical calibration remains open.",
                       evidence(g01_preview)]
    if G01_RESULT.is_file():
        rows[7][2:] = ["Conditional native study. Physical growth blocked",
                       "The Workbench cohesive-plane solve is evaluated against the frozen checks. Target calibration and physical propagation admission remain open.",
                       evidence(V11_ADMISSIONS if V11_ADMISSIONS.is_file() else G01_RESULT)]
    for key, values in overlays.get("stages", {}).items():
        stage = int(key)
        assert 1 <= stage <= 14 and len(values) == 3 and (ROOT / values[-1]).is_file()
        rows[stage][2:] = values
    assert [row[0] for row in rows[1:]] == list(range(1, 15))
    return rows


def material_rows():
    header, *rows = read(V10 / "UNIFIED_VALIDATION_DATA.json")["materials"]
    record = read(MATERIAL)
    source = record["epoxy_matrix_conditional_mode_I"]
    group = source["neat_resin_comparator"]
    doi = group["source"]
    locator = group["locator"]
    additions = [
        ["V11-01", "matrix", "Epoxy tensile strength proxy for peak mode I cohesive traction", source["normal_peak_traction_surrogate_Pa"],
         "Pa", "35–43 MPa", "CONDITIONAL_LAW_INPUT", locator, doi, "Same-batch comparator tensile test. Actual local separation peak remains unmeasured."],
        ["V11-02", "matrix", "Comparator mode I fracture resistance", source["plane_strain_GIc_J_m2"],
         "J/m²", "65.2108–92.5630 J/m²", "CONDITIONAL_LAW_INPUT", locator, doi, "Plane strain conversion with assumed ν = 0.35. Corners vary E and KIc."],
        ["V11-03", "matrix", "Opening at complete separation in conditional law", source["full_separation_gap_m"],
         "m", "3.033–5.289 µm", "DERIVED_CONDITIONAL", "Triangular traction area", evidence(MATLAB),
         "Required conditional numerical input. Derived from energy and tensile strength surrogate."],
    ]
    for row in (*rows, *additions):
        row[6] = row[6].replace("_", " ").capitalize()
    return [header, *rows, *additions]


def main(output, copy, supplement):
    registry, prior = prior_identity(copy=copy)
    overlays = read(supplement) if supplement else {}
    metrics, formula = validation_metrics(prior, overlays)
    result = {"metrics": metrics, "stages": stage_rows(overlays), "materials": material_rows(),
              "registry": registry, "comparison_formula": formula, "registry_sha256": EXPECTED_REGISTRY}
    with output.open("x", encoding="utf8") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"rows": {key: len(result[key])-1 for key in ("metrics","stages","materials","registry")},
                      "registry_sha256": EXPECTED_REGISTRY, "mode_i_sha256": sha(V10 / MODE_I),
                      "V10_decisions_sha256": sha(V10_DECISIONS)}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=HERE / "UNIFIED_VALIDATION_DATA.json")
    parser.add_argument("--copy-preserved", action="store_true")
    parser.add_argument("--supplement", type=Path, help="Optional additional evidence metrics and stage decisions")
    parser.add_argument("--verify-prior", action="store_true", help="Check or copy the registry and authorization only")
    args = parser.parse_args()
    if args.verify_prior:
        registry, _ = prior_identity(copy=args.copy_preserved)
        print(json.dumps({"unique_ids": len(registry)-1, "registry_sha256": sha(V10/REGISTRY),
                          "mode_i_sha256": sha(V10/MODE_I), "V10_decisions_sha256": sha(V10_DECISIONS)}))
    else:
        main(args.output, args.copy_preserved, args.supplement)
