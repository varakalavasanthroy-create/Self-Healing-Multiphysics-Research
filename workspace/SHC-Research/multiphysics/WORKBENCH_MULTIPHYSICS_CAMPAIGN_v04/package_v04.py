"""Seal V04 data and verify its portable and native evidence."""
import argparse
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
V03 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v03")
V02 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02")
STAGE = HERE.with_name("v20261115_02")
MANIFEST = "PACKAGE_PAYLOAD_SHA256.json"
NS = {"w": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def record(path):
    return {"project_relative": path.relative_to(ROOT).as_posix(),
            "bytes": path.stat().st_size, "sha256": digest(path)}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def verify(path):
    with ZipFile(path) as archive:
        manifest = json.loads(archive.read(MANIFEST))
        names = archive.namelist()
        assert len(names) == len(set(names))
        assert set(names) == {item["name"] for item in manifest} | {MANIFEST}
        for item in manifest:
            name = item["name"]
            member = PurePosixPath(name)
            assert not member.is_absolute() and ".." not in member.parts
            assert ":" not in name and chr(92) not in name
            assert archive.getinfo(name).file_size == item["bytes"]
            with archive.open(name) as stream:
                assert hashlib.file_digest(stream, "sha256").hexdigest() == item["sha256"]
    return len(manifest)


def verify_book():
    with (HERE / "UPDATED_240_CASE_REGISTRY.csv").open(encoding="utf-8-sig", newline="") as stream:
        expected = list(csv.reader(stream))
    assert len(expected) == 241 and len({row[0] for row in expected[1:]}) == 240
    with ZipFile(HERE / "MATLAB_MECHANICAL_FLUENT_COMPARISON.xlsx") as book:
        assert book.testzip() is None
        names = ElementTree.fromstring(book.read("xl/workbook.xml")).findall("w:sheets/w:sheet", NS)
        assert [node.get("name") for node in names] == ["Stage status", "Validation", "Candidate registry"]
        strings = []
        if "xl/sharedStrings.xml" in book.namelist():
            shared = ElementTree.fromstring(book.read("xl/sharedStrings.xml"))
            strings = ["".join(t.text or "" for t in child.findall(".//w:t", NS)) for child in shared]
        sheet = ElementTree.fromstring(book.read("xl/worksheets/sheet3.xml"))
        for idx, row in enumerate(sheet.findall("w:sheetData/w:row", NS)):
            values = [""] * len(expected[0])
            for col in row.findall("w:c", NS):
                col_idx = ord(col.attrib["r"][0]) - 65
                value = col.findtext("w:v", default="", namespaces=NS)
                if col.get("t") == "s":
                    value = strings[int(value)]
                if col.get("t") == "inlineStr":
                    value = "".join(t.text or "" for t in col.findall(".//w:t", NS))
                values[col_idx] = value
            assert values == expected[idx]
        assert idx == 240


def native_checks():
    fixed = read(HERE / "MECH_NATIVE_POSTPROCESS_SOLID_NODES.json")
    rst = HERE / fixed["rst"]
    assert fixed["sha256"] == digest(rst)
    native = [rst, HERE / "G01_Mode_I_V04.wbpj", HERE / "G01_Mode_I_V04.wbpz"]
    with ZipFile(native[-1]) as archive:
        result, = [name for name in archive.namelist() if name.endswith("g01v04.rst")]
        assert "G01_Mode_I_V04.wbpj" in archive.namelist() and archive.testzip() is None
        with archive.open(result) as stream:
            assert hashlib.file_digest(stream,"sha256").hexdigest() == fixed["sha256"]
    for folder in (rst.parent, *[p.parent for p in (HERE / "G01_V04_Energy_Check_files/dp0").rglob("area_energy.csv")]):
        native.extend(path for path in folder.iterdir() if path.is_file() and path.suffix in {
            ".rst", ".db", ".full", ".rdb", ".esav", ".r001", ".err", ".mntr", ".inp", ".out", ".csv"})
    if (HERE / "G01_V04_Energy_Check.wbpj").is_file():
        energy_archive = HERE / "G01_V04_Energy_Check.wbpz"
        area = read(HERE / "G01_NATIVE_AREA_CROSSCHECK.json")
        with ZipFile(energy_archive) as archive:
            assert "G01_V04_Energy_Check.wbpj" in archive.namelist()
            for case in area["cases"]:
                for name, pin in case["arrays"].items():
                    assert digest(HERE / name) == pin
                    if name.endswith(".rst"):
                        with archive.open(name) as stream:
                            assert hashlib.file_digest(stream, "sha256").hexdigest() == pin
        native.extend((HERE / "G01_V04_Energy_Check.wbpj", energy_archive))
    for folder in ("A03_CSS_PROBE_01", "A03_ITERATION_PROBE_01", "A03_STATIC_INTERFACE_02"):
        native.extend((HERE / folder).glob("*.h5"))
    gap = read(HERE / "G01_PHYSICAL_GAP_HISTORY.json")
    assert gap["all_evaluated_FE_states_nonpenetrating"]
    assert len(gap["saved_set_history"]) == 4
    assert gap["history_interpolation_check"]["piecewise_linear_interpolation_nonnegative_certificate"]
    sources = []
    for rel, pin in gap["sources_sha256"].items():
        path = Path(rel) if Path(rel).is_absolute() else STAGE / rel
        assert digest(path) == pin
        sources.append(path)
    baseline = read(HERE / "A03_CSS_PROBE_01/PLAN.json")
    for rel, pin in baseline["input_sha256"].items():
        path = V02 / rel
        assert digest(path) == pin
        sources.append(path)
    source_registry = V03 / "UPDATED_240_CASE_REGISTRY.csv"
    assert digest(source_registry) == digest(HERE / source_registry.name)
    sources.extend([source_registry, V03 / "CFD_STEP_ADMISSION.json", V03 / "MODE_SPECIFIC_ADMISSION.json",
                    V03 / "FRACTURE_3D_OPEN_REFERENCE/SUMMARY.json"])
    return {"native_projects_and_results": [record(path) for path in sorted(set(native))],
            "pinned_reused_dependencies": [record(path) for path in sorted(set(sources))],
            "registry_parity": 240, "accepted_A03_endpoint_s": 15e-9}


def seal():
    verify_book()
    status = read(HERE / "SCIENTIFIC_ADMISSION_STATUS.json")
    assert status["Gate_6A_original"] == "REJECTED" and status["Gate_6A_revised"] == "PROPOSED_NOT_APPROVED"
    assert status["counts"]["production_Fluent_completed"] == 0 and status["counts"]["candidates"] == 240
    native = native_checks()
    with (HERE / "NATIVE_MANIFEST.json").open("x", encoding="utf8") as out:
        json.dump(native, out, indent=2)
    excluded = {"MECH_NATIVE_POSTPROCESS.json", "MECH_NATIVE_LOAD_PATH.csv",
                "MECH_NATIVE_STRESS_DEFORMATION.png", "G01_PHYSICAL_GAP_LOCAL_DOMAIN_J.json",
                "G01_PHYSICAL_GAP_LOCAL_DOMAIN_J.csv", "PACKAGE_VERIFICATION.json",
                "G01_PHYSICAL_GAP_HISTORY_L0_PROJECTION.csv", "G01_PHYSICAL_GAP_HISTORY_L1_PROJECTION.csv",
                "MCP_READ_ONLY_RECEIPTS.json"}
    suffixes = {".py", ".m", ".mjs", ".md", ".json", ".csv", ".png", ".txt", ".log", ".xlsx", ".wbjn",
                ".wbpj", ".inp", ".h5", ".trn", ".npz", ".err", ".mntr", ".out"}
    payload = [path for path in HERE.iterdir() if path.is_file() and path.suffix in suffixes
               and path.name not in excluded]
    directories = [HERE / "MATLAB_PLOTS", HERE / "A03_CSS_PROBE_01", HERE / "A03_ITERATION_PROBE_01",
                   HERE / "A03_STATIC_INTERFACE_01", HERE / "A03_STATIC_INTERFACE_02",
                   HERE / "G01_Mode_I_V04_files/dp0/APDL/ANSYS"]
    directories.extend(p.parent for p in (HERE / "G01_V04_Energy_Check_files/dp0").rglob("area_energy.csv"))
    for folder in directories:
        payload += [path for path in folder.iterdir() if path.is_file() and path.suffix in suffixes
                    and not path.name.startswith(("cleanup-", "fluent-")) and not path.name.startswith("virtual_area_")]
    info = [{"name": path.relative_to(HERE).as_posix(), "sha256": digest(path),
             "bytes": path.stat().st_size} for path in payload]
    package = HERE / "REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
    with ZipFile(package, "x", ZIP_DEFLATED, compresslevel=5) as archive:
        for path, member in zip(payload, info, strict=True):
            archive.write(path, member["name"])
        archive.writestr(MANIFEST, json.dumps(info, indent=2))
    receipt = {"verified_payload_files": verify(package), "registry_parity": 240,
               "verified_native_and_source_records": len(native["native_projects_and_results"]) +
               len(native["pinned_reused_dependencies"]), "sha256": digest(package)}
    (HERE / "PACKAGE_VERIFICATION.json").write_text(json.dumps(receipt, indent=2), encoding="utf8")
    print(receipt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", type=Path)
    options = parser.parse_args()
    if options.verify:
        print(f"Verified {verify(options.verify)} package payload files")
    else:
        seal()
