"""Verify the archived evidence and scientific admission without launching solvers."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

from common import HERE, data, safe, sha


def check_files(records,root):
    keys=set()
    for r in records:
        p=safe(root,r["path"])
        casefold=p.relative_to(root.resolve()).as_posix().casefold()
        if casefold in keys or not p.is_file() or p.stat().st_size!=r["size"] or sha(p)!=r["sha256"]:
            raise ValueError("Duplicate, absent or changed bytes: "+r["path"])
        keys.add(casefold)
    return len(keys)


def archive_contents(path, entries):
    with ZipFile(path) as z:
        files=z.namelist()
        names={r["path"] for r in entries}|{"DELIVERED_MANIFEST.json"}
        if len(files)!=len(names) or set(files)!=names or json.loads(z.read("DELIVERED_MANIFEST.json"))!=entries:
            raise ValueError("Archive layout or manifest changed")
        for r in entries:
            safe(HERE,r["path"])
            with z.open(r["path"]) as f:
                if z.getinfo(r["path"]).file_size!=r["size"] or hashlib.file_digest(f,"sha256").hexdigest()!=r["sha256"]:
                    raise ValueError("Archive member checksum changed: "+r["path"])
        return len(names)


def verify(live_root=None):
    manifest=data(HERE/"DELIVERED_MANIFEST.json")
    packed=check_files(manifest,HERE)
    bin_manifest=data(HERE/"NATIVE_FILE_INDEX.json")
    original=0
    live=0
    members=None
    if live_root:
        root=Path(live_root).resolve()
        original=check_files(data(HERE/"SOURCE_PINS.json"),root)
        live=check_files(bin_manifest,root)
    archive=HERE/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
    if archive.is_file():
        known=data(HERE/"PACKAGE_SHA256.json")
        if known["size"]!=archive.stat().st_size or known["sha256"]!=sha(archive):
            raise ValueError("Evidence ZIP digest changed")
        members=archive_contents(archive,manifest)
    process=subprocess.run([sys.executable,"-B","-m","unittest","-q","test_stage6c6.py"],cwd=HERE,
                           capture_output=True,text=True,timeout=60)
    if process.returncode:
        raise RuntimeError(process.stdout+process.stderr)
    report=data(HERE/"STAGE6C6_ADMISSION.json")
    return dict(
        delivered_files_verified=packed,ZIP_members_verified=members,historical_sources_verified=original,
        local_native_files_verified=live,local_native_files_indexed=len(bin_manifest),
        packaged_native_fracture_results=sum(r["packaged"] for r in bin_manifest),
        tests=next(line for line in (process.stdout+process.stderr).splitlines() if line.startswith("Ran ")),
        Gate_6A_original=report["Gate_6A_original"],Gate_6A_revised=report["Gate_6A_revised"],
        determination=report["determination"],Stage_6D=report["stage_6D"],Stage_7=report["stage_7"],
        candidates=report["campaign"]["candidate_cases"],solver_launches=0)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--live-root")
    print(json.dumps(verify(p.parse_args().live_root),indent=2))
