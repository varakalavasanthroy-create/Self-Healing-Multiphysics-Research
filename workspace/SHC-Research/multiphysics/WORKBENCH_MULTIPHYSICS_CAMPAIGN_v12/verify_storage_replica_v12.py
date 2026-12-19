"""Verify the exact inactive L2_A01 replica before releasing disk space."""

from hashlib import file_digest
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "v20261115_02/runs/G01_C01_M1/L2_A01"
ARCHIVE = Path("D:/SHC-Research-Backups/V12_COLD_STORAGE/L2_A01")


def snapshot(directory):
    assert directory.resolve() == directory and directory.is_dir(), directory
    entries = sorted(directory.iterdir())
    assert len(entries) == 24 and all(entry.is_file() and
        not entry.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT for entry in entries)
    return entries


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def main():
    originals, replicas = snapshot(SOURCE), snapshot(ARCHIVE)
    assert [entry.name for entry in originals] == [entry.name for entry in replicas]
    assert json.loads((SOURCE / "execution.json").read_text())["status"] == "UNKNOWN_OUTCOME"
    files = []
    for original, replica in zip(originals, replicas):
        size = original.stat().st_size
        before = original.stat().st_mtime
        assert size == replica.stat().st_size, original
        fingerprint = digest(original)
        assert fingerprint == digest(replica) and original.stat().st_mtime == before, original
        files.append({"name": original.name, "bytes": size, "sha256": fingerprint})
    report = {"status": "VERIFIED_IDENTICAL_REPLICA", "original": str(SOURCE), "destination": str(ARCHIVE),
              "file_count": len(files), "bytes": sum(row["bytes"] for row in files), "files": files}
    for destination in (ARCHIVE.parent / "VERIFIED_COPY_MANIFEST.json", HERE / "L2_A01_STORAGE_REPLICA.json"):
        with destination.open("x", encoding="utf8") as stream:
            json.dump(report, stream, indent=2)
    print(json.dumps({key: value for key, value in report.items() if key != "files"}))


if __name__ == "__main__":
    main()
