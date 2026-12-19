# PILOT TOOL USAGE LOG

| Tool | Version | Purpose | Invocation | Paper(s) | Result | Failure/Limitation | Read-only status |
|---|---|---|---|---|---|---|---|
| PyMuPDF | 1.28.2 | Raw text extraction baseline | Python `import pymupdf as fitz; doc[i].get_text()` | P01-P05 | Successfully used | On P05, returned near-empty text (1,400 chars total) — confirms this PDF has essentially no text layer | Read-only |
| PyMuPDF4LLM | bundled w/ 1.28.2 | Structured markdown extraction, primary comparison path | Python `pymupdf4llm.to_markdown(path)` | P01-P05 | Successfully used | None on P01-P04; on P05, took ~118s due to OCR on nearly every page | Read-only |
| RapidOCR (via PyMuPDF4LLM auto-fallback) | backend bundled, version not queried | OCR of image-only pages, invoked automatically by PyMuPDF4LLM | Automatic, not separately configured | P01-P05 (P05 most heavily) | Successfully used, recovered real content on P05 (spot-checked) | Author bylines and some diacritics/superscripts garbled | Read-only |
| MinerU | 4.0.6 (pip) | Candidate second extraction path | `python -c "from mineru.cli.common import do_parse"` | None (blocked before any paper was attempted) | Failed | `ModuleNotFoundError: No module named 'mineru.cli.common'` — installed package API does not match expected entry point | Read-only (import attempt only, no state change) |
| PDF-Extract-Kit | repo present | Candidate second extraction path | `python -c "import pdf_extract_kit"` + search for cached model weights | None (blocked before any paper was attempted) | Import succeeded, but no model weights found on disk | Not usable without downloading OCR/layout models — not authorized for this pilot | Read-only (import + filesystem search only) |
| pdffigures2 | cloned, not built | Candidate figure-extraction tool | `command -v java`, `command -v sbt` | None | Confirmed blocked | No JDK, no sbt on PATH (matches prior Stage 0 finding) | Read-only |
| Git | 2.55.0.windows.5 | Preservation checkpoint (Stage 0.5, prerequisite to this pilot) | `git init`, `git add -A`, `git commit` | N/A (MATLAB project, not papers) | Successfully used | None | State-changing (authorized preservation-only commit, reported separately in Stage 0.5) |
| grep (via Grep/Bash) | n/a | Static MATLAB code inspection for literature traceability | Text search only, no execution | N/A | Successfully used | None — explicitly did not execute any `.m` file | Read-only |
| openpyxl | 3.1.5 | Build the multi-sheet evidence register | Python `Workbook()` / `.save()` | N/A (writes new output file only) | Successfully used | None | Read-only w.r.t. sources; writes only to the new `claude_code project` output directory |
| hashlib (SHA-256) | Python stdlib | Compute source-file hashes for provenance | Python `hashlib.sha256()` streaming read | P01-P05 | Successfully used | None | Read-only |

## Tools named in the task but NOT invoked (not forced into the pipeline)
`headroom`, `context-mode`, `token-savior`, `claude-token-optimizer`, `token-optimizer-mcp`, `rtk`, `@firecrawl/anydoc`, `OpenMontage`, `ruflo`, `agency-agents` (279 personas), Claude Code skills (`/spec`, `/plan`, etc.) — none of these were genuinely necessary for a 5-paper pilot of this size (under ~200K characters of extracted text total, well within normal context handling). Forcing a token-optimization tool onto a workload this small would not "genuinely improve the workflow," per the pilot's own tool-usage policy, so none were invoked. This should be reassessed for the full 39-paper extraction, where context volume will be substantially larger.

## Distinguishing inspected vs. invoked vs. used
- **Invoked and used for production output**: PyMuPDF, PyMuPDF4LLM/RapidOCR, openpyxl, hashlib, grep, Git.
- **Invoked, failed**: MinerU (import-level failure).
- **Invoked (import + filesystem check only), found not viable**: PDF-Extract-Kit.
- **Inspected only (command availability check), confirmed blocked**: pdffigures2 (java/sbt check).
- **Not invoked at all**: all context/token-optimization tools, `ruflo`, `agency-agents`, `@firecrawl/anydoc`, `OpenMontage`.
