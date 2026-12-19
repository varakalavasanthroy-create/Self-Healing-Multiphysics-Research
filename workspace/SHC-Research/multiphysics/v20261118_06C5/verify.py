"""Read-only evidence verifier. Uses packaged fields and does not dispatch a solver."""

import argparse
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

from common import HERE, load, safe, sha


def verify_files(records, root):
    seen = set()
    for record in records:
        file = safe(root, record["path"])
        key = file.relative_to(root.resolve()).as_posix().casefold()
        if key in seen or not file.is_file() or file.stat().st_size != record["size"] or sha(file) != record["sha256"]:
            raise ValueError("Duplicate, missing or changed artifact: " + record["path"])
        seen.add(key)
    return len(seen)


def verify_archive(path, entries):
    expected = {e["path"]: e for e in entries}
    digest = HERE / "PACKAGE_SHA256.json"
    if digest.is_file() and sha(path) != load(digest)["sha256"]:
        raise ValueError("ZIP digest differs")
    with ZipFile(path) as z:
        filenames = z.namelist()
        expected_names = set(expected) | {"DELIVERED_MANIFEST.json"}
        if len(filenames) != len(expected_names) or set(filenames) != expected_names:
            raise ValueError("ZIP content differs from the manifest")
        if json.loads(z.read("DELIVERED_MANIFEST.json")) != entries:
            raise ValueError("ZIP manifest differs")
        for name, p in expected.items():
            safe(HERE, name)
            with z.open(name) as stream:
                if z.getinfo(name).file_size != p["size"] or hashlib.file_digest(stream, "sha256").hexdigest() != p["sha256"]:
                    raise ValueError("ZIP member failed SHA-256: " + name)
    return len(filenames)


def verify(live_root=None):
    entries = load(HERE / "DELIVERED_MANIFEST.json")
    manifest_count = verify_files(entries, HERE)
    source = load(HERE / "BASELINE_SNAPSHOT_MANIFEST.json")
    historic_packaged = verify_files(source["packaged"], HERE / "BASELINE_SNAPSHOT")
    external = load(HERE / "NATIVE_BINARY_INDEX.json")
    live_count, native_count = 0, 0
    if live_root is not None:
        live = Path(live_root).resolve()
        live_count = verify_files(source["packaged"] + source["referenced_only"], live)
        native_count = verify_files(external, live)
    archive = HERE / "REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
    members = verify_archive(archive, entries) if archive.is_file() else None
    m = load(HERE / "REVISED_CONTACT_ADMISSION_PROPOSAL.json")
    with (HERE / "CORRECTED_240_CASE_REGISTRY.csv").open(encoding="utf-8-sig", newline="") as f:
        ids = [r["case_id"] for r in csv.DictReader(f)]
    expected = {f"G{i:02d}_C{j:02d}_M{k}" for i in range(1, 13) for j in range(1, 6) for k in range(1, 5)}
    if len(ids) != 240 or set(ids) != expected or m["campaign"]["capsule_CFD_admitted"]:
        raise ValueError("Canonical registry damaged or unauthorized CFD promotion")
    if m["Gate_6A_original"] != "REJECTED" or m["Gate_6A_revised"] != "PROPOSED_NOT_APPROVED" or m["stage_6D_native_dispatch"]:
        raise ValueError("Unauthorized change to scientific admission")
    test = subprocess.run([sys.executable, "-B", "-m", "unittest", "-q", "test_stage6c5.py"],
                          cwd=HERE, capture_output=True, text=True, timeout=60)
    if test.returncode:
        raise RuntimeError(test.stdout + test.stderr)
    lines = (test.stdout + test.stderr).splitlines()
    tests_run = next(line for line in lines if line.startswith("Ran "))
    return {"package_hashes_verified": manifest_count, "archive_members_verified": members,
            "historical_snapshot_files_verified": historic_packaged, "historical_originals_checked": live_count,
            "external_native_hashes_checked": native_count, "external_native_files_indexed": len(external),
            "canonical_candidates": len(ids), "verification_tests": tests_run,
            "Gate_6A_original": m["Gate_6A_original"], "Gate_6A_revised": m["Gate_6A_revised"],
            "stage_6D": m["stage_6D"], "campaign": m["campaign"], "solver_launches": 0}


if __name__ == "__main__":
    reader = argparse.ArgumentParser()
    reader.add_argument("--live-root", help="Optionally verify byte identity of original and external native files")
    args = reader.parse_args()
    print(json.dumps(verify(args.live_root), indent=2))
