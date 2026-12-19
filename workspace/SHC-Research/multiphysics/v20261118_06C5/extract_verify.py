"""Prove the ZIP works in a fresh directory, independently of the live sources."""

import json
import subprocess
import sys
from zipfile import ZipFile

from common import HERE, ROOT, load, note, safe, save
from verify import verify_archive

manifest = load(HERE / "DELIVERED_MANIFEST.json")
expected = [r["path"] for r in manifest] + ["DELIVERED_MANIFEST.json"]
archive = HERE / "REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
destination = HERE / "CLEAN_EXTRACTION_A01"
members = verify_archive(archive, manifest)
destination.mkdir(exist_ok=False)
with ZipFile(archive) as zipped:
    for name in expected:
        file = safe(destination, name)
        file.parent.mkdir(parents=True, exist_ok=True)
        with file.open("xb") as out, zipped.open(name) as inp:
            for chunk in iter(lambda: inp.read(1 << 20), b""):
                out.write(chunk)
command = [sys.executable, "-B", str(destination / "verify.py")]
offline = subprocess.run(command, cwd=destination, timeout=60, capture_output=True, text=True)
live_command = [*command, "--live-root", str(ROOT)]
live = subprocess.run(live_command, cwd=destination, timeout=60, capture_output=True, text=True)
note(HERE / "CLEAN_VERIFICATION.log",
     f"{subprocess.list2cmdline(command)}\nexit {offline.returncode}\n{offline.stdout}{offline.stderr}\n" +
     f"{subprocess.list2cmdline(live_command)}\nexit {live.returncode}\n{live.stdout}{live.stderr}")
if offline.returncode or live.returncode:
    raise RuntimeError("Clean-extraction verification failed. See CLEAN_VERIFICATION.log.")
save(HERE / "CLEAN_VERIFICATION.json",
     {"clean_extract_archive_members": members, "offline": json.loads(offline.stdout), "live": json.loads(live.stdout)})
print(live.stdout)
