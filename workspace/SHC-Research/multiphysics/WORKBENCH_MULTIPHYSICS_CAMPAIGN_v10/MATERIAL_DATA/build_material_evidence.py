
"""Build the V10 material ledger for the existing G01 epoxy/PMMA project."""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CONFIG = ROOT / "config/matlab18_target_inputs.template.json"
PRIOR = ROOT / "multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09"
PENG = ROOT / "imports/analytical-9e20085dd0f6/research/PAPER_BY_PAPER_EXTRACTION/F26_la0c00399.pdf.md"
CORPUS = ROOT / "research/literature/v20261108_corpus_01/PARAMETER_EVIDENCE_REGISTER.csv"
SHELL_SUPPLIER_PDF = ROOT / "research/phase11/v20261106_desktop_02/sources/Shell_DCPD94_rev7.pdf"

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def native_pin(path):
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path), "bytes": path.stat().st_size}

config = load(CONFIG)
declared = config["formulation"]
assert declared["matrix"] == "epoxy" and declared["shell"] == "PMMA" and declared["proposed_core"] == "DCPD"
assert not config["enabled"]
assert declared["DCPD_grade_and_composition"] is None and declared["catalyst_identity_generation_loading_location"] is None
prior_material_file = PRIOR / "MATERIAL_FRACTURE/MATERIAL_REFERENCE_V09.json"
prior = load(prior_material_file)["G01_actual_records"]
assert prior["nominal_shell_family"] == "PMMA" and prior["core_bulk_assignment_Pa"] == 1.5e9
assert prior["shell_modulus_assignment_Pa"] == 3.12e9 and prior["shell_poisson_assignment"] == 0.37
assert prior["physical_matrix_identity"] is None and prior["physical_cure"] is None
assert sha(PENG) == "d3c0b84005d89b042c04e7bbb74a9ed57f23bac7e5373b97d3e11d22c0f9351a"
assert sha(SHELL_SUPPLIER_PDF) == "9f5eb51460c4f97d78333130aa0d55d260fc2e6f9e72d0f8d43649e61a9a58f2"

peng = "https://doi.org/10.1021/acs.langmuir.0c00399"
ahangaran = "https://pure.rug.nl/ws/files/52733603/1_s2.0_S0142941817311935_main.pdf"
talebi = "https://www.mdpi.com/2073-4360/15/11/2454"
damage = "https://www.mdpi.com/2073-4360/16/23/3304"
sun = "https://doi.org/10.1016/j.ijmecsci.2022.108053"
aranda = "https://idus.us.es/server/api/core/bitstreams/eacb34b3-f05d-400c-ae98-795aea0f7db5/content"
zweifel = "https://irf.fhnw.ch/bitstream/handle/11654/34523/Investigation_of_the_interphase_mechanisms_and_welding_behaviour_of_fast-curing_epoxy_based_composites_with_co-cured_thermoplastic_boundary_layers.pdf?isAllowed=y&sequence=2"
shell_supplier = "https://www.shell.com/content/dam/shell/assets/en/business-functions/product/chemical/documents/v1/chs-dicyclopentadiene-94-pct-rev-7.pdf"
constable = "https://www.pse.umass.edu/sites/default/files/coughlin/documents/EBC-JPSB-2003-1323.pdf"
brown = "https://doi.org/10.1023/B:JMSC.0000016173.73733.dc"
matrix_G_low = 0.51e6 ** 2 * (1 - 0.35**2) / 3.5e9
matrix_G_high = 0.59e6 ** 2 * (1 - 0.35**2) / 3.3e9
G_plane_strain = (1 - 0.4**2) * (1.62e6)**2 / 2.45e9
G_plane_stress = (1.62e6)**2 / 2.45e9
bulk_elastic_break_strain = 53.5e6 / 2.45e9
screening_length = (1.62e6 / 53.5e6)**2
equivalent_sound_speed = math.sqrt(1.5e9/970)
headers = ("id", "domain", "quantity", "value", "unit", "reported_spread_or_range", "classification",
           "source_locator", "source", "use_in_G01")
rows = []

def add(*row):
    assert len(row) == len(headers)
    rows.append(dict(zip(headers,row)))

add("M01", "matrix", "family", "epoxy", "", "", "DECLARED",
    "Target template and V09 model", "config/matlab18_target_inputs.template.json", "Original family retained")
add("M02", "matrix", "Young modulus", 3.4e9, "Pa", "", "NATIVE_NUMERICAL_VALUE",
    "V09 material audit, G01 actual records", "../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09/MATERIAL_FRACTURE/MATERIAL_REFERENCE_V09.json", "Native working assignment retained")
