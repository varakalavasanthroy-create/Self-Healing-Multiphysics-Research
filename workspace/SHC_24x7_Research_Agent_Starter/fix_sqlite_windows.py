#!/usr/bin/env python3
"""Minimal safety-checked hotfix for SHC starter: close SQLite connections on Windows.

Run in the existing SHC_24x7_Research_Agent_Starter directory.
Preserves config, data, test files, scientific outputs; backs up the one .py file.
"""
from __future__ import annotations
import datetime
import json
import shutil
import socket
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / 'shc_controller.py'
CFG = ROOT / 'config.json'
OLD = '''def connect():
    DATA.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB, timeout=30)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA journal_mode=WAL')
    con.execute('PRAGMA busy_timeout=30000')
    return con
'''
NEW = '''@contextmanager
def connect():
    """Open a transaction and ALWAYS close its SQLite handle (Windows-safe)."""
    DATA.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB, timeout=30)
    try:
        con.row_factory = sqlite3.Row
        con.execute('PRAGMA journal_mode=WAL')
        con.execute('PRAGMA busy_timeout=30000')
        with con:
            yield con
    finally:
        con.close()
'''


def main():
    if not TARGET.is_file():
        raise SystemExit(f'ABORTED: Cannot find {TARGET}. Copy this script to the starter root directory.')
    if CFG.is_file():
        try:
            cfg = json.loads(CFG.read_text(encoding='utf-8-sig'))
            port = int(cfg.get('listen_port', 8765))
        except (OSError, ValueError, TypeError):
            port = 8765
    else:
        port = 8765
    with socket.socket() as sock:
        sock.settimeout(0.5)
        if sock.connect_ex(('127.0.0.1', port)) == 0:
            raise SystemExit(f'ABORTED: Controller appears to be listening on 127.0.0.1:{port}. Stop that controller first, then retry.')
    source = TARGET.read_text(encoding='utf-8-sig')
    if '@contextmanager\ndef connect():' in source and 'con.close()' in source:
        print('ALREADY_PATCHED: SQLite connections are explicitly closed. No file changed.')
        return
    if source.count(OLD) != 1:
        raise SystemExit('ABORTED: Unexpected connect() code; no changes made. Share the function with support.')
    if 'from contextlib import contextmanager' not in source:
        anchor = 'from __future__ import annotations\n'
        if source.count(anchor) != 1:
            raise SystemExit('ABORTED: Unexpected import header; no changes made.')
        source = source.replace(anchor, anchor + 'from contextlib import contextmanager\n', 1)
    source = source.replace(OLD, NEW, 1)
    import ast
    ast.parse(source, filename=str(TARGET))
    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    backup = TARGET.with_name(f'shc_controller.py.backup_before_sqlite_fix_{stamp}')
    shutil.copy2(TARGET, backup)
    staged = TARGET.with_name('shc_controller.py.tmp_sqlite_fix')
    try:
        staged.write_text(source, encoding='utf-8')
        staged.replace(TARGET)
    except Exception:
        staged.unlink(missing_ok=True)
        raise
    print('PATCH_APPLIED: SQLite connections are now explicitly closed after transactions.')
    print(f'Only modified: {TARGET}')
    print(f'Backup saved:  {backup}')
    print('Next: py -3.12 -m unittest discover -s tests -v')


if __name__ == '__main__':
    main()
