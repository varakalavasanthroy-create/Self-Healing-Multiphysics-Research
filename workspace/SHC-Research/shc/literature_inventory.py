"""Non-executing, bounded inventory helpers for authorized local research files.

Document IDs identify actual bytes, not a guessed title or historical PDF hash.
No extraction or execution of archive members is performed by this module.
"""
from __future__ import annotations
from collections import defaultdict
import hashlib
from pathlib import Path, PurePosixPath
import re
import stat
import zipfile

MAX_ENTRIES = 10000
MAX_EXPANDED = 512 * 1024**2
MAX_MEMBER = 64 * 1024**2
MAX_RATIO = 250


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024**2), b''):
            h.update(block)
    return h.hexdigest()


def member_issues(item: zipfile.ZipInfo) -> list[str]:
    name = item.filename.replace('\\', '/')
    parts = PurePosixPath(name).parts
    errors = []
    if not name or name.startswith('/') or re.match(r'^[A-Za-z]:', name) or '..' in parts:
        errors.append('UNSAFE_PATH')
    if '\x00' in name or any(':' in part for part in parts):
        errors.append('UNSAFE_PATH')
    if stat.S_ISLNK(item.external_attr >> 16): errors.append('SYMLINK')
    if item.flag_bits & 1: errors.append('ENCRYPTED')
    if item.file_size > MAX_MEMBER: errors.append('MEMBER_SIZE_BUDGET')
    if item.file_size > MAX_RATIO * max(1, item.compress_size): errors.append('COMPRESSION_RATIO_BUDGET')
    return sorted(set(errors))


def archive_audit(path: Path) -> dict:
    result = {'path': str(path.resolve()), 'sha256': file_hash(path),
              'status': 'NEEDS_REVIEW', 'members_executed': 0, 'members_extracted': 0}
    try:
        with zipfile.ZipFile(path) as z:
            entries = z.infolist()
            if len(entries) > MAX_ENTRIES:
                return {**result, 'status': 'BLOCKED', 'reason': 'ENTRY_BUDGET', 'entries': len(entries)}
            records = [{'name': i.filename, 'bytes': i.file_size, 'compressed_bytes': i.compress_size,
                        'issues': member_issues(i)} for i in entries]
            total = sum(i.file_size for i in entries)
            issues = [r for r in records if r['issues']]
            return {**result, 'status': 'BLOCKED' if issues or total > MAX_EXPANDED else 'VERIFIED',
                    'scope': 'Central-directory safety checks only; CRC/content not fully read or trusted',
                    'entries': len(entries), 'expanded_bytes': total, 'unsafe_members': issues,
                    'total_size_budget_exceeded': total > MAX_EXPANDED,
                    'pdf_members': [r['name'] for r in records if r['name'].lower().endswith('.pdf')],
                    'nested_archives': [r['name'] for r in records if Path(r['name']).suffix.lower() in {'.zip','.rar','.7z'}],
                    'executable_members': [r['name'] for r in records if Path(r['name']).suffix.lower() in {'.exe','.dll','.bat','.cmd','.ps1','.py','.m','.js'}]}
    except (OSError, zipfile.BadZipFile) as error:
        return {**result, 'status': 'FAILED', 'reason': type(error).__name__}


def duplicate_groups(rows: list[dict]) -> list[dict]:
    groups = defaultdict(list)
    for row in rows: groups[row['sha256']].append(row['path'])
    return [{'sha256': sha, 'copies': len(paths), 'paths': paths}
            for sha, paths in sorted(groups.items()) if len(paths) > 1]


def document_record(path: Path, role: str) -> dict:
    sha = file_hash(path)
    with path.open('rb') as stream: signature = stream.read(16)
    kind = 'PDF' if signature.startswith(b'%PDF-') else 'ZIP' if signature.startswith(b'PK\x03\x04') else 'TEXT'
    if signature.lstrip().lower().startswith((b'<!doctype html', b'<html')): kind = 'HTML'
    return {'document_id': 'DOC_' + sha, 'sha256': sha, 'path': str(path.resolve()),
            'filename': path.name, 'extension': path.suffix.lower(), 'bytes': path.stat().st_size,
            'detected_type': kind, 'role': role, 'status': 'EXECUTED',
            'scientific_review': 'NEEDS_REVIEW', 'original_modified': False}
