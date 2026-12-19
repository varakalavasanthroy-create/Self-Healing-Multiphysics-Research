"""Workspace confinement and immutable artifact storage."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any

from .errors import PathSafetyError


def ensure_within(path: Path, root: Path) -> Path:
    path, root = Path(path), Path(root).resolve()
    resolved = path.resolve()
    if resolved != root and root not in resolved.parents:
        raise PathSafetyError(f"Path escapes allowed root: {path}")
    # Reject symlinks/junctions, even when their destinations happen to be inside.
    for candidate in (path, *path.parents):
        if candidate.is_symlink() or (hasattr(candidate, "is_junction") and candidate.is_junction()):
            raise PathSafetyError(f"Symlink or junction is not an allowed output: {candidate}")
        if candidate.resolve() == root:
            break
    if any(part.lower() in {".git", ".codex", ".agents", ".aws"} for part in resolved.relative_to(root).parts):
        raise PathSafetyError("Agent outputs cannot use protected configuration directories")
    return resolved


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return value


def canonical_json(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def write_json_once(path: Path, value: Any, root: Path) -> str:
    target = ensure_within(path, root)
    target.parent.mkdir(parents=True, exist_ok=True)
    data = canonical_json(value)
    # Exclusive creation makes attempts append-only; failed attempts are retained.
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    return hashlib.sha256(data).hexdigest()
