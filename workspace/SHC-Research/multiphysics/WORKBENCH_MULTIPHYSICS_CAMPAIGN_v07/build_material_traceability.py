"""Build the V07 material audit from historical native and literature evidence."""

import csv
import hashlib
import json
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
V06 = ROOT / "multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v06"
NATIVE = ROOT / "multiphysics/v20261115_02/runs/G01_C01_M1/L0_A03"
ENGINEERING = ROOT / "research/engineering/v20261106_01"
PARAMETERS = ENGINEERING / "PARAMETER_EVIDENCE_REGISTER.csv"
FLUID = ENGINEERING / "FLUENT_MATERIAL_PROPERTY_REGISTER.csv"
PHASE11 = ROOT / "research/phase11/v20261106_desktop_02"
FORMULATION = ROOT / "config/matlab18_target_inputs.template.json"
MATDB = ROOT / "materials/candidates.json"
WB_MATERIALS = V06 / "G01_Mode_I_V06_files/dp0/SYS-6/ENGD/EngineeringData.xml"
EXTRACTS = ROOT / "imports/analytical-9e20085dd0f6/research/PAPER_BY_PAPER_EXTRACTION"
F22 = EXTRACTS / "F22_B_JMSC.0000016173.73733.dc.pdf.md"
F26 = EXTRACTS / "F26_la0c00399.pdf.md"
COMPARE = "https://doi.org/10.1023/B:JMSC.0000016173.73733.dc"
FLUID_MODEL = "https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_mat/fluidmat.html"
SHELL_STUDY = "https://doi.org/10.1021/acs.langmuir.0c00399"
SHELL_DCPD = "https://www.shell.com/content/dam/shell/assets/en/business-functions/product/chemical/documents/v1/chs-dicyclopentadiene-94-pct-rev-7.pdf"


def json_read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def verify_inputs():
    deck = NATIVE / "model.inp"
    parameters = json_read(NATIVE / "input.json")
    assert parameters["deck_sha256"] == digest(deck)
    assert parameters["case_id"] == "G01_C01_M1"
    assert "ASSUMED_CONDITIONAL" in parameters["properties_status"]
    model = deck.read_text(encoding="ascii")
    for line in ("ET,1,SOLID187", "ET,2,HSFLD242", "TB,FLUID,3,,,,LIQUID",
                 "TBDATA,1,1.5000000000000000e+09,0,970",
                 "MP,EX,1,3.4e9", "MP,PRXY,1,.35", "MP,EX,2,3.12e9", "MP,PRXY,2,.37"):
        assert re.search(r"(?m)^" + re.escape(line) + "$", model), line
    assert not re.search(r"(?mi)^(?:IC,[^,\n]+,HDSP\b|TB,(?:CZM|DMGI|DMGE|CGCR|CRKI)\b)", model)
    wb = ET.parse(WB_MATERIALS)
    details = {d.findtext("Name"): d for d in wb.iter("BulkDetails")}
    for material, expected in (("MAT1 (Setup5, File1)", (3.4e9, .35)),
                               ("MAT2 (Setup5, File1)", (3.12e9, .37))):
        values = {item.get("parameter"): item.findtext("Data")
                  for item in details[material].iter("ParameterValue")}
        assert tuple(float(values[key]) for key in ("pa16", "pa19")) == expected
    target = json_read(FORMULATION)
    assert target["enabled"] is False and target["formulation"]["id"] is None
    assert all(entry["value"] is None for entry in json_read(MATDB))
    source_lines = F22.read_text(encoding="utf-8-sig")
    for term in ("0.55±0.04", "3.4±0.1", "39±4", "1160", "190±30", "12 pph"):
        assert term in source_lines.replace(" ± ", "±"), term
    assert len(list(EXTRACTS.glob("F*.pdf.md"))) == 39
    return parameters


def add(rows, material, property_name, value, unit, status, locator, source,
        applicability, uncertainty, low=None, high=None, reference=None):
    rows.append({
        "material_or_configuration": material, "property": property_name, "value": value,
        "low_reference_value": low, "high_reference_value": high, "unit": unit,
        "evidence_status": status, "local_source": source.relative_to(ROOT).as_posix(),
        "source_locator": locator, "public_reference": reference, "sha256": digest(source),
        "applicability": applicability, "uncertainty": uncertainty,
    })


