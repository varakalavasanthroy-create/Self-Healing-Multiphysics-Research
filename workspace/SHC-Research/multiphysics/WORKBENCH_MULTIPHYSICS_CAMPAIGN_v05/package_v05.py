"""Verify and seal the V05 numerical results without executing any solver."""
import argparse
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
V04 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04")
STAGE = HERE.with_name("v20261115_02")
V02 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02")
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
            relative = PurePosixPath(name)
            assert not relative.is_absolute() and ".." not in relative.parts
            assert ":" not in name and chr(92) not in name
            assert archive.getinfo(name).file_size == item["bytes"]
            with archive.open(name) as stream:
                assert hashlib.file_digest(stream, "sha256").hexdigest() == item["sha256"]
    return len(manifest)


def workbook_parity():
    with (HERE/"UPDATED_240_CASE_REGISTRY.csv").open(encoding="utf-8-sig", newline="") as stream:
        records = list(csv.reader(stream))
    assert len(records) == 241
    with ZipFile(HERE/"MATLAB_MECHANICAL_FLUENT_COMPARISON.xlsx") as book:
        assert book.testzip() is None
        names = ElementTree.fromstring(book.read("xl/workbook.xml")).findall("w:sheets/w:sheet", NS)
        assert [node.get("name") for node in names] == ["Stage status","Validation","Candidate registry"]
        strings = []
        if "xl/sharedStrings.xml" in book.namelist():
            shared = ElementTree.fromstring(book.read("xl/sharedStrings.xml"))
            strings = ["".join(t.text or "" for t in child.findall(".//w:t", NS)) for child in shared]
        sheet = ElementTree.fromstring(book.read("xl/worksheets/sheet3.xml"))
        rows = sheet.findall("w:sheetData/w:row", NS)
        assert len(rows) == len(records)
        for row, expected in zip(rows, records, strict=True):
            values = [""] * len(expected)
            for col in row.findall("w:c", NS):
                idx = ord(col.attrib["r"][0]) - 65
                value = col.findtext("w:v", default="", namespaces=NS)
                if col.get("t") == "s":
                    value = strings[int(value)]
                if col.get("t") == "inlineStr":
                    value = "".join(t.text or "" for t in col.findall(".//w:t", NS))
                values[idx] = value
            assert values == expected
        metrics = ElementTree.fromstring(book.read("xl/worksheets/sheet2.xml"))
        native_rows = metrics.findall("w:sheetData/w:row", NS)
        assert len(native_rows) == len(read(HERE/"WORKBOOK_INPUT.json")["metrics"])
    return len(records)-1


