"""Stage 6C5 paths, immutable writes, and portable evidence helpers."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")

import csv
import datetime
import hashlib
import json
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
BASE = HERE.parent / "v20261118_06C4"
EXPORTS = HERE.parent / "v20261118_06C4_02"
ORIGINAL = BASE / "NATIVE_CONTACT_ATTEMPTS/ORIGINAL_CYLINDER_PURE_LM"
EXE = Path("C:/Program Files/ANSYS Inc/v261/ansys/bin/winx64/ANSYS261.exe")
AXES = ("UX", "UY", "UZ")


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def save(path, data):
    note(path, json.dumps(data, indent=2, allow_nan=False, default=lambda value: value.item()) + "\n")


def note(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(text)


def csvout(path, rows):
    with Path(path).open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def safe(root, relative):
    name = str(relative).replace("\\", "/")
    parts = PurePosixPath(name)
    if parts.is_absolute() or ":" in name or ".." in parts.parts:
        raise ValueError("Unsafe evidence path")
    path = (root / Path(*parts.parts)).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Evidence path is outside the requested root")
    return path

