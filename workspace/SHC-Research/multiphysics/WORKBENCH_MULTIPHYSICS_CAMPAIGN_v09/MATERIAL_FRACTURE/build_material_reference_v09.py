"""Pin G01 construction and reference-material evidence without transferring calibration."""
import csv
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V08 = ROOT / "multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08"
OLD_TRACES = V08 / "MATERIAL_PROPERTY_TRACEABILITY.csv"
DECK = V08 / "MECHANICAL_V08_FINAL_PREVIEW.dat"
TARGET = ROOT / "config/matlab18_target_inputs.template.json"
CANDIDATES = ROOT / "materials/candidates.json"
PAPER = ROOT / ("imports/analytical-9e20085dd0f6/research/PAPER_BY_PAPER_EXTRACTION/"
                "F22_B_JMSC.0000016173.73733.dc.pdf.md")
SHELL_SHEET = ROOT / "research/phase11/v20261106_desktop_02/sources/Shell_DCPD94_rev7.pdf"
CORPUS = ROOT / "research/literature/v20261109_master_01/FULL_CORPUS_REVIEW_RESULT.json"
SHELL_URL = ("https://www.shell.com/content/dam/shell/assets/en/business-functions/product/"
             "chemical/documents/v1/chs-dicyclopentadiene-94-pct-rev-7.pdf")
