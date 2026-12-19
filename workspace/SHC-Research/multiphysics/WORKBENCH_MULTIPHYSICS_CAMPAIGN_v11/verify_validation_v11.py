"""Reconcile the final V11 workbook with the data and 240-case preservation check."""

import argparse
import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from build_validation_data_v11 import HERE, prior_identity, read

NS = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
SHEETS = ("V11 validation", "Stage status", "Material evidence", "Candidate registry")


def cell_text(cell, string_table):
    node = cell.find("x:v", NS)
    storage = cell.get("t")
    if storage == "s":
        return string_table[int(node.text)]
    if storage == "inlineStr":
        return "".join(item.text or "" for item in cell.findall("x:is//x:t", NS))
    return None if node is None else node.text


def assert_saved_value(saved, expected, address):
    if expected is None or expected == "":
        assert saved in (None, ""), address
    elif isinstance(expected, (int, float)):
        assert saved is not None and math.isclose(float(saved), expected, rel_tol=1e-12, abs_tol=0), address
    else:
        assert saved == expected, address


def verify(workbook, data_path):
    registry, prior = prior_identity(copy=False)
    data = read(data_path)
    assert data["registry"] == registry
    formula = data["comparison_formula"]
    with ZipFile(workbook) as archive:
        assert archive.testzip() is None
        metadata = ET.fromstring(archive.read("xl/workbook.xml"))
        sheets = tuple(node.get("name") for node in metadata.findall("x:sheets/x:sheet", NS))
        assert sheets == SHEETS
        strings_file = "xl/sharedStrings.xml"
        strings = []
        if strings_file in archive.namelist():
            for element in ET.fromstring(archive.read(strings_file)):
                strings.append("".join(node.text or "" for node in element.findall(".//x:t", NS)))
        for iteration, key in enumerate(("metrics", "stages", "materials", "registry"), 1):
            worksheet = ET.fromstring(archive.read(f"xl/worksheets/sheet{iteration}.xml"))
            rows = worksheet.findall("x:sheetData/x:row", NS)
            assert len(rows) == len(data[key]) + (2 if iteration <= 2 else 0), key
            assert not worksheet.findall(".//x:c[@t='e']", NS), key
            first_row = 4 if iteration <= 2 else 1
            cells = {node.get("r"): node for node in worksheet.findall(".//x:c", NS)}
            for row_number, inputs in enumerate(data[key], first_row):
                assert len(inputs) <= 26, key
                for column, expected in enumerate(inputs):
                    address = f"{chr(65 + column)}{row_number}"
                    if iteration == 1 and address == formula["cell"]:
                        continue
                    saved = cell_text(cells[address], strings) if address in cells else None
                    assert_saved_value(saved, expected, f"{key}:{address}")
            if iteration == 1:
                cell = cells[formula["cell"]]
                assert cell.findtext("x:f", namespaces=NS) == formula["formula"].lstrip("=")
                assert math.isclose(float(cell_text(cell, strings)), formula["expected"], rel_tol=1e-12)
    return {"status": "PASS", "sheets": list(SHEETS), "candidate_ids": len(registry) - 1,
            "stages": len(data["stages"]) - 1, "scientific_case_admissions_changed": False,
            "Gate_6A_original": prior["Gate_6A_original"]["outcome"], "formula_and_cache_match": True,
            "workbook_values_match_source_rows": True,
            "workbook_error_cells": 0}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("workbook", type=Path, nargs="?", default=HERE / "UNIFIED_VALIDATION_V11.xlsx")
    cli.add_argument("data", type=Path, nargs="?", default=HERE / "UNIFIED_VALIDATION_DATA.json")
    args = cli.parse_args()
    print(json.dumps(verify(args.workbook, args.data), indent=2))
