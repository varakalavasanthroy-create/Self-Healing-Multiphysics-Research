"""Immutable Stage 6C6 evidence and configuration helpers."""

import csv
import datetime
import hashlib
import json
import os
from pathlib import Path, PurePosixPath

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
BASE = HERE.parent / "v20261118_06C5"
MAPDL = Path("C:/Program Files/ANSYS Inc/v261/ansys/bin/winx64/ANSYS261.exe")


def timestamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load(path):
    return Path(path).read_text(encoding="utf-8-sig")


def data(path):
    return json.loads(load(path))


def write(path, contents):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(contents)


def save(path, value):
    write(path, json.dumps(value, indent=2, allow_nan=False, default=lambda x: x.item()) + "\n")


def table(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="") as stream:
        out = csv.DictWriter(stream, fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def safe(root, name):
    portable = name.replace("\\", "/")
    p = PurePosixPath(portable)
    if not portable or p.is_absolute() or ":" in portable or ".." in p.parts:
        raise ValueError("Unsafe package path")
    resolved = (root / Path(*p.parts)).resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError("Package path escapes root")
    return resolved


def receipt(path, root):
    return dict(path=path.relative_to(root).as_posix(), size=path.stat().st_size, sha256=sha(path))


def new_deck(name, lines, metadata):
    run = HERE / "NATIVE" / name
    run.mkdir(parents=True, exist_ok=False)
    write(run / "case.inp", "\n".join(lines) + "\n")
    save(run / "INPUT.json", {
        **metadata, "case": name, "deck_sha256": sha(run / "case.inp"),
        "run_plan_sha256": sha(HERE / "RUN_PLAN.json"),
        "historical_criteria_sha256": sha(HERE / "FROZEN_REVISED_ACCEPTANCE_CRITERIA.json"),
    })
    return run


def node_cmd(number, point):
    return "N," + str(number) + "," + ",".join(f"{v:.16e}" for v in point)
