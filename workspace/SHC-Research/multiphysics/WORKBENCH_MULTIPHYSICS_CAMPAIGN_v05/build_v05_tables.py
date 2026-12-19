"""Collect measured V05 outcomes and retain all historical candidate statuses."""
import csv
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
V04 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04")
REGISTRY_SHA = "ce6951fa6debd727936a77cdff116b1b76745c411532f6796a4a3d47aaf7dea3"


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(name, data, refresh):
    with (HERE/name).open("w" if refresh else "x", encoding="utf8") as out:
        json.dump(data, out, ensure_ascii=False, indent=2)


def main(refresh):
    inherited = load(V04/"WORKBOOK_INPUT.json")
    gate = load(V04/"SCIENTIFIC_ADMISSION_STATUS.json")
    old_registry = V04/"UPDATED_240_CASE_REGISTRY.csv"
    raw = old_registry.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == REGISTRY_SHA
    with old_registry.open(encoding="utf-8-sig", newline="") as source:
        registry = list(csv.reader(source))
    assert registry == inherited["registry"]
    assert len({row[0] for row in registry[1:]}) == 240
    evidence_path = HERE/"G01_L1_NATIVE_AREA.json"
    area = load(evidence_path) if evidence_path.is_file() else None
    fronts = load(HERE/"G01_ALONG_FRONT_WINDOW_SUMMARY.json")
    config = load(HERE/"G01_CONFIG_BALANCE.json")
    fluid = load(HERE/"FLUENT_V05_ADMISSION.json")
    mat = load(HERE/"MATLAB_V05_RESULTS.json")
    status = inherited["stages"]
    mechanical = "PASS_IN_NUMERICAL_SCOPE" if area and area["stationary_window_diagnostic"]=="PASS" else "CONDITIONAL"
    changes = {
        1:["VERIFIED_IN_SCOPE","MATLAB MCP checked finite-area energy partition, saved works and planar capillary pressure.",
           "MATLAB_V05_RESULTS.json"],
        2:["CONDITIONAL","Original 1.5 GPa sealed coupled G01 model. Paired static perturbation evidence is specific to Mode I.",
           "G01_L1_AREA_PLAN.json"],
        3:["VERIFIED_IN_SCOPE","Source and output SHA-256, native project archive and 240 case records.",
           "NATIVE_MANIFEST.json"],
        5:[("G01 WINDOW VERIFIED IN SCOPE" if mechanical=="PASS_IN_NUMERICAL_SCOPE" else "G01 WINDOW CONDITIONAL"),
           "Discrete shape derivative and weak face equilibrium. Pointwise front stresses remain unresolved.",
           "G01_ALONG_FRONT_WINDOW_SUMMARY.json"],
        6:["MODE_I_PROPOSED_NOT_APPROVED","Open saved-state formulation and stationary windowed fracture checks. Original Gate 6A rejected.",
           "SCIENTIFIC_ADMISSION_STATUS.json"],
        7:["BLOCKED","Physical fracture initiation requires matched epoxy calibration and approval.",
           "MATLAB_EPOXY_FRACTURE_PROVENANCE.md"],
        10:["PRESCRIBED_OPENING_ONLY",fluid["stage10_summary"],"FLUENT_V05_ADMISSION.json"],
        11:["PRESCRIBED_OPENING_ONLY","Independent prescribed-aperture and circular-interface studies. G01 remains sealed.",
            "FLUENT_V05_ADMISSION.json"],
    }
    for row, values in changes.items():
        status[row][2:] = values
    status[4][-1] = "multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v03/FRACTURE_3D_OPEN_REFERENCE/SUMMARY.json"
    gate["G01_Mode_I_saved_opening"]["evidence"] = "multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04/G01_PHYSICAL_GAP_HISTORY.json"
    rows = [["Quantity","Evidence and scope","Calculated","Units","Reference or limit","Decision"],
            ["G01 L0 stationary energy release","Rechecked by MATLAB MCP",
             mat["G01_energy_partition"]["total_G_J_m2"],"J/m²",None,"Verified in scope"],
            ["G01 L0 sealed-liquid energy contribution","MATLAB independent energy partition",
             mat["G01_energy_partition"]["core_G_J_m2"],"J/m²",None,"Numerical contribution"],
            ["Fine primary window max mesh change","Center positions ±120 µm, radial 5.25 µm",
             fronts["max_refinement_change_fraction_primary_R5p25"],"fraction",.05,"Mesh sensitivity"],
            ["Fine window maximum radial sensitivity","All evaluated interior front windows",
             fronts["max_L1_radial_spread_fraction"],"fraction",None,"Mesh sensitivity"],
            ["L1 free-node force residual at crack","Maximum weak residual from native fields",
             load(HERE/"G01_LOCAL_FRACTURE_DIAGNOSTICS.json")["mesh"]["1"]["weak_equilibrium"]["max_weak_residual_N"],
             "N",None,"Weak equilibrium"],
            ["Peak discrete balance closure difference","Elementwise configurational equation",
             config["max_identity_residual_J_m2"],"J/m²",None,"Algebraic check"]]
    if area:
        for entry in area["matches"]:
            rows.append([f"Native L1 energy release, ±{entry['advance_nm']:.0f} nm",
                         "Central window, measured crack-area difference",entry["native_stationary_window_G_J_m2"],
                         "J/m²",entry["fixed_field_G_J_m2"],area["stationary_window_diagnostic"]])
        rows.append(["L1 amplitude sensitivity","Re-equilibrated area differences",
                     area["amplitude_relative_difference"],"fraction",.05,
                     area["stationary_window_diagnostic"]])
    for entry in fluid["comparison_rows"]:
        rows.append(entry)
    gate["stages"] = status[1:]
    gate["G01_Mode_I_local_fracture"] = {
        "stationary_window_outcome":mechanical,
        "supported_quantity":"Window-weighted elastic energy release for the specified stationary G01 Mode I analysis",
        "pointwise_front_and_cavity_interface":"UNQUALIFIED",
        "prescribed_re_equilibrated_V05_solves":len(area["cases"]) if area else 0,
        "evidence":[p for p in [evidence_path.name if area else None, "G01_ALONG_FRONT_WINDOW_SUMMARY.json",
                                "G01_CONFIG_BALANCE.json"] if p],
        "scientific_dependencies":["Explicit revised methodology approval", "Target fracture calibration for Stage 7"],
    }
    gate["G01_opening_application_6D"] = "PROPOSED_NOT_APPROVED"
    gate["independent_A03"] = fluid["A03"]
    gate["independent_static_capillary"] = fluid["circle"]
    save("WORKBOOK_INPUT.json", dict(stages=status, metrics=rows, registry=registry),refresh)
    save("SCIENTIFIC_ADMISSION_STATUS.json",gate,refresh)
    if refresh:
        assert (HERE/old_registry.name).read_bytes() == raw
    else:
        with (HERE/old_registry.name).open("xb") as out:
            out.write(raw)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--refresh",action="store_true")
    main(cli.parse_args().refresh)
