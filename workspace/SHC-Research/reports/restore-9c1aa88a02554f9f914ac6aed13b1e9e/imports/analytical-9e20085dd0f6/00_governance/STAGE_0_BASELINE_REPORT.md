# STAGE 0 BASELINE REPORT

Covers Stage 0A (path verification) → 0B (tool/plugin audit) → 0C (read-only inventory) → 0D (this report). All actions this pass were read-only; no source project, research PDF, or MATLAB file was modified. This report supplements the original `audit_stage0/STAGE_0_BASELINE_AUDIT.md` (outside this project folder) with the deeper plugin/skill/marketplace verification requested in `planning2.md`, plus a re-confirmation of path/git state.

## PATH STATUS (0A)

| Path | Exists | Type | Accessible | Git status |
|---|---|---|---|---|
| `C:\Users\vasan\.gemini\antigravity-ide\scratch\self_healing_research` | Yes | Directory (Git repo) | Yes | Branch `feature/phase4-implementation`, 21 changed/untracked paths (dirty), HEAD `176d395` |
| `C:\Users\vasan\OneDrive\Desktop\self healinh\matlab\SelfHealingMicrocapsule_PHASE0_PHASE10_v2` | Yes | Directory (Git repo) | Yes | Branch `master`, clean working tree, single commit `421862c` (preservation checkpoint) |
| `C:\Users\vasan\OneDrive\Desktop\self healinh\papers` | Yes | Directory | Yes | Not a git repo (research library, not code) |
| `C:\Users\vasan\OneDrive\Desktop\self healinh\claude_code project` | Yes | Directory | Yes | Not a git repo (confirmed: `fatal: not a git repository`) |

## GIT STATUS
See table above. No destructive git command was run. Antigravity's uncommitted work was inspected via `status --short`/`log` only and left untouched, per its protected status.

## MATLAB STATUS
Previously verified this session via the MATLAB MCP (`mcp__MATLAB__detect_matlab_toolboxes`, a genuine read-only query, not re-run this pass since environment has not changed): MATLAB R2025a (25.1.0.2973910), Windows 11, with Simulink, Global Optimization Toolbox, Optimization Toolbox, Parallel Computing Toolbox, Partial Differential Equation Toolbox, Simulink Test, Statistics and Machine Learning Toolbox, Symbolic Math Toolbox all present. No MATLAB script was executed this pass or the prior one.

## PDF STATUS
Previously verified this session: 39 PDFs across 6 subfolders (`analytical papers`: 8, `experimental`: 9, `papers 1`: 6, `pmma`: 8, `reviews papers`: 3, `simulation papers`: 5), no zero-byte or duplicate-filename PDFs detected. Not re-scanned this pass (no indication the library changed). Full extraction remains NOT STARTED beyond the 5-paper Stage 1 pilot.

## TOOL STATUS / PLUGIN STATUS / AGENT STATUS / TOKEN TOOL STATUS / PDF EXTRACTION TOOL STATUS
See the four dedicated artifacts produced alongside this report:
- `PLUGIN_CAPABILITY_AUDIT.md` — full ~30-tool table with status and verification level.
- `TOOL_USAGE_LOG.md` — exact commands run and their results.
- `AGENT_ROLE_MATRIX.md` — agency-agents (279 personas) selection policy; none invoked.
- `TOOL_TOKEN_STRATEGY.md` — the 6 overlapping context/token tools, policy, and why none were needed yet.

**Headline findings not previously documented:**
- `claude-mem` is genuinely registered **and enabled** (`enabledPlugins: {"claude-mem@thedotmack": true}` in `~/.claude/settings.json`) — a more definite status than "cloned/reported."
- The "25 addyosmani/agent-skills" exist on disk at `~/agent-skills` (confirmed: exactly 25 skill folders) but are **not symlinked or registered anywhere under `~/.claude`** — they are currently invisible to a live Claude Code session, contradicting an implicit assumption that they are "installed skills."
- `claude-plugins-official`'s only appearance in `~/.claude.json` is inside a cached GrowthBook feature-flag list, not an active marketplace registration — confirms BLOCKED / NOT REGISTERED with concrete evidence rather than just repeating the prior report.
- `superpowers` and `ponytail` both have **missing** `node_modules`, despite being on an "installed" list — dependency install did not actually complete for these two.
- `anydoc` and `zip-mcp` (both global npm packages) were smoke-tested for the first time this pass: `anydoc` is genuinely operational (real `--help` output); `zip-mcp` starts as an MCP server but was not tested with a real MCP client.

## RISKS
- Multiple independent processes appear to operate on this project concurrently (this session, whatever produced the F01-F08 extraction batch, and the earlier conflicting 4-paper pilot selection) — any future session should re-check `PROJECT_POSITION_TRACKER.md` before assuming nothing changed.
- Several "installed" tools are only partially installed (`superpowers`, `ponytail`) or blocked by unresolved native dependencies (`token-optimizer-mcp`) — do not rely on them without a fresh Level 3 smoke test at the time of use.
- The 25 addyosmani skills being unregistered means any future plan that assumes `/spec`, `/plan`, `/build`, `/test`, `/review`, `/ship` are available as slash commands would be incorrect unless those skills are explicitly registered first (a state-changing action requiring approval).

## BLOCKERS
- MinerU: API mismatch (`ModuleNotFoundError`), not usable as installed.
- PDF-Extract-Kit: needs a model download not yet authorized.
- pdffigures2: needs JDK/sbt, not installed.
- claude-plugins-official: marketplace registration blocked (Claude Code's own self-modification guard, per prior report — not bypassed).

## UNVERIFIED ITEMS
- Whether `ruflo`'s local repo clone (`~/ruflo`, dirty `package.json`) has a genuinely "broken upstream source" as previously reported — the global CLI itself is confirmed operational, but the specific upstream-breakage claim was not independently reproduced either way this pass.
- `zip-mcp`'s actual function as an MCP server (starts, but not exercised with a real client).
- `impeccable`, `claude-task-master`, `cc-switch`, `agentmemory`, `context-mode`, `claude-context`, `claude-token-optimizer`, `caveman`, `OpenMontage` — dependency presence confirmed, actual CLI/API function not smoke-tested (would require a specific task to test against; none was authorized or obviously safe to invent for this audit).

## RECOMMENDED NEXT ACTION
Per the hard-gate rule, none of the following start automatically: full 39-paper Stage 1 extraction, F01-F08 reconciliation, MATLAB rewriting, Stage 2. The recommended next action, pending your approval, is the F01-F08 reconciliation (smallest, most contained open item from Stage 1), followed by the full 39-paper extraction using the pilot-validated PyMuPDF4LLM pipeline.

---

## FINAL STATUS

- Stage 0A: **COMPLETE**
- Stage 0B: **COMPLETE** (bounded — see "Unverified items" above for what was deliberately not smoke-tested)
- Stage 0C: **COMPLETE** (reused this session's earlier verified MATLAB/PDF inventory; re-verified paths/git fresh this pass)
- Stage 0D: **COMPLETE** (this report)

**Full Stage 1 39-paper extraction has NOT started.**
**F01–F08 reconciliation has NOT started.**
**Stage 2 has NOT started.**
**No source project was modified.**
**No scientific result is considered validated merely because an artifact or tool output exists.**

**STOP — awaiting explicit approval before any further action.**
