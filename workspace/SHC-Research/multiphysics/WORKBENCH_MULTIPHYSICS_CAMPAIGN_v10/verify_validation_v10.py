"""Check the original-project decisions and data exposed by the V10 workbook."""

import csv
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
PRIOR = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09")
NS = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8-sig"))


def main():
    registry = HERE / "UPDATED_240_CASE_REGISTRY.csv"
    registry_bytes = registry.read_bytes()
    for name in (registry.name, "MODE_I_NUMERICAL_ADMISSION.json"):
        assert (HERE / name).read_bytes() == (PRIOR / name).read_bytes(), name
    with registry.open(encoding="utf-8-sig", newline="") as stream:
        ids = {row["case_id"] for row in csv.DictReader(stream)}
    assert len(ids) == 240
    admission = load("SCIENTIFIC_ADMISSION_STATUS.json")
    assert admission["registry_sha256"] == hashlib.sha256(registry_bytes).hexdigest()
    assert admission["historical_conditional_structural_cases"] == 4
    assert admission["Gate_6A_original"]["outcome"] == "REJECTED"
    assert admission["existing_stationary_Mode_I_10nm_admission"] == "RETAINED"
    assert all(admission[key] == 0 for key in (
        "physical_capsule_fracture_admitted_cases", "rupture_admitted_cases",
        "hydraulically_connected_cases", "production_Fluent_admitted_cases",
        "experimentally_validated_cases",
    ))
    native = load("G01_PMMA_SHELL_SENSITIVITY.json")
    assert len(native["states"]) == 5
    assert native["checks"]["loaded_sets_gap_certificate"] is True
    assert native["checks"]["strict_all_saved_gap_certificate"] is False
    assert native["checks"]["independent_EOS_pressure"] is True
    assert native["checks"]["native_fluid_mass_conserved"] is True
    assert native["checks"]["energy_work"] is True
    assert admission["A03_saved_checkpoint_time_s"] == 15e-9
    data = load("UNIFIED_VALIDATION_DATA.json")
    with ZipFile(HERE / "UNIFIED_VALIDATION_V10.xlsx") as archive:
        assert archive.testzip() is None
        workbook = ElementTree.fromstring(archive.read("xl/workbook.xml"))
        assert [sheet.get("name") for sheet in workbook.findall("x:sheets/x:sheet", NS)] == [
            "V10 validation", "Stage status", "Material evidence", "PMMA assignments", "Candidate registry"
        ]
        for i, key in enumerate(("metrics", "stages", "materials", "assignments", "registry"), 1):
            sheet = ElementTree.fromstring(archive.read(f"xl/worksheets/sheet{i}.xml"))
            rows = sheet.findall("x:sheetData/x:row", NS)
            assert len(rows) == len(data[key]) + (2 if i <= 2 else 0), key
            assert not sheet.findall(".//x:c[@t='e']", NS), key
            if i == 1:
                address = f"C{data['ratio_row']}"
                ratio = sheet.find(f".//x:c[@r='{address}']", NS)
                assert ratio.findtext("x:f", namespaces=NS) == "C5/E5"
                assert abs(float(ratio.findtext("x:v", namespaces=NS)) - data["failure_ratio"]) < 1e-10
    print(json.dumps({
        "status": "PASS",
        "candidate_ids": len(ids),
        "saved_mechanical_states": len(native["states"]),
        "native_gap_and_cavity_decisions_reconciled": True,
        "physical_admission_unchanged": True,
        "workbook_sheets": 5,
        "workbook_cell_errors": 0,
        "frozen_residual_ratio": data["failure_ratio"],
    }, indent=2))


if __name__ == "__main__":
    main()
