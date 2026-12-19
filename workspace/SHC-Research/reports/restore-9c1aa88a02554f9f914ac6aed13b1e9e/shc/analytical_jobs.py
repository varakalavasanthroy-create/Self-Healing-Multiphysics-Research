"""Durable, fail-closed submission identity for the fixed analytical operation."""
import hashlib
import json
from pathlib import Path
import sqlite3
from uuid import UUID


def reserve(database, request_id, digest):
    UUID(request_id)
    if len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest):
        raise ValueError('SHA-256 digest required')
    with sqlite3.connect(database, timeout=10) as connection:
        connection.execute('PRAGMA journal_mode=WAL')
        connection.execute('CREATE TABLE IF NOT EXISTS analytical_jobs (request_id TEXT PRIMARY KEY, digest TEXT NOT NULL, state TEXT NOT NULL, result TEXT)')
        connection.execute('BEGIN IMMEDIATE')
        row = connection.execute('SELECT digest,state,result FROM analytical_jobs WHERE request_id=?', (request_id,)).fetchone()
        if row:
            if row[0] != digest:
                raise ValueError('Request identity reused with changed input/source')
            if row[1] != 'COMPLETED':
                raise RuntimeError('Existing attempt requires inspection; no automatic replay')
            return row[2]
        connection.execute('INSERT INTO analytical_jobs VALUES (?,?,?,NULL)', (request_id,digest,'RESERVED'))
    return None


def finish(database, request_id, state, result):
    if state not in ('COMPLETED','FAILED'):
        raise ValueError('Invalid terminal state')
    with sqlite3.connect(database) as connection:
        changed = connection.execute('UPDATE analytical_jobs SET state=?, result=? WHERE request_id=? AND state=?',
                                     (state,result,request_id,'RESERVED')).rowcount
        if changed != 1:
            raise RuntimeError('Attempt is not owned/reserved')


def source_digest(root, study):
    files = sorted((root/'models'/'analytical-v1').rglob('*.m'))
    files += sorted((root/'matlab').rglob('*.m'))
    files += [root/'scripts'/'run_analytical_import.py',Path(__file__)]
    payload = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    payload['study'] = study
    return hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()