def database():
    rows = []
    model = NATIVE / "model.inp"
    native, open_, assumption = "assignment verified", "target measurement missing", "historical fixture"
    comparator = "published comparator"
    unknown = "Target composition or batch uncertainty unmeasured"
    for name in ("matrix resin", "matrix hardener and ratio", "cure schedule and state",
                 "core grade and composition", "catalyst identity loading and location"):
        add(rows, "G01 formulation", name, None, None, open_, "formulation", FORMULATION,
            "Target configuration disabled and its formulation ID is null", unknown)
    add(rows, "G01 epoxy", "Young modulus", 3.4e9, "Pa", native, "MP EX material 1", model,
        "Generic isotropic matrix", unknown)
    add(rows, "G01 epoxy", "Poisson ratio", .35, "1", native, "MP PRXY material 1", model,
        "Generic isotropic matrix", unknown)
    for name, units, requirement in (
        ("ultimate tensile stress", "Pa", "Matched tension curve with modulus and ultimate stress"),
        ("yield or damage initiation", "Pa", "Determine constitutive regime from matched tests"),
        ("cohesive peak normal traction", "Pa", "Identify from independently constrained traction-separation data"),
        ("cohesive law onset and evolution", None, "Calibrate initial stiffness strength and softening independently"),
    ):
        add(rows, "G01 epoxy", name, None, units, open_, "target status and transfer approval",
            PARAMETERS, requirement, unknown)
    add(rows, "G01 epoxy", "Mode I toughness", .55e6, "Pa m^0.5", assumption, "matrixKIc",
        PARAMETERS, "Historical assumed value requires target precracked data", unknown)
    add(rows, "G01 epoxy", "Mode I fracture energy", 78.0716911764706, "J/m^2", assumption, "virginGIc",
        PARAMETERS, "Derived plane-strain screening value using assumed toughness E and nu", unknown)
    add(rows, "G01 shell", "material identity", "PMMA", None, assumption, "formulation.shell", FORMULATION,
        "Nominal polymer family", "Grade process and defects unmeasured")
    add(rows, "G01 shell", "Young modulus", 3.12e9, "Pa", native, "MP EX material 2", model,
        "Assigned elasticity consistent with a different-core comparator", unknown)
    add(rows, "G01 shell", "Poisson ratio", .37, "1", native, "MP PRXY material 2", model,
        "Assigned elasticity consistent with a different-core comparator", unknown)
    add(rows, "PMMA and n-octadecane comparator", "Young modulus", 3.12e9, "Pa", comparator,
        "Peng p. 5181 and Figure 5", F26, "Different core size and processing conditions",
        "Target transfer unquantified", reference=SHELL_STUDY)
    add(rows, "G01 shell", "Weibull stress scale", 120e6, "Pa", assumption, "sigma0", PARAMETERS,
        "Archival sensitivity centre only", "No matched Weibull distribution or reference-volume fit")
    add(rows, "G01 shell", "Weibull shape parameter", 4, "1", assumption, "weibullM", PARAMETERS,
        "Archival sensitivity centre only", "No matched Weibull distribution or reference-volume fit")
    for name, units in (("stress to damage or failure", "Pa"), ("fracture energy", "J/m^2")):
        add(rows, "G01 shell", name, None, units, open_, "shell characterization",
            PHASE11 / "SHELL_CHARACTERIZATION_PROTOCOL.md", "Paired failure and geometry tests needed", unknown)
    for name, units in (("peak normal and shear traction", "Pa"), ("mode-dependent fracture energy", "J/m^2")):
        add(rows, "G01 epoxy and PMMA interface", name, None, units, open_, "Interfaces cohesive law",
            ENGINEERING / "ANSYS_STRUCTURAL_MATERIAL_REGISTER.csv", "Conformal bonded interface in intact model",
            "Strength and fracture law unknown")
    add(rows, "G01 liquid cavity", "bulk modulus", 1.5e9, "Pa", native, "TB FLUID LIQUID C1",
        model, "HSFLD242 sealed hydrostatic compressibility", unknown, reference=FLUID_MODEL)
    add(rows, "G01 liquid cavity", "thermal expansion coefficient", 0, "K^-1", native,
        "TB FLUID LIQUID C2", model, "No thermal contribution to this fixture", unknown, reference=FLUID_MODEL)
    add(rows, "G01 liquid cavity", "initial density", 970, "kg/m^3", native,
        "TB FLUID LIQUID C3", model, "Native model density", unknown, reference=FLUID_MODEL)
    add(rows, "G01 liquid cavity", "analytical fixture density", 980, "kg/m^3", assumption,
        "coreRho", PARAMETERS, "Separate ProjectConfig fixture", unknown)
    for name in ("absolute initial pressure", "vapor pressure or cavitation onset"):
        add(rows, "G01 liquid cavity", name, None, "Pa", open_, "DCPD core initial absolute pressure",
            ENGINEERING / "ANSYS_STRUCTURAL_MATERIAL_REGISTER.csv",
            "Pressure change alone cannot establish the liquid-state limit", unknown)
    add(rows, "Proposed healing agent", "chemical identity", "DCPD", None, assumption,
        "formulation.proposed_core", FORMULATION, "Proposed chemistry for material screening", unknown)
    add(rows, "DCPD transport fixture", "dynamic viscosity", .008, "Pa s", assumption,
        "DCPD viscosity", FLUID, "Frozen fixture only", unknown)
    add(rows, "DCPD transport fixture", "surface tension", .032, "N/m", assumption,
        "DCPD/gas surface tension", FLUID, "Frozen fixture only", unknown)
    add(rows, "DCPD transport fixture", "wall contact angle", 25, "deg", assumption,
        "DCPD/epoxy contact angle", FLUID, "Engineering registry fixture independent of A03",
        "No target advancing and receding angles")
    add(rows, "Shell DCPD 94 reference", "dynamic viscosity at 20 C", .004, "Pa s", comparator,
        "printed page 2", PHASE11 / "sources/Shell_DCPD94_rev7.pdf",
        "Specific commercial grade and temperature only", "Target blend and temperature unmeasured",
        reference=SHELL_DCPD)
    add(rows, "G01 curing", "catalyst and reaction kinetics", None, None, open_, "phase13", FORMULATION,
        "Target cure and gelation experiments required", unknown)
    material = "Brown neat EPON 828 and Ancamine DETA"
    for name, value, low, high, units in (
        ("Young modulus", 3.4e9, 3.3e9, 3.5e9, "Pa"),
        ("Mode I toughness", .55e6, .51e6, .59e6, "Pa m^0.5"),
        ("ultimate stress", 39e6, 35e6, 43e6, "Pa"),
        ("density", 1160, None, None, "kg/m^3"),
        ("hardener per 100 parts epoxy resin", 12, None, None, "pph"),
        ("room-temperature cure duration", 24, None, None, "h"),
        ("30 C cure duration", 24, None, None, "h"),
        ("fracture test displacement rate", 5, None, None, "um/s"),
    ):
        add(rows, material, name, value, units, comparator, "Tables I and II, Sections 2.1 and 2.2", F22,
            "Measured or reported EPON 828 and DETA system. Ultimate stress screens only",
            "Published bounds are a sensitivity input. Target transfer unverified",
            low, high, COMPARE)
    add(rows, "Brown capsule composite", "urea-formaldehyde shell thickness", 190, "nm", comparator,
        "Table I", F22, "DCPD-filled UF capsules differ from G01 nominal PMMA", "Published ±30 nm",
        160, 220, COMPARE)
    return rows


