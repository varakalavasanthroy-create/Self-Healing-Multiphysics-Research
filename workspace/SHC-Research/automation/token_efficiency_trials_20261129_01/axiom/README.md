# AxiomCodeGraph 0.2.3 local smoke test

The CLI indexed a disposable Git root containing only two synthetic Python files. It found the single call from `main.compute` to `operations.double` at `main.py:4`, and rechecked the edge against its index. A separate immutable SQLite read verified the edge and database integrity. This verifies the intended graph query on a small Python fixture. Account quotas and token savings were outside the test.

Engine installation pinned `@axiomcode/code-graph@0.2.3`, isolated the npm cache, and used `--ignore-scripts --no-audit --no-fund`. Native npm exited 0, as recorded in its local debug log. PowerShell treated the npm update notice on stderr as an error and interrupted output collection after installation. The lockfile and each CLI command verified the installed version. The CLI did not activate the MCP or any Codex hooks. The trial set `AXIOMCODE_NO_REFRESH=1`, `AXIOMCODE_REFRESH_INTERVAL=0`, and a trial-local runtime cache.

The execution used Node 26.13.0, Git for Windows Bash, and the existing Python environment. The engine performed only `--version`, `index --lang python`, and `path compute double --no-refresh`. See `AXIOM_SMOKE_RECEIPT.json` for the hashed evidence and `verify_fixture.py` for the read-only verification. [Upstream release](https://github.com/AxiomCodeAI/axiomcodegraph/tree/v0.2.3)
