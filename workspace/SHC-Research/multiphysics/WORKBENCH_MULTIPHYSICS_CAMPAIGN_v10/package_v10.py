"""Package single-project evidence and check portable and native digests."""

import argparse
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RETRY = HERE / "FULL_NEWTON_RETRY"
ZIP = HERE / "REPRODUCIBLE_EVIDENCE_PACKAGE.zip"


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def encoded(data):
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def safe_name(name):
    path = PurePosixPath(name)
    assert not path.is_absolute() and ".." not in path.parts and "\\" not in name and ":" not in name
    return path


def evidence_index():
    index = {}

    def add(path, expected=None):
        relative = path.relative_to(ROOT).as_posix()
        safe_name(relative)
        if relative not in index:
            index[relative] = {
                "path": relative, "bytes": path.stat().st_size, "sha256": digest(path)
            }
        if expected is not None:
            assert index[relative]["sha256"] == expected, relative

    assignment_csv = HERE / "PMMA_ASSIGNMENT_AUDIT.csv"
    with assignment_csv.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            add(ROOT / safe_name(row["path"]), row["sha256"])
    material = load(HERE / "MATERIAL_DATA/G01_PMMA_MATERIAL_MODEL.json")
    for record in material["source_pins"]:
        add(ROOT / safe_name(record["path"]), record["sha256"])
    failure = load(HERE / "G01_PMMA_MODIFIED_NEWTON_FAILURE.json")
    for record in failure["evidence"]:
        add(HERE / safe_name(record["path"]), record["sha256"])
    complete = load(HERE / "G01_PMMA_SHELL_SENSITIVITY.json")
    for record in complete["native_files"]:
        add(HERE / safe_name(record["path"]), record["sha256"])
    for mesh in load(HERE / "G01_PMMA_INTERFACE_V10.json")["meshes"]:
        for source in mesh["source_records"]:
            add(HERE.parent / safe_name(source["path"]), source["sha256"])
    fluent = load(HERE / "FLUENT_V10_READ_ONLY_GATE.json")
    for record in fluent["hashed_native_evidence"]:
        add(ROOT / safe_name(record["path"]), record["sha256"])
    for directory in (HERE, RETRY):
        for path in directory.iterdir():
            if path.is_file() and path.suffix in {".wbpj", ".wbpz", ".cdb", ".dat", ".rst"}:
                add(path)
        project = directory / "G01_Mode_I_V10_files"
        for path in project.rglob("*"):
            if path.is_file() and path.suffix.lower() in {".rst", ".mechdb", ".out", ".err", ".gst", ".cdb"}:
                add(path)
    v09 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09")
    prior = {r["path"]: r["sha256"] for r in load(v09 / "NATIVE_MANIFEST.json")["files"]}
    for p in (v09 / "G01_Mode_I_V09.wbpz", v09 / "G01_Mode_I_V09_files/dp0/SYS-1/MECH/file.rst"):
        add(p, prior[p.relative_to(ROOT).as_posix()])
    return sorted(index.values(), key=lambda row: row["path"])


def collect():
    allowed = {".md", ".py", ".m", ".mjs", ".wbjn", ".inp", ".json", ".csv", ".png", ".xlsx", ".log"}
    private = {"MCP_READ_ONLY_RECEIPTS.json", "MCP_READ_ONLY_TRANSPORT.log",
               "MATLAB_V10_MCP_01.json", "PACKAGE_VERIFICATION.json"}
    files = []
    for directory in (HERE, RETRY, HERE / "MATERIAL_DATA", HERE / "WORKBOOK_PREVIEWS"):
        if directory.is_dir():
            files.extend(path for path in directory.iterdir()
                         if path.is_file() and path.suffix in allowed and path.name not in private)
    return sorted(files)


def verify(native):
    with ZipFile(ZIP) as archive:
        names = archive.namelist()
        assert len(set(names)) == len(names) and archive.testzip() is None
        content = json.loads(archive.read("PACKAGE_SHA256.json"))
        assert set(content) | {"PACKAGE_SHA256.json"} == set(names)
        for name, expected in content.items():
            safe_name(name)
            assert hashlib.sha256(archive.read(name)).hexdigest() == expected
        records = json.loads(archive.read("NATIVE_MANIFEST.json"))["files"]
        for record in records:
            current = ROOT / safe_name(record["path"])
            if native:
                assert current.stat().st_size == record["bytes"] and digest(current) == record["sha256"]
    return {"status": "PASS", "members": len(names), "portable_hashes_verified": len(content),
            "indexed_files": len(records), "indexed_files_reverified": native}


def build():
    index = evidence_index()
    assert not ZIP.exists(), ZIP
    with (HERE / "NATIVE_MANIFEST.json").open("xb") as stream:
        stream.write(encoded({
            "path_base": "SHC-Research",
            "files": index,
            "scope": "Original epoxy–PMMA project only. Failed and successful V10 solver attempts retained.",
        }))
    content = {}
    with ZipFile(ZIP, "x", compression=ZIP_DEFLATED, compresslevel=6) as archive:
        for source in collect():
            name = source.relative_to(HERE).as_posix()
            safe_name(name)
            data = source.read_bytes()
            archive.writestr(name, data)
            content[name] = hashlib.sha256(data).hexdigest()
        archive.writestr("PACKAGE_SHA256.json", encoded(content))
    result = verify(False)
    with (HERE / "PACKAGE_VERIFICATION.json").open("xb") as stream:
        stream.write(encoded(result))
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=("build", "verify"))
    cli.add_argument("--native", action="store_true")
    args = cli.parse_args()
    print(json.dumps(build() if args.command == "build" else verify(args.native), indent=2))
