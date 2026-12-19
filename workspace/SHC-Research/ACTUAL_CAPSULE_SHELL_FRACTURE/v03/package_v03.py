"""Build a verified archive containing only the reproducible V03 evidence."""

from hashlib import file_digest
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


HERE = Path(__file__).resolve().parent
MECH = Path("Sealed_Blind_Slit_files/dp0/SYS-1/MECH")
FILENAMES = [
    "FROZEN_NATIVE_ACCEPTANCE.json", "MECHANICAL_PREVIEW.dat", "MECHANICAL_FINAL_PREVIEW.dat",
    "MECHANICAL_PRE_SOLVE_RECEIPT.json", "MECHANICAL_NATIVE_SOLVE.log", "WORKBENCH_CONFIGURATION.log",
    "WORKBENCH_NATIVE_EXECUTION.log", "Sealed_Blind_Slit.wbpj", "Sealed_Blind_Slit.wbpz",
    "prepare_v03.py", "configure_fixture.wbjn", "configure_mechanical.py",
    "solve_fixture.wbjn", "g01_guarded_workbench_solve.py", "fixture_import.cdb",
    "SEALED_SLIT_COMMAND.inp", "SEALED_SLIT_READBACK.inp", "verify_fixture.py", "verify_v03.py",
    "test_geometry_readback.py", "REPLAY_AND_TEST_RECORD.txt", "NATIVE_FIXED_TOPOLOGY_DECISION.json",
    "NATIVE_GEOMETRY_PRESSURE_MASS_WORK.csv", "NATIVE_FIXED_TOPOLOGY_VERIFICATION.md", "package_v03.py",
    *(MECH / name for name in (
        "file.rst", "file0.err", "solve.out", "ds.dat",
        "sealed_slit_native.csv", "sealed_slit_native_geometry.csv",
    )),
]


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def main():
    decision = json.loads((HERE / "NATIVE_FIXED_TOPOLOGY_DECISION.json").read_text())
    assert decision["v02_preserved"] and not decision["physical_G01_gate_promoted"]
    assert decision["saved_states"] == 40 and decision["precision"]["raw_TVOL_float32_matches_geometry"] == 40
    assert not decision["precision"]["raw_TVOL_unchanged_criterion_passes"]
    assert not decision["precision"]["mass_precision_resolves_frozen_tolerance"]
    for entry in decision["native_evidence"]:
        assert digest(HERE / entry["path"]) == entry["sha256"]
    paths = [HERE / name for name in FILENAMES]
    manifest = HERE / "EVIDENCE_MANIFEST.json"
    with manifest.open("x", encoding="utf-8") as handle:
        json.dump([{"path": file.relative_to(HERE).as_posix(), "bytes": file.stat().st_size, "sha256": digest(file)}
                   for file in paths], handle, indent=2)
        handle.write("\n")
    paths.append(manifest)
    archive = HERE / "V03_REPRODUCIBLE_EVIDENCE.zip"
    with ZipFile(archive, "x", compression=ZIP_DEFLATED, compresslevel=7) as bundle:
        for file in paths:
            bundle.write(file, file.relative_to(HERE).as_posix())
    with ZipFile(archive) as bundle:
        assert bundle.testzip() is None
        assert len(bundle.namelist()) == len(paths)
        for file in paths:
            with bundle.open(file.relative_to(HERE).as_posix()) as member:
                assert file_digest(member, "sha256").hexdigest() == digest(file)
    print(json.dumps({"archive_entries": len(paths), "bytes": archive.stat().st_size, "sha256": digest(archive)}))


if __name__ == "__main__":
    main()