def build_manifest():
    previous = read(V04/"PACKAGE_VERIFICATION.json")
    assert digest(V04/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip") == previous["sha256"]
    plans = read(HERE/"G01_L1_AREA_PLAN.json")
    source_native = ROOT/plans["source_native_deck"]
    assert digest(source_native) == plans["source_native_deck_sha256"]
    assert digest(HERE/"G01_L1_MESH.npz") == plans["source_mesh_sha256"]
    source_files = [source_native, V04/"G01_NATIVE_AREA_CROSSCHECK.json",
                    V04/"G01_PHYSICAL_GAP_HISTORY.json", V04/"G01_VIRTUAL_CRACK_AREA.csv",
                    V04/"MATLAB_V04_RESULTS.json", V04/"A03_INTERFACE_CORRECTION.json",
                    V04/"gap_common_projection.py", V04/"gap_local_j.py", V04/"g01_virtual_area.py"]
    assert digest(source_files[1]) == plans["source_reference_sha256"]
    assert digest(V04/"UPDATED_240_CASE_REGISTRY.csv") == digest(HERE/"UPDATED_240_CASE_REGISTRY.csv")
    for receipt in read(HERE/"G01_LOCAL_FRACTURE_DIAGNOSTICS.json")["mesh"].values():
        for relative, pin in receipt["source_hashes_SHA256"].items():
            path = STAGE/relative
            assert digest(path) == pin
            source_files.append(path)
    checkpoint_pins = read(HERE/"A03_CIRCULAR_GEOMETRY_01/LAUNCH.json")["checkpoint_input_sha256"]
    for relative, pin in checkpoint_pins.items():
        file = V02/relative
        assert digest(file)==pin
        source_files.append(file)
    for folder in HERE.glob("A03_CIRCULAR_*/*/EXECUTION.json"):
        for name, pin in read(folder)["artifact_sha256"].items():
            assert digest(folder.parent/name)==pin
    for folder in HERE.glob("A03_CONTINUATION_*/EXECUTION.json"):
        for step in read(folder)["steps"]:
            for name, pin in step["native_files"].items():
                assert digest(folder.parent/name)==pin
    native = [HERE/"G01_Mode_I_V05.wbpj"]
    area = HERE/"G01_L1_NATIVE_AREA.json"
    if area.is_file():
        results = read(area)
        for case in results["cases"]:
            for relative, pin in case["sha256"].items():
                path = HERE/relative
                assert digest(path) == pin
                native.append(path)
                if path.suffix == ".rst":
                    for extra in (".db",".full",".err",".esav",".rdb"):
                        file = path.with_suffix(extra)
                        if file.is_file():
                            native.append(file)
        workbench_archive = HERE/"G01_Mode_I_V05.wbpz"
        with ZipFile(workbench_archive) as archive:
            assert "G01_Mode_I_V05.wbpj" in archive.namelist()
            for case in results["cases"]:
                for relative, pin in case["sha256"].items():
                    if relative.endswith(".rst"):
                        with archive.open(relative) as stream:
                            assert hashlib.file_digest(stream,"sha256").hexdigest()==pin
        native.append(workbench_archive)
    for folder in HERE.glob("A03_*"):
        native.extend(path for path in folder.rglob("*.h5") if path.is_file())
    native.extend(HERE.glob("A03_CONTINUATION_*.cas"))
    return {"native_files":[record(p) for p in sorted(set(native))],
            "source_dependencies":[record(p) for p in sorted(set(source_files))],
            "candidate_registry_parity":workbook_parity(),
            "workbench_binary_archive": next((p.name for p in native if p.suffix==".wbpz"), None)}


def seal():
    manifest = build_manifest()
    with (HERE/"NATIVE_MANIFEST.json").open("x",encoding="utf8") as out:
        json.dump(manifest,out,indent=2)
    decision = read(HERE/"SCIENTIFIC_ADMISSION_STATUS.json")
    assert decision["Gate_6A_original"]=="REJECTED" and decision["Gate_6A_revised"]=="PROPOSED_NOT_APPROVED"
    assert decision["counts"]["candidates"]==240 and decision["counts"]["production_CFD_admitted"]==0
    suffixes = {".py",".m",".mjs",".md",".json",".csv",".png",".txt",".log",".xlsx",".wbjn",
                ".wbpj",".npz",".inp",".msh",".cas",".h5",".trn",".err",".mntr",".out"}
    excludes = {"MCP_READ_ONLY_RECEIPTS.json","PACKAGE_VERIFICATION.json","SecInput.txt"}
    roots = [*HERE.glob("A03_*"), HERE/"FLUENT_CIRCLE_INITIALIZATION"]
    candidates = list(HERE.iterdir())
    for folder in roots:
        if folder.is_dir():
            candidates.extend(folder.rglob("*"))
    for source in manifest["native_files"]:
        path = ROOT/source["project_relative"]
        if path.suffix in {".err",".mntr",".out",".csv"}:
            candidates.append(path)
    payload = sorted(set(path for path in candidates if path.is_file() and path.suffix in suffixes
                         and path.name not in excludes and not path.name.startswith(("cleanup","fluent-"))))
    entries = [{"name":p.relative_to(HERE).as_posix(),"bytes":p.stat().st_size,
                "sha256":digest(p)} for p in payload]
    package = HERE/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
    with ZipFile(package,"x",ZIP_DEFLATED,compresslevel=5) as archive:
        for p, member in zip(payload, entries, strict=True):
            archive.write(p,member["name"])
        archive.writestr(MANIFEST,json.dumps(entries,indent=2))
    result = {"verified_payload_files": verify(package), "sha256":digest(package),
              "registry_parity":manifest["candidate_registry_parity"],
              "verified_native_file_records":len(manifest["native_files"]),
              "verified_source_dependencies":len(manifest["source_dependencies"])}
    with (HERE/"PACKAGE_VERIFICATION.json").open("x",encoding="utf8") as out:
        json.dump(result,out,indent=2)
    print(result)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify",type=Path)
    args = parser.parse_args()
    if args.verify:
        print(f"Verified {verify(args.verify)} V05 package payload files")
    else:
        seal()
