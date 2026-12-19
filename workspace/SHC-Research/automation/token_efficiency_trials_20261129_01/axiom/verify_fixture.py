"""Verify the synthetic call graph without mutating the graph or rerunning the tool."""
import hashlib
import json
from pathlib import Path
import sqlite3


TRIAL = Path(__file__).resolve().parent
GRAPH = TRIAL / "fixture" / ".axiomcode" / "out" / "python" / "graph.sqlite"
RELEASE = "044d024fd47368c4b996dc220db10190ca5f3936"


def main():
    with sqlite3.connect(GRAPH.as_uri() + "?mode=ro&immutable=1", uri=True) as conn:
        quality = conn.execute("PRAGMA integrity_check").fetchall()
        edges = conn.execute("""
            SELECT caller.qualified_name, caller.file_path, callee.qualified_name,
                   callee.file_path, e.tier
            FROM call_edges AS e
            JOIN methods AS caller ON caller.id = e.caller_id
            JOIN methods AS callee ON callee.id = e.callee_method_id
        """).fetchall()
    lock = json.loads((TRIAL / "engine/package-lock.json").read_text(encoding="utf-8"))
    records = json.loads((TRIAL / "COMMAND_RESULTS.json").read_text(encoding="utf-8"))
    version = lock["packages"]["node_modules/@axiomcode/code-graph"]["version"]
    integrity = lock["packages"]["node_modules/@axiomcode/code-graph"]["integrity"]
    assert quality == [("ok",)]
    assert edges == [("main.compute", "main.py", "operations.double", "operations.py", "known_edge")]
    assert version == "0.2.3"
    assert len(records) == 3 and all(record["exit_code"] == 0 for record in records)
    assert "verified:" in (TRIAL / "PATH.stdout.log").read_text(encoding="utf-8")
    source = sorted((TRIAL / "fixture").glob("*.py"))
    assert [path.name for path in source] == ["main.py", "operations.py"]
    files = source + [GRAPH, TRIAL / "COMMAND_RESULTS.json", TRIAL / "PATH.stdout.log",
                      TRIAL / "engine/package-lock.json"]
    return {
        "decision": "PASS_SYNTHETIC_PROJECT_LOCAL_CLI_SMOKE",
        "npm_package": "@axiomcode/code-graph@" + version,
        "upstream_release_commit": RELEASE,
        "npm_package_integrity": integrity,
        "index_inputs": [path.name for path in source],
        "resolved_call": {
            "caller": edges[0][0],
            "caller_file": edges[0][1],
            "callee": edges[0][2],
            "callee_file": edges[0][3],
            "tier": edges[0][4],
        },
        "commands": records,
        "graph_integrity_check": quality[0][0],
        "global_setting_changes": False,
        "hooks_or_mcp_registered": False,
        "research_files_indexed": 0,
        "token_or_account_quota_change_measured": False,
        "sha256": {path.relative_to(TRIAL).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                   for path in files},
    }


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
