"""Create and verify a portable V11 evidence package without copying large native binaries."""

import argparse
from hashlib import file_digest, sha256
import json
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile

from build_validation_data_v11 import (
    FLUENT, G01_RESULT, HERE, MATERIAL, MODE_I, REGISTRY, ROOT, V07, V10, V10_DECISIONS, prior_identity, read,
)

ZIP = HERE / "REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
MANIFEST = HERE / "NATIVE_EXECUTION_MANIFEST.json"
CHECKSUMS = "PACKAGE_SHA256.json"
NATIVE = {".rst", ".rth", ".cdb", ".wbpj", ".wbpz", ".mechdb", ".dat", ".msh", ".h5", ".trn", ".out", ".err", ".gst"}
PORTABLE = {".md", ".py", ".ps1", ".m", ".mjs", ".wbjn", ".inp", ".json", ".csv", ".png", ".xlsx",
            ".log", ".txt", ".msh", ".npz", ".cdb"}
MAX_PORTABLE_BYTES = 15 << 20
PRIVATE_MARKERS = ("mcp_execution", "mcp_read_only", "transport", "server_info", "token", "credential", "secret", "license")


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def safe(path):
    parts = PurePosixPath(path)
    assert path and not parts.is_absolute() and not any(part in {".", ".."} for part in parts.parts)
    assert "\\" not in path and ":" not in path
    return parts


