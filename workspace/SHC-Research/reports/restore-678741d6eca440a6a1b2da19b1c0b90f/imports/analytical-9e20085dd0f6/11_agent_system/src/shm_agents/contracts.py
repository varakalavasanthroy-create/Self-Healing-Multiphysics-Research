"""Executable boundaries between draft evidence, reviewed inputs and verification."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import math
from pathlib import Path
import re
from typing import Any

from .errors import ApprovalError, ContractError

STATUSES = {"CREATED", "NEEDS_REVIEW", "NEEDS_EVIDENCE", "NOT_EXECUTED", "FAILED", "PASSED", "COMPLETED", "BLOCKED"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def hash_bundle(bundle_dir: Path) -> str:
    root = Path(bundle_dir)
    if not root.is_dir() or root.is_symlink():
        raise ContractError("Bundle must be an existing regular directory")
    digest = hashlib.sha256()
    files = sorted(root.rglob("*"), key=lambda p: p.relative_to(root).as_posix())
    for file in files:
        if file.is_symlink() or (hasattr(file, "is_junction") and file.is_junction()):
            raise ContractError("Bundle cannot contain symlinks or junctions")
        if file.is_file():
            name = file.relative_to(root).as_posix().encode("utf-8")
            digest.update(len(name).to_bytes(8, "big"))
            digest.update(name)
            digest.update(bytes.fromhex(hash_file(file)))
    return digest.hexdigest()


def validate_approval(approval: dict[str, Any] | None, digest: str, review_type: str) -> None:
    if not isinstance(approval, dict):
        raise ApprovalError(f"A human {review_type} approval is required")
    if approval.get("approved") is not True or approval.get("review_type") != review_type:
        raise ApprovalError(f"Approval must explicitly approve {review_type}")
    if approval.get("artifact_sha256") != digest:
        raise ApprovalError("Approval digest does not match the current artifact; review the changed artifact")
    reviewer = approval.get("reviewer")
    if not isinstance(reviewer, str) or not reviewer.strip():
        raise ApprovalError("Approval requires a human reviewer identity")
    try:
        reviewed = datetime.fromisoformat(approval["reviewed_at"].replace("Z", "+00:00"))
        if reviewed.tzinfo is None or reviewed > datetime.now(timezone.utc):
            raise ValueError("Invalid approval time")
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise ApprovalError("Approval requires a non-future timezone-qualified reviewed_at timestamp") from exc
    if approval.get("actor_type") != "human":
        raise ApprovalError("Only an explicitly identified human can approve evidence or execution")


def validate_evidence(evidence: dict[str, Any]) -> None:
    if not isinstance(evidence, dict):
        raise ContractError("Evidence artifact must be a JSON object")
    # Agent-produced records stay drafts, regardless of source identity or confidence.
    for key in ("parameters", "equations", "assumptions", "records"):
        rows = evidence.get(key, [])
        if not isinstance(rows, list):
            raise ContractError(f"Evidence {key} must be an array")
        for row in rows:
            if not isinstance(row, dict):
                raise ContractError(f"Evidence {key} contains a non-object record")
            if row.get("review_status", "NEEDS_REVIEW") not in {"NEEDS_REVIEW", "DRAFT", "AMBIGUOUS_EXTRACTION", "UNSUPPORTED"}:
                raise ContractError("An extraction agent cannot self-approve scientific evidence")
            for field in ("evidence_id", "kind", "Doc_ID", "passage_id", "source_path", "source_sha256", "quote"):
                if not isinstance(row.get(field), str) or not row[field].strip():
                    raise ContractError(f"Evidence record requires nonempty {field}")
            if row["kind"] not in {"PARAMETER", "EQUATION", "ASSUMPTION"}:
                raise ContractError("Unsupported evidence kind")
            if not re.fullmatch(r"[0-9a-f]{64}", row["source_sha256"]):
                raise ContractError("Source digest must be a lowercase SHA256 hex value")
            page, start, end = row.get("page"), row.get("line_start"), row.get("line_end")
            valid_int = lambda number: isinstance(number, int) and not isinstance(number, bool) and number > 0
            if page is not None:
                if not valid_int(page):
                    raise ContractError("PDF page must be a positive integer")
            elif not valid_int(start) or not valid_int(end) or end < start:
                raise ContractError("Text evidence requires a valid line_start/line_end span")
            if row.get("material") is not None and not isinstance(row["material"], str):
                raise ContractError("Evidence material must be a source string or null")
            if not isinstance(row.get("unresolved_fields"), list) or any(not isinstance(item, str) for item in row["unresolved_fields"]):
                raise ContractError("Evidence requires an explicit unresolved_fields array")
            fields = {"PARAMETER": ("name", "value"), "EQUATION": ("expression",), "ASSUMPTION": ("statement",)}[row["kind"]]
            for field in fields:
                if not isinstance(row.get(field), str) or not row[field].strip():
                    raise ContractError(f"{row['kind']} record requires a verbatim {field} string")


def validate_numeric(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ContractError(f"{name} must be a finite numeric value")
    return float(value)