add("M03", "matrix", "Poisson ratio", .35, "1", "", "NATIVE_NUMERICAL_VALUE",
    "V09 material audit, G01 actual records", "../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09/MATERIAL_FRACTURE/MATERIAL_REFERENCE_V09.json", "Native working assignment retained")
add("M04", "matrix", "Resin grade, hardener, ratio, and cure history", None, "", "", "TARGET_UNKNOWN",
    "Target template and candidate register", "config/matlab18_target_inputs.template.json", "Specimen-specific matrix fracture remains uncalibrated")
add("M05", "matrix", "Neat epoxy Mode I fracture toughness", .55e6, "Pa m^0.5", "±40000 Pa m^0.5", "CONDITIONAL_MATRIX_REFERENCE",
    "Brown et al. Tables I–II, neat matrix from declared reference composite study", brown,
    "Neat EPON 828 with 12 phr DETA comparator for the original G01 matrix only. No capsule properties drawn from this study")
add("M06", "matrix", "Plane-strain fracture energy range from neat epoxy K corners", None, "J/m^2",
    f"{matrix_G_low:.6g}–{matrix_G_high:.6g}", "DERIVED_CONDITIONAL_MATRIX_REFERENCE", "Brown et al. Tables I–II and assumed target Poisson ratio 0.35", brown,
    "Sensitivity to observed stiffness and fracture values. This corner calculation is not a confidence interval")
add("M07", "matrix", "Neat epoxy tensile strength", 39e6, "Pa", "±4 MPa", "CONDITIONAL_MATRIX_REFERENCE",
    "Brown et al. published neat specimen, not composite measurements", brown, "Screen bulk epoxy only")
add("S01", "shell", "family", "PMMA", "", "", "DECLARED",
    "Target template and V09 model", "config/matlab18_target_inputs.template.json", "Only PMMA allowed")
add("S02", "shell", "Young modulus", 3.12e9, "Pa", "±0.32 GPa", "RETAINED_LITERATURE_ELASTIC_ASSUMPTION",
    "Peng et al. p.5181 and Fig.5", peng, "Capsule microcompression of n-octadecane filled capsules, size dependence. Retain original G01 assignment")
add("S03", "shell", "Poisson ratio", .37, "1", "", "RETAINED_LITERATURE_ELASTIC_ASSUMPTION",
    "Peng et al. p.5182 FE model", peng, "Borrowed Poisson ratio in Peng, no target measurement. Retain original assignment")
add("S04", "shell", "Capsule nanoindentation Young modulus range", None, "Pa", "2.386e9–3.495e9 run means", "PMMA_SHELL_OBSERVATION",
    "Ahangaran et al. abstract and §4", ahangaran, "Epoxy or mercaptan core and 5–45 μm mean diameters. Useful stiffness sensitivity anchor")
add("S05", "shell", "Bulk plate PMMA Young modulus", 2.45e9, "Pa", "±0.05 GPa", "PMMA_BULK_COMPARATOR",
    "Talebi et al. Table 4", talebi, "8-mm PMMA sheet. Use only in same-study K-to-G and strength screens")
add("S06", "shell", "Bulk plate PMMA Poisson ratio", .4, "1", "±0.003", "PMMA_BULK_COMPARATOR",
    "Talebi et al. Table 4", talebi, "Bulk sheet comparator")
add("S07", "shell", "Bulk plate PMMA tensile strength", 53.5e6, "Pa", "±0.61 MPa", "PMMA_BULK_COMPARATOR",
    "Talebi et al. Table 4", talebi, "Tensile strength is an intact-shell stress screen only. No cohesive, Weibull or element-deletion assignment")
add("S08", "shell", "Bulk plate PMMA Mode I fracture toughness", 1.62e6, "Pa m^0.5", "", "PMMA_BULK_COMPARATOR",
    "Talebi et al. §3.2, measured break load then ABAQUS contour integral", talebi, "Do not qualify a 1.8 μm capsule using a bulk coupon K alone")
add("S09", "shell", "Bulk plate PMMA plane-strain fracture energy", G_plane_strain, "J/m^2", "", "DERIVED_PMMA_BULK_COMPARATOR",
    "Talebi et al. Table 4 and §3.2, G = K^2(1−ν^2)/E", talebi, "Use for LEFM scale only. No shell damage input")
add("S10", "shell", "Bulk plate PMMA plane-stress fracture energy", G_plane_stress, "J/m^2", "", "DERIVED_PMMA_BULK_COMPARATOR",
    "Talebi et al. Table 4 and §3.2, G = K^2/E", talebi, "Use for LEFM constraint sensitivity. No shell damage input")
