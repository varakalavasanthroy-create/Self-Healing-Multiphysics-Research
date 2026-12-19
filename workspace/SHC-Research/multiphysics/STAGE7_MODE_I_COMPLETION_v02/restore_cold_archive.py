"""Verify relocated research archives, or restore a chosen archive to its original path."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load_archives():
    items = []
    for name in ("ARCHIVE_RELOCATION.json", "STORAGE_RECOVERY_02.json"):
        path = HERE / "tool_use" / name
        data = json.loads(path.read_text(encoding="utf8"))
        if name == "ARCHIVE_RELOCATION.json":
            items.append({"original_path": data["original_path"], "path": data["destination"],
                          "bytes": data["bytes"], "sha256": data["sha256"]})
        else:
            items.extend(data["archives_relocated"])
    return items


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--restore-name", help="Exact archive filename to copy back if adequate disk space is available.")
    args = cli.parse_args()
    items = load_archives()
    if args.restore_name:
        selected = [item for item in items if Path(item["path"]).name == args.restore_name]
        if len(selected) != 1:
            raise ValueError("Choose one exact filename from the recorded archive list.")
    else:
        selected = items
    for item in selected:
        path = Path(item["path"])
        target = Path(item["original_path"])
        assert target.resolve().is_relative_to(ROOT.resolve())
        assert path.is_file() and path.stat().st_size == item["bytes"] and sha(path) == item["sha256"]
        if args.restore_name:
            assert not target.exists(), "Refuse to overwrite existing evidence."
            reserve = 20 * 2**30
            assert shutil.disk_usage(target.anchor).free >= reserve + item["bytes"], "Restoration must preserve the solver reserve."
            shutil.copy2(path, target)
            assert target.stat().st_size == item["bytes"] and sha(target) == item["sha256"]
        print(json.dumps({"verified": str(path), "original": str(target), "restored": bool(args.restore_name)}))


if __name__ == "__main__":
    main()
