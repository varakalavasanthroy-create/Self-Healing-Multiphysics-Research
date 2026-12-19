"""Seal V06 evidence and verify archive integrity, native files and registry parity."""
import argparse
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
V04 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04")
V05 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05")
V02 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02")
PAYLOAD = "PACKAGE_PAYLOAD_SHA256.json"
NS = {"w": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def record(path, name):
    return {name: path.relative_to(HERE if name == "name" else ROOT).as_posix(),
            "bytes": path.stat().st_size, "sha256": digest(path)}


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, value):
    with path.open("x", encoding="utf-8") as f:
        json.dump(value, f, indent=2)


def verify_package(path):
    with ZipFile(path) as package:
        manifest = json.loads(package.read(PAYLOAD))
        names = package.namelist()
        assert len(names) == len(set(names))
        assert set(names) == {row["name"] for row in manifest} | {PAYLOAD}
        for row in manifest:
            name = row["name"]
            rel = PurePosixPath(name)
            assert not rel.is_absolute() and ".." not in rel.parts and ":" not in name and chr(92) not in name
            assert package.getinfo(name).file_size == row["bytes"]
            with package.open(name) as f:
                assert hashlib.file_digest(f, "sha256").hexdigest() == row["sha256"], name
    return len(manifest)


def workbook_parity():
    with (HERE/"UPDATED_240_CASE_REGISTRY.csv").open(encoding="utf-8-sig", newline="") as f:
        registry = list(csv.reader(f))
    assert len(registry) == 241 and len({row[0] for row in registry[1:]}) == 240
    assert digest(HERE/"UPDATED_240_CASE_REGISTRY.csv") == digest(V05/"UPDATED_240_CASE_REGISTRY.csv")
    spec = load(HERE/"WORKBOOK_INPUT.json")
    with ZipFile(HERE/"MATLAB_MECHANICAL_FLUENT_COMPARISON.xlsx") as book:
        assert book.testzip() is None
        sheets = ET.fromstring(book.read("xl/workbook.xml")).findall("w:sheets/w:sheet", NS)
        assert [s.get("name") for s in sheets] == ["Stage status", "Validation", "Candidate registry"]
        for number, expected in ((1,len(spec["stages"])), (2,len(spec["metrics"])), (3,241)):
            rows = ET.fromstring(book.read(f"xl/worksheets/sheet{number}.xml")).findall("w:sheetData/w:row", NS)
            assert len(rows) == expected
        strings = []
        if "xl/sharedStrings.xml" in book.namelist():
            strings = ["".join(t.text or "" for t in s.findall(".//w:t", NS))
                       for s in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        for row, expected in zip(rows, registry, strict=True):
            extracted = [""]*len(expected)
            for col in row.findall("w:c", NS):
                index = ord(col.get("r")[0])-65
                val = col.findtext("w:v", default="", namespaces=NS)
                if col.get("t") == "s":
                    val = strings[int(val)]
                elif col.get("t") == "inlineStr":
                    val = "".join(t.text or "" for t in col.findall(".//w:t", NS))
                extracted[index] = val
            assert extracted == expected
    return 240


def seal():
    state = load(HERE/"SCIENTIFIC_ADMISSION_STATUS.json")
    assert state["Gate_6A_original"] == "REJECTED" and state["G01_stage_7_propagation"].startswith("BLOCKED")
    assert state["counts"]["candidates"] == 240 and state["counts"]["production_CFD_admitted"] == 0
    scaling = load(HERE/"G01_V06_SCALING.json")
    for prefix in ("MATLAB_V06", "MATLAB_FLUENT_V06"):
        matlab = load(HERE/f"{prefix}_MCP_01.json")
        assert matlab["inputs_unchanged"] and not matlab["response"].get("isError")
        assert digest(HERE/f"{prefix}_RESULTS.json") == matlab["result_sha256"]
        for rel, pin in matlab["input_sha256"].items():
            assert digest(ROOT/rel) == pin
    index = {}
    local_native = []
    new_project = HERE/"G01_Mode_I_V06.wbpj"
    archive_path = new_project.with_suffix(".wbpz")
    native_report = {"workbench_project": record(new_project,"project_relative"),
                     "workbench_archive": record(archive_path,"project_relative")}
    with ZipFile(archive_path) as archive:
        assert new_project.name in archive.namelist()
        for case in scaling["cases"].values():
            for relative, pin in case["source_files"].items():
                path = HERE/relative
                assert digest(path) == pin, relative
                index[path] = pin
                if path.suffix != ".rst":
                    local_native.append(path)
                    continue
                with archive.open(relative) as f:
                    assert hashlib.file_digest(f, "sha256").hexdigest() == pin
                for suffix in (".db", ".full", ".esav", ".rdb", ".err", ".log"):
                    companion = path.with_suffix(suffix)
                    if companion.is_file():
                        index[companion] = digest(companion)
                        if suffix in (".err", ".log"):
                            local_native.append(companion)
    files = [V05/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip", V05/"PACKAGE_VERIFICATION.json",
             V05/"G01_L1_NATIVE_AREA.json", V05/"MODE_I_ADMISSION_BASIS.md",
             V05/"UPDATED_240_CASE_REGISTRY.csv", V05/"MATLAB_EPOXY_FRACTURE_PROVENANCE.md",
             V04/"G01_NATIVE_AREA_CROSSCHECK.json", V04/"G01_PHYSICAL_GAP_HISTORY.json",
             V04/"gap_common_projection.py", V04/"A03_ITERATION_PROBE_01/EXECUTION.json",
             V05/"A03_CONTINUATION_VENT_REFINEMENT_03/step_11_failed.npz",
             V05/"A03_CONTINUATION_VENT_REFINEMENT_03/refined_start_15ns.npz"]
    assert digest(files[0]) == load(files[1])["sha256"]
    for folder in HERE.glob("A03_VOF_*"):
        for name, pin in load(folder/"PLAN.json")["source_sha256"].items():
            source = V02/name
            assert digest(source) == pin
            files.append(source)
        result = folder/"EXECUTION.json"
        if result.is_file():
            entry = load(result)
            for suffix, pin in entry["native_output_sha256"].items():
                native_file = folder/("step_11_"+("accepted" if entry["passed"] else "failed")+suffix)
                assert digest(native_file) == pin
                index[native_file] = pin
    native_report["native_files"] = [{"project_relative":p.relative_to(ROOT).as_posix(),
                                      "bytes":p.stat().st_size, "sha256":pin}
                                     for p,pin in sorted(index.items())]
    native_report["source_dependencies"] = [record(p,"project_relative") for p in sorted(set(files))]
    native_report["wbpz_rsts_verified_in_archive"] = len(scaling["cases"])
    native_report["registry_parity"] = workbook_parity()
    save(HERE/"NATIVE_MANIFEST.json",native_report)
    file_types = {".py",".m",".mjs",".md",".json",".csv",".png",".txt",".log",".xlsx",
                  ".wbjn",".wbpj",".npz",".mat",".inp",".h5",".trn",".err",".mntr",".out"}
    factors = list(HERE.iterdir()) + local_native
    for folder in HERE.glob("A03_VOF_*"):
        factors.extend(folder.iterdir())
        if (folder/"READBACK/native_readback.trn").is_file():
            factors.append(folder/"READBACK/native_readback.trn")
    payload = sorted(set(p for p in factors if p.is_file() and p.stat().st_size and p.suffix in file_types
                         and not p.name.startswith(("cleanup", "fluent-"))
                         and p.name not in ("MCP_READ_ONLY_RECEIPTS.json", "PACKAGE_VERIFICATION.json")))
    package = HERE/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
    entries = [record(p, "name") for p in payload]
    assert all(item["bytes"] for item in entries)
    with ZipFile(package,"x",ZIP_DEFLATED,compresslevel=5) as target:
        for path, row in zip(payload,entries,strict=True):
            target.write(path,row["name"])
        target.writestr(PAYLOAD,json.dumps(entries,indent=2))
    receipt = {"payload_files_verified": verify_package(package), "sha256": digest(package),
               "native_files": len(index), "source_dependencies": len(native_report["source_dependencies"]),
               "archived_native_rst_verified": native_report["wbpz_rsts_verified_in_archive"],
               "registry_parity": 240}
    save(HERE/"PACKAGE_VERIFICATION.json",receipt)
    print(json.dumps(receipt,indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify",type=Path)
    args = parser.parse_args()
    if args.verify:
        print(f"Verified {verify_package(args.verify)} payload files")
    else:
        seal()
