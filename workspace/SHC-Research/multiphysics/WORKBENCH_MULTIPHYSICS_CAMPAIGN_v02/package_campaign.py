"""Seal the Workbench increment without duplicating the large native archive."""
import argparse
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile

from verify_campaign import HERE, OLD, ROOT, json_at, sha

NS = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def verify_registry_xlsx():
    with (HERE/"UPDATED_240_CASE_REGISTRY.csv").open(encoding="utf-8-sig", newline="") as stream:
        expected = list(csv.reader(stream))
    with ZipFile(HERE/"COMPLETE_14_STAGE_STATUS.xlsx") as book:
        assert book.testzip() is None
        sheets = ElementTree.fromstring(book.read("xl/workbook.xml"))
        assert [x.attrib["name"] for x in sheets.findall("x:sheets/x:sheet", NS)] == [
            "Stage status", "Validation", "Candidate registry",
        ]
        shared = []
        if "xl/sharedStrings.xml" in book.namelist():
            strings = ElementTree.fromstring(book.read("xl/sharedStrings.xml"))
            shared = ["".join(t.text or "" for t in si.findall(".//x:t", NS)) for si in strings]
        root = ElementTree.fromstring(book.read("xl/worksheets/sheet3.xml"))
        parsed = []
        for row in root.findall("x:sheetData/x:row", NS):
            cells = [""]*len(expected[0])
            for cell in row.findall("x:c", NS):
                text = cell.findtext("x:v", default="", namespaces=NS)
                kind = cell.get("t")
                col = ord(cell.attrib["r"][0])-65
                if kind == "s":
                    text = shared[int(text)]
                elif kind == "inlineStr":
                    text = "".join(item.text or "" for item in cell.findall(".//x:t", NS))
                cells[col] = text
            parsed.append(cells)
        assert parsed == expected
        validation = ElementTree.fromstring(book.read("xl/worksheets/sheet2.xml"))
        result_cells = [cell for cell in validation.findall(".//x:c", NS)
                        if cell.attrib["r"].startswith("C") and cell.attrib["r"] != "C1"]
        assert len(result_cells) == 14 and all(cell.get("t") not in ("s", "inlineStr") for cell in result_cells)
    return len(expected)-1


def file_record(path):
    relative = path.relative_to(ROOT).as_posix()
    return {"path_relative_to_research_root": relative, "bytes": path.stat().st_size, "sha256": sha(path)}


def verify_zip(path):
    with ZipFile(path) as archive:
        assert archive.testzip() is None and len(archive.namelist()) == len(set(archive.namelist()))
        checks = json.loads(archive.read("PACKAGE_CONTENTS_SHA256.json"))
        assert set(archive.namelist()) == {r["path"] for r in checks} | {"PACKAGE_CONTENTS_SHA256.json"}
        for item in checks:
            name = item["path"]
            p = PurePosixPath(name)
            assert not p.is_absolute() and "\\" not in name and ":" not in name and ".." not in p.parts
            blob = archive.read(name)
            assert hashlib.sha256(blob).hexdigest() == item["sha256"] and len(blob) == item["bytes"]
    return len(checks)


def seal():
    candidates = verify_registry_xlsx()
    proof = json_at(HERE/"INTEGRATION_NUMERICAL_CHECKS.json")
    native = [
        HERE/"Stage6_Workbench_V02.wbpj", HERE/"Stage6_Workbench_V02_Final.wbpz",
        HERE/"Stage6_Workbench_V02.wbpz",
        *[HERE/json_at(HERE/name)["rst"] for name in ("PRISM_V02_NUMERICAL_RESULTS.json", "HERTZ_V02_NUMERICAL_RESULTS.json")],
        *HERE.glob("Stage6_Workbench_V02_files/dp0/global/MECH/*.mechdb"),
        *HERE.glob("FLUENT_*/*.h5"),
    ]
    sources = [
        OLD/"UPDATED_240_CASE_REGISTRY.csv", OLD/"ORIGINAL_WORKFLOW_RECOVERY.md",
        OLD/"G01_NATIVE_MECHANICAL_READBACK_FINAL.json",
        ROOT/json_at(OLD/"G01_NATIVE_MECHANICAL_READBACK_FINAL.json")["source"],
        ROOT/"microcapsule_geometry_library/cad/v6/G01/G01_Mechanical.step",
        ROOT/"multiphysics/v20261118_06C7_Workbench/Stage6_Mechanical.wbpj",
        ROOT/"multiphysics/v20261118_06C6/CONTACT_COMPATIBLE_FRACTURE.json",
        ROOT/"multiphysics/v20261118_06C6/HERTZ_QUALIFICATION.json",
        ROOT/"multiphysics/v20261118_06C6/PRISM_OPENING_CONVERGENCE.csv",
        ROOT/"research/literature/v20261109_master_01/FULL_CORPUS_REVIEW_RESULT.json",
    ]
    with (HERE/"NATIVE_EXECUTION_MANIFEST.json").open("x", encoding="utf-8") as stream:
        json.dump({"native": [file_record(p) for p in native], "historical_sources": [file_record(p) for p in sources],
                   "workbench_archive_contains_verified_new_rst": proof["both_new_restart_results_verified_in_archive"],
                   "workbook_and_csv_candidates_verified": candidates}, stream, indent=2)
    allowed = {".py", ".m", ".mjs", ".md", ".csv", ".json", ".xlsx", ".png", ".wbjn",
               ".trn", ".dat", ".apdl", ".log", ".npz", ".h5", ".out"}
    payload = sorted(p for p in HERE.iterdir() if p.is_file() and p.suffix in allowed)
    for folder in ("FLUENT_A02_NATIVE_REOPEN", "FLUENT_PRESSURE_AMG_PROBE",
                   "FLUENT_PRESSURE_HALF_STEP_RESTART", "FLUENT_OUTLET_READBACK", "FLUENT_OUTLET_READBACK_02"):
        payload.extend(sorted(p for p in (HERE/folder).iterdir() if p.is_file()
                              and p.suffix in allowed and not p.name.startswith("fluent-")
                              and p.name != "session_started.json"))
    records = [{"path": p.relative_to(HERE).as_posix(), "sha256": sha(p), "bytes": p.stat().st_size}
               for p in payload]
    archive = HERE/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
    with ZipFile(archive, "x", compression=ZIP_DEFLATED, compresslevel=6) as bundle:
        for p, record in zip(payload, records, strict=True):
            bundle.write(p, record["path"])
        bundle.writestr("PACKAGE_CONTENTS_SHA256.json", json.dumps(records, indent=2))
    proof = dict(archive=archive.name, payload_sha256_verified=verify_zip(archive),
                 candidate_csv_xlsx_parity=candidates, sha256=sha(archive))
    with (HERE/"PACKAGE_VERIFICATION.json").open("x", encoding="utf-8") as stream:
        json.dump(proof, stream, indent=2)
    print(json.dumps(proof, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", type=Path)
    options = parser.parse_args()
    if options.verify:
        print(f"Verified {verify_zip(options.verify)} package files against their SHA-256 manifest")
    else:
        seal()