def encoded(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf8")


def source_path(relative):
    candidate = ROOT.joinpath(*safe(relative).parts)
    assert candidate.resolve().is_relative_to(ROOT.resolve()), relative
    return candidate


def is_v11_native(path):
    local = path.relative_to(HERE)
    if path.suffix.lower() not in NATIVE:
        return False
    return not any(part.startswith(".") or part.lower() == "session_files" for part in local.parts)


def native_manifest():
    prior_identity(copy=False)
    pins = {}

    def add(path, category, expected=None):
        rel = path.relative_to(ROOT).as_posix()
        assert source_path(rel).is_file(), rel
        if rel in pins:
            pin = pins[rel]
        else:
            pin = {"path": rel, "bytes": path.stat().st_size, "sha256": digest(path), "scope": category}
            pins[rel] = pin
        if expected is not None:
            assert pin["sha256"] == expected, rel

    # Reverify exact material and historic decision receipts.
    for record in read(MATERIAL)["source_pins"]:
        add(source_path(record["path"]), "V11 material basis", record["sha256"])
    for path in (V10 / REGISTRY, V10 / MODE_I, V10_DECISIONS, V10 / "G01_PMMA_MODIFIED_NEWTON_FAILURE.json",
                 V10 / "G01_PMMA_SHELL_SENSITIVITY.json", V10 / "FLUENT_V10_READ_ONLY_GATE.json"):
        add(path, "Historical V10 evidence")
    for name in (REGISTRY, MODE_I):
        if (HERE / name).is_file():
            add(HERE / name, "Byte-identical preservation receipt", digest(V10 / name))
    for name, expected in read(V10 / MODE_I)["evidence_sha256"].items():
        add(HERE.parent / safe(name), "Stationary Mode I admission", expected)
    for record in read(V10 / "FLUENT_V10_READ_ONLY_GATE.json")["hashed_native_evidence"]:
        add(source_path(record["path"]), "Historical Fluent checkpoint and fixture", record["sha256"])
    for record in read(V10 / "G01_PMMA_MODIFIED_NEWTON_FAILURE.json")["evidence"]:
        add(V10 / safe(record["path"]), "Preserved V10 rejected attempt", record["sha256"])
    for record in read(V10 / "G01_PMMA_SHELL_SENSITIVITY.json")["native_files"]:
        add(V10 / safe(record["path"]), "Preserved V10 full-Newton result", record["sha256"])

    # Reverify prepared and executed V11 numerical inputs against their run receipts.
    mesh = read(FLUENT / "REPORT.json")
    for name, key in (("CFD01_wall_aligned.msh", "fluent_mesh_sha256"),
                      ("MENISCUS_INITIAL_GEOMETRY.npz", "vof_sha256")):
        add(FLUENT / name, "V11 fixture mesh and initialization", mesh[key])
    for receipt in sorted(FLUENT.glob("NATIVE_*/EXECUTION.json")):
        for name, expected in read(receipt)["native_file_sha256"].items():
            add(receipt.parent / safe(name), "V11 Fluent native state", expected)
    projection = HERE / "FIXED_FORCE_PRESSURE_PROJECTION_V11.json"
    if projection.is_file():
        references = read(projection)["cases"]
        for key, directory in (
            ("V07_triangular", V07 / "FLUENT_STATIC_VENT_MENISCUS/CASE"),
            ("V11_wall_quadrilateral", FLUENT / "NATIVE_01"),
        ):
            for kind, extension in (("case", "cas"), ("data", "dat")):
                add(directory / f"endpoint.{extension}.h5", "Fixed-force projection basis",
                    references[key][f"{kind}_sha256"])
    for receipt in sorted(HERE.glob("INTER204_VERIFICATION*/INTER204_VERIFICATION_PLAN.json")):
        for name, expected in read(receipt)["hashes"].items():
            add(receipt.parent / safe(name), "V11 Workbench constitutive fixture input", expected)
    for receipt in sorted(HERE.glob("INTER204_VERIFICATION*/INTER204_NATIVE_LAW_VERIFICATION.json")):
        for name, expected in read(receipt)["native_hashes"].items():
            add(receipt.parent / safe(name), "Verified native constitutive solve", expected)
    topology = HERE / "G01_COHESIVE_TOPOLOGY.json"
    if topology.is_file():
        record = read(topology)
        for name, expected in record["file_sha256"].items():
            path = source_path(record["source_cdb"]) if name == "G01_L0_native_solids.cdb" else HERE / safe(name)
            add(path, "V11 prospective G01 crack topology input", expected)
    across_meshes = HERE / "G01_PROSPECTIVE_COHESIVE_PLANE.json"
    if across_meshes.is_file():
        for record in read(across_meshes)["levels"].values():
            add(source_path(record["source"]), "V11 cross-mesh candidate topology source", record["sha256"])
    plane_traction = HERE / "G01_ARCHIVED_TRACTION_ON_PROSPECTIVE_PLANE.json"
    if plane_traction.is_file():
        tract = read(plane_traction)
        record = tract["frozen_native_reference"]
        add(V10 / safe(record["path"]), "V10 native RST for plane traction readback", record["sha256"])
        add(HERE / "G01_COHESIVE_FACETS.csv", "V11 plane traction scope", tract["facets_sha256"])
        add(HERE / "MATLAB_V11_FRACTURE_SCREEN.json", "V11 matrix law reference", tract["law_sha256"])
    workbench_plan = HERE / "G01_COHESIVE_WORKBENCH/G01_COHESIVE_WORKBENCH_PLAN.json"
    if workbench_plan.is_file():
        planned = read(workbench_plan)
        add(topology, "V11 Workbench cohesive topology", planned["topology_sha256"])
        add(source_path(read(topology)["source_cdb"]), "Original V10 blocked CDB",
            planned["original_mesh_sha256"])
        for name, expected in planned["input_sha256"].items():
            add(workbench_plan.parent / safe(name), "V11 Workbench G01 fracture input", expected)
        receipt = workbench_plan.parent / "G01_MECHANICAL_PRE_SOLVE_RECEIPT.json"
        if receipt.is_file():
            prepared = read(receipt)
            assert prepared["status"] == "PASS" and prepared["verified_constitutive"]
            add(receipt.parent / safe(prepared["deck"]), "Verified G01 native preview", prepared["mechanical_deck_sha256"])
            add(HERE / safe(prepared["fixture_verification_campaign_path"]), "G01 constitutive basis",
                prepared["fixture_verification_sha256"])
    if G01_RESULT.is_file():
        for record in read(G01_RESULT)["native_files"]:
            path = HERE / safe(record["path"])
            assert path.stat().st_size == record["bytes"], record["path"]
            add(path, "Verified G01 native cohesive solve", record["sha256"])

    for path in HERE.rglob("*"):
        if path.is_file() and is_v11_native(path):
            add(path, "V11 native engineering evidence")
    return {"schema_version": 1, "path_base": "SHC-Research",
            "files": sorted(pins.values(), key=lambda record: record["path"])}


def portable_files():
    for path in HERE.rglob("*"):
        small_fluent_state = (path.parent.parent == FLUENT and path.parent.name.startswith("NATIVE_")
                              and path.name in {"initial.cas.h5", "initial.dat.h5", "endpoint.cas.h5", "endpoint.dat.h5",
                                                "endpoint_with_contours.cas.h5", "endpoint_with_contours.dat.h5"})
        if (path.suffix.lower() not in PORTABLE and not small_fluent_state) or not path.is_file():
            continue
        relative = path.relative_to(HERE)
        if any(part.startswith(".") or part == "__pycache__" or part.lower().endswith("_files")
               or part in {"WORKBOOK_PREVIEWS", "session_files"} for part in relative.parts):
            continue
        if any(marker in path.name.lower() for marker in PRIVATE_MARKERS):
            continue
        if path.stat().st_size <= MAX_PORTABLE_BYTES:
            yield path


def verify(native=False):
    with ZipFile(ZIP) as bundle:
        names = bundle.namelist()
        assert len(set(names)) == len(names) and bundle.testzip() is None
        for name in names:
            safe(name)
        checksums = json.loads(bundle.read(CHECKSUMS))
        assert set(checksums) | {CHECKSUMS} == set(names)
        for name, expected in checksums.items():
            assert sha256(bundle.read(name)).hexdigest() == expected, name
        records = json.loads(bundle.read(MANIFEST.name))["files"]
        if native:
            for record in records:
                source = source_path(record["path"])
                assert source.stat().st_size == record["bytes"]
                assert digest(source) == record["sha256"], record["path"]
    return {"members": len(names), "portable_hashes_verified": len(checksums),
            "native_and_historical_pins": len(records), "reverified_pins": native, "status": "PASS"}


def build(native=False):
    required = (HERE / REGISTRY, HERE / MODE_I, HERE / "UNIFIED_VALIDATION_V11.xlsx")
    assert all(path.is_file() for path in required), "Final workbook and preservation receipts are required"
    assert not ZIP.exists() and not MANIFEST.exists(), "Use verify for an existing immutable package"
    manifest = native_manifest()
    with MANIFEST.open("xb") as stream:
        stream.write(encoded(manifest))
    checksums = {}
    with ZipFile(ZIP, "x", compression=ZIP_DEFLATED, compresslevel=6) as bundle:
        for path in sorted(portable_files()):
            name = path.relative_to(HERE).as_posix()
            safe(name)
            content = path.read_bytes()
            bundle.writestr(name, content)
            checksums[name] = sha256(content).hexdigest()
        bundle.writestr(CHECKSUMS, encoded(checksums))
    return verify(native=native)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=("index", "build", "verify"))
    cli.add_argument("--native", action="store_true", help="Rehash the native and historical files on disk")
    args = cli.parse_args()
    if args.command == "index":
        print(json.dumps({"files_checked": len(native_manifest()["files"])}))
    else:
        print(json.dumps(build(native=args.native) if args.command == "build" else verify(native=args.native), indent=2))
