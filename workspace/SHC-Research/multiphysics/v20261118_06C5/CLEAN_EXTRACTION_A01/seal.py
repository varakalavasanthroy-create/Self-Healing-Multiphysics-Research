"""Create the immutable evidence ZIP and index external native binary evidence."""

import shutil
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from common import BASE, EXPORTS, HERE, ROOT, load, now, safe, save, sha


NATIVE_BINARY = {".rst", ".full", ".db", ".rdb", ".esav", ".ldhi", ".r001", ".dsp"}
CONTENT = {".csv", ".json", ".md", ".npz", ".inp", ".out", ".log", ".err", ".hb", ".mapping", ".txt", ".py", ".png", ".mntr"}
EVIDENCE_DIRS = ("BENCHMARKS", "LIFTING", "NATIVE_READONLY", "FIGURES", "TEST_ATTEMPTS",
                 "BENCHMARK_CORRECTIONS", "PRELAUNCH_CORRECTIONS", "BASELINE_SNAPSHOT")


def artifact(path, parent):
    if path.is_symlink() or not path.resolve().is_relative_to(parent.resolve()):
        raise PermissionError("Invalid evidence artifact path")
    return {"path": path.relative_to(parent).as_posix(), "size": path.stat().st_size, "sha256": sha(path)}


def portable_source_subset():
    checked = load(HERE / "SOURCE_MANIFEST.json")["files"]
    available = {r["path"]: r for r in checked}
    # Small additional sources used in the scoped patch, legacy warnings and
    # status audit. The original baseline remains separate from this snapshot.
    supplement = [
        path
        for batch in ("A01", "A02")
        for path in (EXPORTS / "NATIVE_MATRIX_EXPORTS" / batch).iterdir()
        if path.suffix.lower() in {".inp", ".out", ".err", ".log", ".json"}
    ]
    supplement.extend(BASE / "NATIVE_CONTACT_ATTEMPTS" / case / "ANALYSIS_V2/RESULTS.json"
                      for case in ("PURE_LM_NODAL", "PURE_LM_N8", "PURE_LM_N12"))
    supplement.extend(BASE / "NATIVE_CONTACT_ATTEMPTS" / case / "patch.db"
                      for case in ("PURE_LM_NODAL", "PURE_LM_N8", "PURE_LM_N12", "AL_GAUSS", "ORIGINAL_CYLINDER_PURE_LM")
                      if (BASE / "NATIVE_CONTACT_ATTEMPTS" / case / "patch.db").is_file())
    supplement += [
        EXPORTS / "COARSE_NATIVE_OPERATOR_RESULTS.json",
        EXPORTS / "REFINED_NATIVE_OPERATOR_RESULTS.json",
        EXPORTS / "INDEPENDENT_SPECTRAL_RECHECK.json",
        EXPORTS / "FOURTEEN_STAGE_STATUS.json",
        EXPORTS / "ORIGINAL_NATIVE_INTERFACE_CLASSIFICATION.json",
        HERE.parent / "v20261116_03/TRANSFER_CHECK.json",
    ]
    for path in supplement:
        item = artifact(path, ROOT)
        available.setdefault(item["path"], item)
    snapshot = HERE / "BASELINE_SNAPSHOT"
    snapshot.mkdir(exist_ok=False)
    packaged = []
    native = []
    unbundled = []
    for r in sorted(available.values(), key=lambda x: x["path"]):
        name = r["path"]
        source = safe(ROOT, name)
        if artifact(source, ROOT) != r:
            raise ValueError("Historical file bytes changed: " + name)
        if source.suffix.lower() in NATIVE_BINARY:
            native.append({"absolute_path": str(source), "origin": "HISTORICAL_NATIVE", **r})
        elif source.suffix.lower() == ".zip" or "toolchain_integration_" in name:
            unbundled.append({"reason": "Prior package or tool inventory retained at original path", **r})
        else:
            out = safe(snapshot, name)
            out.parent.mkdir(parents=True, exist_ok=True)
            with out.open("xb") as target, source.open("rb") as content:
                shutil.copyfileobj(content, target)
            if sha(out) != r["sha256"]:
                raise IOError("Bad evidence snapshot copy")
            packaged.append(r)
    save(HERE / "BASELINE_SNAPSHOT_MANIFEST.json", {
        "packaged": packaged, "referenced_only": unbundled, "historical_native_external": len(native),
        "original_pins": len(checked), "utc": now(),
    })
    return native


def main():
    archive = HERE / "REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
    if archive.exists() or (HERE / "DELIVERED_MANIFEST.json").exists():
        raise FileExistsError("Evidence is already sealed")
    native = portable_source_subset()
    for name in ("BENCHMARKS", "LIFTING", "NATIVE_READONLY"):
        for file in sorted((HERE / name).rglob("*"), key=str):
            if file.is_file() and file.suffix.lower() in NATIVE_BINARY:
                native.append({"absolute_path": str(file.resolve()), "origin": "STAGE6C5_NATIVE", **artifact(file, ROOT)})
    save(HERE / "NATIVE_BINARY_INDEX.json", native)

    files = [p for p in HERE.iterdir() if p.is_file() and p.suffix.lower() in CONTENT]
    for name in EVIDENCE_DIRS:
        files.extend(p for p in (HERE / name).rglob("*") if p.is_file() and p.suffix.lower() in CONTENT)
    entries = [artifact(f, HERE) for f in sorted(files, key=lambda p: p.relative_to(HERE).as_posix())]
    if len({m["path"].casefold() for m in entries}) != len(entries):
        raise ValueError("Ambiguous Windows paths found")
    save(HERE / "DELIVERED_MANIFEST.json", entries)
    with ZipFile(archive, "x", compression=ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
        for row in entries:
            z.write(safe(HERE, row["path"]), row["path"])
        z.write(HERE / "DELIVERED_MANIFEST.json", "DELIVERED_MANIFEST.json")
    save(HERE / "PACKAGE_SHA256.json", {**artifact(archive, HERE), "bundled_files": len(entries),
                                        "omitted_native_files": len(native)})
    print(f"Sealed {len(entries)} artifacts; indexed {len(native)} external native binaries.")


if __name__ == "__main__":
    main()
