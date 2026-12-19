"""Build the V04 evidence views and preserve the original registry byte for byte."""
import csv
import argparse
import hashlib
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v03")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(name, data, refresh):
    with (HERE / name).open("w" if refresh else "x", encoding="utf-8") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)


def main(refresh):
    old = read(PREVIOUS / "WORKBOOK_INPUT.json")
    mat = read(HERE / "MATLAB_V04_RESULTS.json")
    gap = read(HERE / "G01_PHYSICAL_GAP_HISTORY.json")
    native = read(HERE / "MECH_NATIVE_POSTPROCESS_SOLID_NODES.json")
    j = read(HERE / "G01_LOCAL_DOMAIN_J.json")
    area_path = HERE / "G01_NATIVE_AREA_CROSSCHECK.json"
    area = read(area_path) if area_path.is_file() else None
    fluid = read(HERE / "A03_INTERFACE_CORRECTION.json")
    static_dir = HERE / "A03_STATIC_INTERFACE_02"
    static = read(static_dir / "EXECUTION.json")
    static_plan = read(static_dir / "PLAN.json")
    final = native["states"][-1]
    rows = old["stages"]
    updates = {
        1: ["VERIFIED_IN_SCOPE", "MATLAB independently reproduced G01 cavity pressure from native geometry and displacements.",
            "MATLAB_V04_RESULTS.json"],
        2: ["CONDITIONAL", "Actual G01 SOLID187 and HSFLD242 load-path solve. Four saved states and intact ligament.",
            "MECH_NATIVE_POSTPROCESS_SOLID_NODES.json"],
        3: ["VERIFIED_IN_SCOPE", "Registry parity, exact native paths and SHA-256, portable evidence package.",
            "NATIVE_MANIFEST.json"],
        5: ["HOMOGENEOUS_ONLY_QUALIFIED", "Epoxy-only local domain integrals transferred to G01 for diagnostics.",
            "G01_LOCAL_DOMAIN_J.json"],
        6: ["MODE_I_OPENING_VERIFIED_IN_SCOPE", "Saved-state nonpenetration verified. Original gate rejected. Revised method and local fracture approval pending.",
            "SCIENTIFIC_ADMISSION_STATUS.json"],
        7: ["BLOCKED", "Prescribed area check only. Local fracture discretization and propagation data required.",
            "G01_NATIVE_AREA_PLAN.json"],
        10: ["PRESCRIBED_OPENING_ONLY", "Both 16.5 ns trials failed. Separate static pressure jump differs by 9.89%. Last A03 qualified time 15 ns.",
             "A03_INTERFACE_CORRECTION.json"],
        11: ["PRESCRIBED_OPENING_ONLY", "Zero net liquid flux at the two outlets in both diagnostic trials. Ideal slit references retained.",
             "MATLAB_A03_CONDITIONAL_SLIT.csv"],
    }
    for i, update in updates.items():
        rows[i][2:] = update
    registry = PREVIOUS / "UPDATED_240_CASE_REGISTRY.csv"
    expected = "ce6951fa6debd727936a77cdff116b1b76745c411532f6796a4a3d47aaf7dea3"
    assert hashlib.sha256(registry.read_bytes()).hexdigest() == expected
    with registry.open(encoding="utf-8-sig", newline="") as stream:
        records = list(csv.reader(stream))
    assert len(records) == 241 and len({row[0] for row in records[1:]}) == 240
    if refresh:
        assert (HERE / registry.name).read_bytes() == registry.read_bytes()
    else:
        with (HERE / registry.name).open("xb") as out, registry.open("rb") as source:
            shutil.copyfileobj(source, out)
    assert records == old["registry"]

    metrics = [["Quantity", "Evidence and scope", "Calculated", "Units", "Reference or limit", "Decision"]]
    cavity = mat["G01_native_geometry_cavity_checks"]
    for item in cavity:
        metrics.append([f"Core pressure L{item['level']}", "MATLAB cavity-volume first variation",
                        item["pressure_from_first_variation_Pa"], "Pa", item["native_pressure_Pa"], "Constitutive check"])
    with (HERE / "G01_VIRTUAL_CRACK_AREA.csv").open(encoding="utf8", newline="") as stream:
        fixed_area = next(row for row in csv.DictReader(stream) if row["mesh_level"] == "0"
                          and float(row["advance_amplitude_m"]) == 2e-7)
    metrics.extend([
        ["Terminal G01 opening", "L0 independent projected normal gap", gap["saved_set_history"][-1]["physical_sample_normal_max_m"],
         "m", None, "Verified at saved set"],
        ["L0/L1 projected opening difference", "Relative RMS on the same physical points",
         gap["common_projected_mesh_comparison"]["relative_rms_change"], "fraction", None, "Mesh sensitivity"],
        ["Terminal reaction work difference", "Energy includes sealed cavity storage",
         final["relative_work_energy_difference"], "fraction", None, "Consistency check"],
        ["Local J at front center", "L0 center, R = 5.25 µm, axial half-width 25 µm", j["z0_25um_profiles"][3]["J_order7_J_m2"],
         "J/m²", j["z0_25um_profiles"][7]["J_order7_J_m2"], "Diagnostic"],
        ["Fixed-field finite area", "L0 center, ±0.2 µm", float(fixed_area["negative_energy_derivative_J_m2"]),
         "J/m²", None, "Diagnostic"],
    ])
    if area:
        metrics.append(["Re-equilibrated finite area", "Native L0 Workbench derivative, ±0.2 µm",
                        area["re_equilibrated_native_G_J_m2"], "J/m²", area["fixed_field_FEM_G_J_m2"],
                        area["frozen_internal_diagnostic_outcome"]])
    metrics.extend([
        ["16.5 ns CSS continuity", "Native scaled value at 400 nonlinear iterations",
         fluid["css"]["native_terminal"]["residuals"][0], "scaled", fluid["screen"], "Fail"],
        ["16.5 ns CSF continuity", "Native scaled value at 2400 nonlinear iterations",
         fluid["baseline_more_iterations"]["native_terminal"]["residuals"][0], "scaled", fluid["screen"], "Fail"],
        ["A03 mass defect near gas vent", "Cell storage plus face flux, 2 µm neighborhood",
         fluid["css"]["regions"]["vent_near_interface"]["region_fraction_of_l1_mass_defect"], "fraction", None, "Localized"],
        ["A03 last admissible restart", "Accepted native checkpoint from V02", fluid["last_qualified_time_s"],
         "s", None, "Retain"],
        ["Static circular interface continuity", "Separate 30 µm circular patch in the A03 mesh",
         static["native"]["residuals"][0], "scaled", static_plan["continuity_limit"], "Pass"],
        ["Static circular pressure jump", "One 1.5 ns step. Ref = 2D σ/R.",
         static["terminal"]["pressure_jump_Pa"], "Pa", static_plan["pressure_jump_ref_Pa"], "Fail"],
    ])
    save("WORKBOOK_INPUT.json", {"stages": rows, "metrics": metrics, "registry": records}, refresh)
    save("SCIENTIFIC_ADMISSION_STATUS.json", {
        "Gate_6A_original": "REJECTED", "Gate_6A_revised": "PROPOSED_NOT_APPROVED",
        "G01_Mode_I_saved_opening": {"status": "NUMERICALLY_VERIFIED_IN_SCOPE",
                                    "states": [.25,.5,.75,1.], "evidence": "G01_PHYSICAL_GAP_HISTORY.json",
                                    "scope": "Piecewise-linear interpolation certified separately. Unsaved nonlinear states are unobserved."},
        "G01_Mode_I_local_fracture": {"status": "CONDITIONAL",
                                      "evidence": ["G01_LOCAL_DOMAIN_J.json", "G01_VIRTUAL_CRACK_AREA.csv"] +
                                                  ([area_path.name] if area else []),
                                      "reason": "Recovered crack-face stress traction and local resolution uncertainty. No independently frozen heterogeneous convergence."},
        "G01_opening_application_6D": "PENDING_SCIENTIFIC_APPROVAL",
        "G01_Mode_II_III_mixed": "BLOCKED_ACTIVE_CONTACT_FRACTURE",
        "G01_stage_7_propagation": "BLOCKED", "G01_rupture": "BLOCKED",
        "G01_core_to_crack": "INTACT_LIGAMENT_DISCONNECTED", "G01_production_CFD": "BLOCKED",
        "independent_A03": {"status": "REJECTED_16P5_NS", "qualified_end_time_s": 15e-9,
                            "evidence": "A03_INTERFACE_CORRECTION.json"},
        "independent_static_capillary": {"status":"PRESSURE_ACCURACY_REJECTED",
                                         "evidence":"A03_STATIC_INTERFACE_02/EXECUTION.json"},
        "counts": {"candidates": 240, "conditional_capsule_structural_identities": 4,
                   "physically_fracture_qualified": 0, "ruptured": 0, "connected": 0,
                   "production_CFD_admitted": 0, "production_Fluent_completed": 0,
                   "experimental_validation": 0},
        "stages": rows[1:],
    }, refresh)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true")
    main(parser.parse_args().refresh)
