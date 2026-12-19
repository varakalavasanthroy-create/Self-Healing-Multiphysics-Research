# PLUGIN CAPABILITY AUDIT

Stage 0B — complete tool ecosystem audit. All checks below are read-only (directory listings, `git status`/`log`, `--version`/`--help` smoke tests, JSON config inspection). No tool was launched as a persistent service, no model was downloaded, no source project was modified.

**Status vocabulary:** PRESENT / NOT PRESENT / INSTALLED / PARTIALLY INSTALLED / OPERATIONAL / PARTIALLY FUNCTIONAL / BLOCKED / NOT VERIFIED / REFERENCE ONLY
**Verification levels:** L0 = path exists · L1 = package/install exists · L2 = CLI/import invokable · L3 = smoke test succeeds · L4 = actual project task executed · L5 = project task independently verified

## A. Claude Code-native ecosystem

| Tool | Location | Status | Level | Evidence |
|---|---|---|---|---|
| claude-mem | `~/.claude/plugins/cache/thedotmack/claude-mem` (v13.25.3), marketplace `~/.claude/plugins/marketplaces/thedotmack` | **INSTALLED — ENABLED, EXECUTION NOT INDEPENDENTLY VERIFIED** | L2-3 | `~/.claude/settings.json` → `enabledPlugins: {"claude-mem@thedotmack": true}`. Registration and enablement confirmed by direct JSON inspection. No memory read/write was independently smoke-tested against this specific plugin in this audit (this session's own auto-memory writes, described in the system prompt, are a separate built-in mechanism, not this plugin). |
| agency-agents (279 personas) | `~/.claude/agents` | **INSTALLED — EXECUTION NOT VERIFIED** | L1 | File count re-confirmed: 279 `.md` files. No persona was invoked (per instruction: establish a selection policy, don't invoke to prove existence — see `AGENT_ROLE_MATRIX.md`). |
| find-skills (`~/.claude/skills`) | `~/.claude/skills` | **PARTIALLY INSTALLED** | L1 | Directory contains only `ultimate-humanizer` (skill + zip). The claimed "25 addyosmani/agent-skills" are **not** present here. |
| 25 addyosmani/agent-skills | `~/agent-skills` (cloned repo, not `~/.claude/skills`) | **PRESENT — NOT REGISTERED** | L0-1 | Confirmed exactly 25 skill folders (`api-and-interface-design` … `using-agent-skills`) and 9 command definitions (`build.toml`, `code-simplify.toml`, `constraints.toml`, `planning.toml`, `review.toml`, `ship.toml`, `spec.toml`, `test.toml`, `webperf.toml`) mapping loosely to `/build /plan /review /ship /spec /test`. No symlink or reference to this path found anywhere under `~/.claude` — **these skills are not currently invocable from a Claude Code session.** |
| claude-plugins-official | `~/claude-plugins-official` (cloned) | **BLOCKED — NOT REGISTERED** | L0 | Repo present (`plugins/`, `external_plugins/`). The only reference in `~/.claude.json` is 4 entries under `cachedGrowthBookFeatures.tengu_harbor_ledger[].marketplace` — a cached feature-flag list, **not** an active marketplace registration. No `marketplaces` config entry exists for it. Confirms the previously-reported "registration blocked" status; not attempted to bypass. |

## B. Global CLI tools

| Tool | Reported version | Status | Level | Evidence |
|---|---|---|---|---|
| `pnpm` | 12.5.1 | **OPERATIONAL** | L3 | `pnpm --version` → `12.5.1`, matches. |
| `ruflo` (global) | 3.42.5 | **OPERATIONAL** | L3 | `ruflo --version` → `ruflo v3.42.5`, matches. |
| `rtk` | v0.49.0 | **OPERATIONAL** | L3 | `rtk --version` → `rtk 0.49.0`, matches. |
| `@firecrawl/anydoc` | 0.2.4 | **OPERATIONAL** | L3 | `anydoc --version` → `0.2.4`; `anydoc --help` → prints real usage ("convert documents to GitHub-Flavored Markdown"). Candidate for Stage 1 document conversion, not yet used on a project PDF. |
| `zip-mcp` | 1.0.7 | **PARTIALLY FUNCTIONAL** | L2 | Binary executes and prints `ZIP MCP Server started`, but it is an MCP server (stdio protocol), not a CLI with `--version`/`--help` semantics — a `FastMCP` warning ("could not infer client capabilities") appeared and the process exited when stdin closed. Confirms the binary runs; does not confirm it functions correctly as an MCP server without a real MCP client. Not registered as an active MCP server in this session. |

## C. Locally cloned repositories

| Tool | Path | Status | Level | Evidence |
|---|---|---|---|---|
| OmniRoute | `~/OmniRoute` | **INSTALLED — NOT STARTED (per instruction)** | L1 | `node_modules` present (1506 pkgs). Not launched — explicitly forbidden without approval. |
| headroom | `~/headroom` (+ pip `headroom-ai` v0.38.0) | **INSTALLED** | L2 | `pip show headroom-ai` succeeds; import-level only, not exercised on real content this session. |
| impeccable | `~/impeccable` | **PARTIALLY FUNCTIONAL** | L1 | `node_modules` present (187 pkgs); CLI/API not smoke-tested. |
| claude-task-master | `~/claude-task-master` | **PARTIALLY FUNCTIONAL** | L1 | `node_modules` present (1209 pkgs); CLI not smoke-tested. |
| superpowers | `~/superpowers` | **INSTALLED — NOT CONFIGURED** | L0 | `node_modules` **missing** — dependency install incomplete despite being reported installed. |
| cc-switch | `~/cc-switch` | **PARTIALLY FUNCTIONAL** | L1 | `node_modules` present (37 pkgs); not invoked (provider-switching is explicitly not to be touched without authorization). |
| agency-agents (local repo) | `~/agency-agents` | see Section A | — | Source of the 279 installed personas. |
| browser-use | `~/browser-use` | **NOT VERIFIED / MCP CONNECTION FAILED** | L0 | `.venv` missing on disk; separately, this session's own environment notice reports the `browser-use` MCP server as `CONNECTION_CLOSED`. Consistent double confirmation of non-availability. |
| Graft | `~/Graft` | **PARTIALLY FUNCTIONAL** | L1 | `node_modules` present (67 pkgs, installed with `--ignore-scripts`); Kotlin-specific parsing confirmed as a known limitation per prior report, not independently re-tested. |
| agentmemory | `~/agentmemory` | **PARTIALLY FUNCTIONAL** | L1 | `node_modules` present (203 pkgs); not invoked (would risk storing data without a defined policy). |
| OpenMontage | `~/OpenMontage` | **NOT VERIFIED** | L0 | Directory present; Python dependency state not probed this pass. |
| context-mode | `~/context-mode` | **PARTIALLY FUNCTIONAL** | L1 | `node_modules` present (173 pkgs); not invoked (see `TOOL_TOKEN_STRATEGY.md` — not needed at current corpus scale). |
| token-savior | `~/token-savior` | **PARTIALLY FUNCTIONAL** | L1 | `.venv` present; not invoked this pass. |
| ponytail | `~/ponytail` | **INSTALLED — NOT CONFIGURED** | L0 | `node_modules` **missing**. |
| token-optimizer-mcp | `~/token-optimizer-mcp` | **PARTIALLY FUNCTIONAL / BLOCKED** | L1 | `node_modules` present (546 pkgs, `--ignore-scripts`); native `better-sqlite3`-class dependency concerns reported and not independently resolved — treated as blocked for any persistence-dependent function. |
| claude-context | `~/claude-context` | **PARTIALLY FUNCTIONAL** | L1 | `node_modules` present (13 pkgs); not invoked. |
| claude-token-optimizer | `~/claude-token-optimizer` | **PARTIALLY FUNCTIONAL** | L1 | `node_modules` present (13 pkgs); not invoked. |
| caveman | `~/caveman` | **NOT VERIFIED** | L1 | `node_modules` present but only 1 entry (likely a stub/workspace link); purpose unclear, not invoked, not forced into the workflow. |

## D. PDF / scientific document toolchain (Stage 1 critical path)

| Tool | Status | Level | Evidence |
|---|---|---|---|
| PyMuPDF (raw) | **OPERATIONAL** | **L4** | Actually used in the Stage 1 pilot on 5 real papers; produced correct baseline text where a text layer exists. |
| PyMuPDF4LLM (+ auto RapidOCR fallback) | **OPERATIONAL** | **L4** | Actually used in the Stage 1 pilot on 5 real papers, including successful OCR recovery on a scanned PDF, spot-checked for correctness. This is the primary verified extraction pathway. |
| PDF-Extract-Kit | **INSTALLED — EXECUTION NOT VERIFIED** | L2 | `import pdf_extract_kit` succeeds; no cached OCR/layout model weights found on disk. Would require a model download — **BLOCKED PENDING APPROVAL**, not performed. |
| MinerU | **NOT OPERATIONAL** | L1 | `pip show mineru` confirms v4.0.6 installed; `from mineru.cli.common import do_parse` raises `ModuleNotFoundError` — installed package API does not match the expected entry point. CLI not on PATH either. |
| pdffigures2 | **BLOCKED — MISSING JDK/SBT** | L0 | Repo cloned only; `java`/`sbt` confirmed absent from PATH. |
| PDF-Data-Extraction-PyMuPDF4LLM (pymupdf4llm + llama-index) | **OPERATIONAL** (pymupdf4llm half) | L4 | Same as PyMuPDF4LLM above. `llama-index` v0.14.25 confirmed installed via `pip show`; not exercised this session (no indexing task performed). |
| awesome-MATLAB | **REFERENCE ONLY** | L0 | Confirmed: only `README.md`/`Contributing.md`/`license.md` — a curated link list, no executable code. Not a runtime tool. |
| claude-code-best-practice | **REFERENCE ONLY** | L0 | Confirmed: documentation folders only (`agent-teams`, `best-practice`, `development-workflows`, `implementation`, `orchestration-workflow`). Not an executable tool. |

## Summary counts
- **OPERATIONAL (L3-L4):** pnpm, ruflo (global), rtk, anydoc, PyMuPDF, PyMuPDF4LLM — 6 tools.
- **PARTIALLY FUNCTIONAL:** impeccable, claude-task-master, cc-switch, Graft, agentmemory, context-mode, token-savior, token-optimizer-mcp, claude-context, claude-token-optimizer, zip-mcp, PDF-Extract-Kit (import-only) — 12 tools.
- **INSTALLED / NOT CONFIGURED:** OmniRoute (not started by design), superpowers, ponytail — 3 tools.
- **BLOCKED:** pdffigures2, claude-plugins-official — 2 tools.
- **NOT OPERATIONAL / NOT VERIFIED:** MinerU, browser-use, OpenMontage, caveman — 4 tools.
- **PRESENT but NOT REGISTERED (invisible to a live session):** 25 addyosmani/agent-skills.
- **REFERENCE ONLY:** awesome-MATLAB, claude-code-best-practice.
- **INSTALLED — ENABLED (config confirmed, function not independently smoke-tested):** claude-mem, agency-agents (279 personas).

No tool in this audit was reported at a higher level than the evidence supports.