def main():
    parameters = verify_inputs()
    rows = database()
    with (HERE / "MATERIAL_PROPERTY_TRACEABILITY.csv").open("x", newline="", encoding="utf-8") as f:
        table = csv.DictWriter(f, fieldnames=list(rows[0]))
        table.writeheader()
        table.writerows(rows)
    g_ref = json_read(V06 / "MODE_I_NUMERICAL_ADMISSION.json")["stationary_center_window_G_J_m2"]
    p_ref = json_read(NATIVE / "metrics.json")["pressure_Pa"]
    gcrit = [(k ** 2 * (1 - .35 ** 2) / E) for k in (.51e6, .59e6) for E in (3.3e9, 3.5e9)]
    screening = {
        "case": parameters["case_id"],
        "target_material_calibrated": False,
        "coarse_native_cavity_increment_at_10nm_Pa": p_ref,
        "fine_stationary_window_energy_at_10nm_J_m2": g_ref,
        "assumed_initial_pressure_example_Pa": 101325,
        "zero_absolute_pressure_under_example_and_linear_scaling_nm": -101325 / p_ref * 10,
        "diagnostic_pressure_examples": [
            {"support_separation_nm": u, "linearized_increment_Pa": p_ref * u / 10,
             "example_absolute_pressure_Pa": 101325 + p_ref * u / 10}
            for u in (10, 15, 20, 25, 30)
        ],
        "comparator_plane_strain_resistance_envelope_J_m2": [min(gcrit), max(gcrit)],
        "formal_comparator_fracture_displacement_um": [0.01 * math.sqrt(min(gcrit) / g_ref),
                                                      0.01 * math.sqrt(max(gcrit) / g_ref)],
        "experimental_uncertainty": "The comparator extrema are independent sensitivity bounds. Target material properties and vapor pressure are unknown.",
        "source_sha256": {p.relative_to(ROOT).as_posix(): digest(p)
                          for p in (NATIVE / "model.inp", NATIVE / "input.json", NATIVE / "metrics.json",
                                    WB_MATERIALS, F22, FORMULATION, MATDB, PARAMETERS,
                                    V06 / "MODE_I_NUMERICAL_ADMISSION.json")},
    }
    with (HERE / "MATERIAL_SCREENING_BASIS.json").open("x", encoding="utf-8") as f:
        json.dump(screening, f, indent=2)
        f.write("\n")
    print(f"Verified native assignments and archived comparator. Wrote {len(rows)} traceability rows.")


if __name__ == "__main__":
    main()