BROWN_URL = "https://doi.org/10.1023/B:JMSC.0000016173.73733.dc"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    config = json.loads(TARGET.read_text())
    assert config["enabled"] is False and config["formulation"]["id"] is None
    assert config["formulation"]["DCPD_grade_and_composition"] is None
    assert config["formulation"]["processing_history_artifact"] is None
    assert all(row["value"] is None for row in json.loads(CANDIDATES.read_text()))
    assert json.loads(CORPUS.read_text())["papers_processed"] == 39
    deck = DECK.read_text()
    assert "MP,EX,1,3400000000," in deck and "MP,NUXY,1,0.35," in deck
    assert "MP,EX,2,3120000000," in deck and "MP,NUXY,2,0.37," in deck
    assert "ET,20001,HSFLD242" in deck and "TBDATA,1,1.5E9,0,970" in deck
    paper = PAPER.read_text(encoding="utf-8")
    for signature in ("0.55±0.04", "3.4±0.1", "39±4", "37.5", "12 pph", "30<sup>◦</sup> C"):
        assert signature in paper, signature
    with OLD_TRACES.open(encoding="utf-8-sig", newline="") as stream:
        table = csv.DictReader(stream)
        rows = list(table)
        fields = table.fieldnames
    assert len(rows) >= 44

    def append(material, prop, value, low, high, unit, status, source, locator, public, applicability, uncertainty):
        rows.append(dict(zip(fields,(material, prop, value, low, high, unit, status,
                                     source.relative_to(ROOT).as_posix(), locator, public,
                                     sha(source), applicability, uncertainty))))

    for name, unit, meaning in [
        ("initial liquid filling fraction", "1", "Requires matched gravimetric and geometric or tomographic evidence."),
        ("initial dissolved gas concentration", "mol/m^3", "Requires sample method and gas composition at known pressure and temperature."),
        ("measured initial core temperature", "K", "Requires temperatures and processing history consistent with assembled capsule."),
        ("assembled wall nucleus-size distribution", "m", "Requires wetting, surface defects and gas-nucleus observations."),
        ("measured metastability limit or cavitation curve", "Pa absolute", "Requires representative rate, pressure ramp, wetting and population observations."),
    ]:
        append("G01 liquid cavity",name,None,None,None,unit,"target measurement missing",TARGET,
               "disabled formulation and evidence fields",None,"Unknown",meaning)
    for prop,value,low,high,unit,condition in [
        ("equilibrium vapor pressure",186,None,None,"Pa absolute","at 20 degC"),
        ("melting interval",None,10,15,"degC","supplier reference interval"),
        ("density",None,965,980,"kg/m^3","at 30 degC"),
    ]:
        append("Shell DCPD 94 reference",prop,value,low,high,unit,"supplier reference only",SHELL_SHEET,
               "page 1 Physical Properties",SHELL_URL,condition,
               "Grade X2340 Rev 7. Identity and properties of the G01 core remain unknown.")
    append("Brown neat EPON 828 and Ancamine DETA","Poisson ratio for plane-strain conversion",.35,None,None,
           "1","numerical assumption",DECK,"matrix MP,NUXY",None,"Inherited G01 FE value.",
           "The Brown study does not report a measured Poisson ratio.")
    append("Brown neat EPON 828 and Ancamine DETA","precrack plastic zone in neat TDCB specimen",37.5,None,None,
           "um","published comparator",PAPER,"printed page 1707 Figure 7",BROWN_URL,
           "Specific observed specimen. Contrast in scale with the G01 ligament warrants a process-zone check.",
           "No transfer of a plastic zone length or traction-separation law to G01.")

    with (HERE/"MATERIAL_PROPERTY_TRACEABILITY_V09.csv").open("x",encoding="utf-8-sig",newline="") as stream:
        writer = csv.DictWriter(stream,fields)
        writer.writeheader()
        writer.writerows(rows)
    e,k,nu = 3.4e9, 0.55e6, 0.35
    g = lambda modulus,toughness: toughness**2*(1-nu**2)/modulus
    resistance = [g(3.5e9,0.51e6),g(3.3e9,0.59e6)]
    reference = {
        "id":"REF_BROWN_2004_NEAT_EPON828_DETA12_G01_GEOMETRY",
        "reference_scope":"Neat matrix fracture reference applied conditionally to a preserved G01 geometry. G01 shell and cavity are numerical assignments.",
        "nominal_material":{
            "matrix_resin":"EPON 828 DGEBA","matrix_hardener":"Ancamine DETA",
            "mix_ratio_mass_resin_to_hardener":[100,12],
            "cure":[{"temperature":"room, numerical value unreported","duration_h":24},{"temperature_degC":30,"duration_h":24}],
            "nominal_young_modulus_Pa":e,"young_modulus_reported_spread_Pa":1e8,
            "ultimate_tensile_strength_Pa":39e6,"ultimate_tensile_reported_spread_Pa":4e6,
            "density_kg_m3":1160,"mode_I_toughness_Pa_sqrt_m":k,"mode_I_toughness_reported_spread_Pa_sqrt_m":0.04e6,
            "test":"Razor-precracked, pin-loaded TDCB, displacement control at 5 um/s.",
            "precrack_plastic_zone_reported_um":37.5,
            "poisson_assumed":nu,"plane_strain_GI_nominal_J_m2":g(e,k),
            "plane_strain_GI_sensitivity_J_m2":resistance,
            "plane_strain_GI_sensitivity_scope":"Independent reported E and KIc corner combinations at fixed assumed Poisson ratio. Not a confidence interval.",
            "capsules_in_matrix_property_baseline":0,"catalyst_in_matrix_property_baseline":0,
            "sources":[BROWN_URL,"https://www.ideals.illinois.edu/items/306/bitstreams/2135/data.pdf",
                       "Figures 1 and 7, published Tables I and II, Sections 2.1 and 2.2"],
        },
        "liquid_reference":{
            "id":"DCPD94_X2340_20C_CONDITIONAL","initial_absolute_pressure_Pa":None,
            "equilibrium_vapor_pressure_Pa_at_20C":186,"melting_interval_degC":[10,15],
            "dynamic_viscosity_Pa_s_at_20C":0.004,
            "density_kg_m3_at_30C":[965,980],
            "supplier_reference":SHELL_URL,
            "liquid_bulk_modulus_fixture_Pa":1.5e9,
            "cavitation_onset_pressure_Pa":None,"liquid_fill_fraction":None,"dissolved_gas_concentration":None,
            "qualification":"Supplier reference only. Vapor pressure gives equilibrium liquid-vapor coexistence, without identifying capsule nucleation or cavitation threshold.",
        },
        "G01_actual_records":{
            "matrix_young_modulus_assignment_Pa":3.4e9,"matrix_poisson_assignment":.35,
            "nominal_shell_family":"PMMA", "shell_modulus_assignment_Pa":3.12e9,"shell_poisson_assignment":.37,
            "core_bulk_assignment_Pa":1.5e9,"core_density_assignment_kg_m3":970,
            "liquid_candidate":"DCPD","physical_matrix_identity":None,"physical_cure":None,
            "shell_failure_calibration":None,"interface_fracture_calibration":None,
            "physical_transfer_approved":False,
            "selection":"Conditional material screen; 3.40 GPa agrees with the nominal Brown matrix modulus already used in G01. A change to material-name metadata alone is not a new mechanical prediction.",
            "native_model_note":"The Brown capsules used a urea-formaldehyde shell with reported thickness 190 ± 30 nm. Their composite strength and shell behavior do not calibrate the 1.8 um nominal PMMA shell.",
        },
        "source_records":[{"path":path.relative_to(ROOT).as_posix(),"sha256":sha(path),"bytes":path.stat().st_size}
                          for path in (OLD_TRACES,DECK,TARGET,CANDIDATES,PAPER,SHELL_SHEET,CORPUS)],
    }
    with (HERE/"MATERIAL_REFERENCE_V09.json").open("x",encoding="utf-8") as stream:
        json.dump(reference,stream,indent=2)
        stream.write("\n")
    print(f"Verified G01 records and wrote {len(rows)} traceability entries.")
    print("Conditional Brown neat matrix nominal and sensitivity Gc:",g(e,k),resistance)


if __name__ == "__main__":
    main()
