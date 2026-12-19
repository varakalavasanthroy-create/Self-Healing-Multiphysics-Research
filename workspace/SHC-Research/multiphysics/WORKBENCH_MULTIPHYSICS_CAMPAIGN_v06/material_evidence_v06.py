"""Inventory archived literature and verify G01 fracture-parameter provenance."""
import csv
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXTRACT = ROOT/"imports/analytical-9e20085dd0f6/research/PAPER_BY_PAPER_EXTRACTION"
ENGINEERING = ROOT/"research/engineering/v20261106_01"
REGISTRY = ENGINEERING/"PARAMETER_EVIDENCE_REGISTER.csv"
MODEL = ROOT/"multiphysics/v20261115_02/runs/G01_C01_M1/L0_A03/input.json"


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def hash_file(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    extracts = sorted(EXTRACT.glob("F*.pdf.md"))
    assert len(extracts) == 39
    paper = {doc.name[:3]: doc for doc in extracts}
    keywords = re.compile(r"EPON\s*8[26][28]|DETA|\bPMMA\b|precrack|toughness|traction.separation|cohesive|tensile strength|debond", re.I)
    audit = {doc.relative_to(ROOT).as_posix(): {"sha256": hash_file(doc),
             "matching_lines": sum(bool(keywords.search(line)) for line in doc.read_text(
                 encoding="utf-8", errors="replace").splitlines())} for doc in extracts}
    source = REGISTRY.read_text(encoding="utf-8-sig")
    assert re.search(r"^matrixKIc,.*550000,F,ASSUMED,UNKNOWN_OR_UNCALIBRATED", source, re.M)
    assert re.search(r"^virginGIc,.*78\.0716911764706,F,ASSUMED,UNKNOWN_OR_UNCALIBRATED", source, re.M)
    model = json.loads(MODEL.read_text(encoding="utf-8-sig"))
    assert "3.4" in repr(model)
    rows = [
        ("matrix elastic modulus", "3.4e9", "Pa", "UNCALIBRATED_FIXTURE", "Linear G01 model and material register", ENGINEERING/"ANSYS_STRUCTURAL_MATERIAL_REGISTER.csv"),
        ("matrix Poisson ratio", "0.35", "1", "UNCALIBRATED_FIXTURE", "G01 elastic model and plane-strain comparator conversion", ENGINEERING/"ANSYS_STRUCTURAL_MATERIAL_REGISTER.csv"),
        ("matrix tensile strength", "", "Pa", "MISSING", "Target grade, cure, loading rate and tensile characterization are unestablished", REGISTRY),
        ("matrix Mode I K_Ic", "550000", "Pa sqrt(m)", "UNCALIBRATED_FIXTURE", "Existing project assumption, not a matched test", REGISTRY),
        ("matrix Mode I G_Ic", "78.0716911764706", "J/m2", "UNCALIBRATED_FIXTURE", "Historical isotropic plane-strain conversion of the project assumption", REGISTRY),
        ("matrix resin, hardener, cure and test context", "", "", "MISSING", "No match to target G01 batch, processing and fracture-test context in the project register", REGISTRY),
        ("matrix cohesive strength and damage evolution", "", "", "MISSING", "Requires a calibrated traction-separation relation or independent crack-growth method", paper["F24"]),
        ("literature neat-matrix modulus", "3.4e9 +/- 0.1e9", "Pa", "LITERATURE_CONDITIONAL", "Brown et al. Table 1, EPON 828 / 12 pph DETA", paper["F22"]),
        ("literature neat-matrix Mode I toughness", "550000 +/- 40000", "Pa sqrt(m)", "LITERATURE_CONDITIONAL", "Brown et al. Table 1, EPON 828 / 12 pph DETA", paper["F22"]),
        ("literature preparation and test", "24 h room temperature + 24 h at 30 C, 5 um/s", "", "LITERATURE_CONDITIONAL", "EPON 828 / DETA TDCB configuration", paper["F21"]),
        ("PMMA shell modulus", "3.12e9", "Pa", "LITERATURE_CONDITIONAL", "PMMA microcompression comparator with n-octadecane core", paper["F26"]),
        ("PMMA shell fracture strength and failure law", "", "", "MISSING", "UF capsule fracture studies and PMMA stiffness study do not calibrate this shell", paper["F30"]),
        ("epoxy-PMMA interface fracture resistance", "", "J/m2", "MISSING", "Historical intact model uses perfect bond with interface failure properties open", ENGINEERING/"ANSYS_STRUCTURAL_MATERIAL_REGISTER.csv"),
        ("coupled core bulk modulus", "1.5e9", "Pa", "UNCALIBRATED_FIXTURE", "Native HSFLD242 pressure-storage model, incremental rather than absolute pressure", MODEL),
    ]
    with (HERE/"EPOXY_FRACTURE_PROPERTY_EVIDENCE.csv").open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["property", "value", "units", "classification", "applicability", "project_relative_source", "sha256"])
        for *values, path in rows:
            writer.writerow([*values, path.relative_to(ROOT).as_posix(), hash_file(path)])
    with (HERE/"LITERATURE_SEARCH_EVIDENCE.json").open("x", encoding="utf-8") as stream:
        json.dump({"extracts_screened": len(audit), "extraction_manifest": audit,
                   "relevant_primary_sources_reviewed": ["F21", "F22", "F24", "F26", "F30"],
                   "target_resin_cure_and_fracture_calibration_found": False}, stream, indent=2)
    print(f"{len(audit)} archived extraction files screened. {len(rows)} property classifications.")


if __name__ == "__main__":
    main()