add("S11", "shell", "Bulk PMMA tensile elongation at break", .024, "m/m", "", "PMMA_BULK_COMPARATOR",
    "Damage Investigation in PMMA Polymer §2.2", damage, "Independent gauge-length observation, not a local shell failure strain")
add("S12", "shell", "Critical prime vertical strain at rupture", .023, "m/m", "±0.003, 0.020–0.026", "PMMA_SHELL_OBSERVATION",
    "Sun et al. Highlights and Abstract 108053", sun, "n-hexadecane PMMA under microcompression. Applies only to authors' strain measure and setup")
add("S13", "shell", "Illustrative PMMA yield threshold used in Peng", 70e6, "Pa", "", "PRIOR_LITERATURE_MODEL_INPUT",
    "Peng et al. p.5182 FE model", peng, "Yield assumption in their demonstration model, no measured target initiation or rupture threshold")
add("S14", "shell", "Target shell initiation, failure strain, toughness and evolution", None, "", "", "TARGET_UNKNOWN",
    "Project actual records and cited experiments", "config/matlab18_target_inputs.template.json", "Require matched capsule thickness, defects, loading mode, core exposure and stress mapping")
add("I01", "interface", "Epoxy–PMMA coupon fitted Mode I fracture energy", 47.3, "J/m^2", "fit R^2=0.7776", "INTERFACE_COUPON_COMPARATOR",
    "Aranda et al. §5 Fig.15 and Eq.5", aranda, "Flat laser-cut precracked PMMA–epoxy Brazil disk, roughness 0.5 μm and 6-day room-temp cure. No capsule cohesive calibration")
add("I02", "interface", "Epoxy–PMMA coupon fracture mode sensitivity lambda", .33, "1", "", "INTERFACE_COUPON_COMPARATOR",
    "Aranda et al. §5. Mixed-mode phase angle reference length 1 mm", aranda, "Use only with correct phase-angle reference. No local peak strength")
add("I03", "interface", "Co-cured PMMA/epoxy GFRP apparent lap shear strength", 11e6, "Pa", "SD 1.45 MPa", "INTERFACE_COUPON_COMPARATOR",
    "Zweifel & Brauner §3.3 and Figs.11–12", zweifel, "Araldite LY3585/Aradur 3475, resistance-welded with steel mesh, adhesive failure. Global nominal stress, not local shear traction")
add("I04", "interface", "Target normal and shear cohesive strengths and failure separations", None, "", "", "TARGET_UNKNOWN",
    "G01 tied material boundary and missing candidate calibration", "materials/candidates.json", "Energy does not identify initiation strengths or separation. No assigned CZM")
add("C01", "core", "Proposed chemistry", "DCPD", "", "", "DECLARED_PROPOSAL",
    "Target template formulation", "config/matlab18_target_inputs.template.json", "Original core proposal retained. Grade/lot/endo-exo composition/catalyst remain unverified")
add("C02", "core", "Fixture bulk modulus", 1.5e9, "Pa", "", "NATIVE_NUMERICAL_VALUE",
    "G01 V08 native deck and V09 curve input", "../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09/CAVITY_INPUTS.json", "Verification of numerical assignment, not property measurement")
add("C03", "core", "Fixture acoustic-equivalent sound speed", equivalent_sound_speed, "m/s", "at assumed rho 970 kg/m^3", "DERIVED_NUMERICAL_CHECK",
    "Small-disturbance relation K_s = rho c^2", constable, "Implication of the numerical K. Cited acoustic experiments concern polymerization and do not verify this K for the G01 fluid")
add("C04", "core", "DCPD94 supplier equilibrium vapor pressure", 186, "Pa", "20 °C", "GRADE_CONDITIONAL",
    "Shell DCPD 94% grade sheet", shell_supplier, "Equilibrium property scenario. Not a measured cavitation inception pressure")
add("C05", "core", "DCPD94 supplier dynamic viscosity", .004, "Pa s", "20 °C", "GRADE_CONDITIONAL",
    "Shell DCPD 94% grade sheet", shell_supplier, "Grade specific. No measurement for actual capsule batch")
add("C06", "core", "DCPD94 supplier density", None, "kg/m^3", "965–980 at 30 °C", "GRADE_CONDITIONAL",
    "Shell DCPD 94% grade sheet", shell_supplier, "Bracket complementary to native 970 kg/m^3 assumption")
add("C07", "core", "Target liquid grade, fill, nuclei, pressure, and catalyst", None, "", "", "TARGET_UNKNOWN",
    "Disabled project template", "config/matlab18_target_inputs.template.json", "No physical Stage 9–14 gate promotion")
add("D01", "geometry", "G01 capsule outer diameter", .00018, "m", "", "ORIGINAL_GEOMETRY",
    "G01 V09 native preserved project", "../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09/V09_EXECUTION_AND_DECISION.md", "Preserve canonical geometry")
add("D02", "geometry", "G01 capsule wall thickness", .0000018, "m", "", "ORIGINAL_GEOMETRY",
    "G01 V09 native preserved project", "../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09/V09_EXECUTION_AND_DECISION.md", "Preserve canonical geometry")

assert len({r["id"] for r in rows}) == len(rows)
model = {
    "project": "SHC-Research",
    "campaign": "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10",
    "case_id": "G01_C01_M1",
    "target": {
        "matrix": "epoxy", "matrix_grade_and_cure": None, "shell": "PMMA",
        "shell_manufacturing_and_grade": None, "capsule_outer_diameter_m": .00018,
        "capsule_thickness_m": .0000018, "project_core_proposal": "DCPD",
        "core_grade_and_composition": None, "core_catalyst": None, "model_bulk_Pa": 1.5e9
    },
    "retained_assignments": {"matrix_Youngs_modulus_Pa": 3.4e9, "matrix_nu": .35,
                            "shell_Youngs_modulus_Pa": 3.12e9, "shell_nu": .37, "core_rho_kg_m3": 970},
    "available_checks_for_same_model": {
        "mode_I_neat_epoxy_comparator_KIc_Pa_sqrt_m": [.51e6,.59e6],
        "mode_I_neat_epoxy_comparator_G_plane_strain_J_m2": [matrix_G_low,matrix_G_high],
        "PMMA_bulk_comparator_E_Pa": 2.45e9,
        "PMMA_bulk_comparator_nu": .4,
        "PMMA_bulk_comparator_UTS_Pa": 53.5e6,
        "PMMA_bulk_comparator_KIc_Pa_sqrt_m": 1.62e6,
        "PMMA_bulk_comparator_GIc_plane_strain_J_m2": G_plane_strain,
        "PMMA_bulk_comparator_GIc_plane_stress_J_m2": G_plane_stress,
        "PMMA_bulk_comparator_elastic_stress_at_UTS_over_E": bulk_elastic_break_strain,
        "PMMA_bulk_comparator_KIc_over_UTS_squared_scale_m": screening_length,
        "PMMA_capsule_prime_vertical_strain_comparator": [.020,.026],
        "epoxy_PMMA_interface_coupon_G1c_J_m2":47.3,
        "epoxy_PMMA_interface_coupon_mode_mixity_lambda":.33,
        "epoxy_PMMA_interface_coupon_phase_angle_len_m": .001,
        "epoxy_PMMA_interface_coupon_nominal_lap_shear_mean_Pa":11e6,
        "epoxy_PMMA_interface_coupon_nominal_lap_shear_sd_Pa":1.45e6,
        "DCPD94_grade_dynamic_viscosity_20C_Pa_s":.004,
        "DCPD94_grade_equilibrium_vapor_pressure_20C_Pa":186,
    },
    "target_calibrated_values_missing": [
        "matrix crack initiation and damage evolution",
        "PMMA shell failure law under G01 loading and actual core exposure",
        "matrix–PMMA interface normal/shear traction–separation law",
        "actual core chemistry grade and PVT or acoustic compressibility",
        "wetting/transport and reaction setup for actual liquid grade and catalyst",
        "cure and post-healing mechanical response"
    ],
    "gate_scope": "Original epoxy–PMMA G01 only. Literature checks remain quantity- and geometry-specific. No competing formulation or admission.",
    "source_pins": [native_pin(path) for path in (
        CONFIG, ROOT/"materials/candidates.json", prior_material_file,
        PRIOR/"CAVITY_INPUTS.json", CORPUS, PENG, SHELL_SUPPLIER_PDF,
        ROOT/"research/literature/v20261109_master_01/CURRENT_RESULTS_AND_BLOCKERS.md")]
}

with (HERE/"G01_PMMA_MATERIAL_MODEL.json").open("x",encoding="utf-8") as stream:
    json.dump(model,stream,ensure_ascii=False,indent=2,allow_nan=False)
    stream.write("\n")
with (HERE/"PMMA_PARAMETER_EVIDENCE.csv").open("x",encoding="utf-8",newline="") as stream:
    ledger = csv.DictWriter(stream, fieldnames=headers)
    ledger.writeheader()
    ledger.writerows(rows)
print(f"Verified {len(model['source_pins'])} workspace records and assembled {len(rows)} material-evidence rows.")
