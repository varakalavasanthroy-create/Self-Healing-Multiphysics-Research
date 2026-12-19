# STAGE 1 PILOT REPORT

Scope: 5 papers from `pmma` and `analytical papers` only. This is a pilot to validate the extraction/evidence pipeline, not a claim that Stage 1 (full 39-paper corpus) is complete.

## A. Papers selected

1. **P01** — `s11340-006-9659-3.pdf` (pmma) — Keller & Sottos, "Mechanical Properties of Microcapsules Used in a Self-Healing Polymer," Experimental Mechanics 2006.
2. **P02** — `materials-14-03057-v2.pdf` (pmma) — Abdelghani et al., "Factors of Stress Concentration around Spherical Cavity Embedded in Cylinder Subjected to Internal Pressure," Materials 2021.
3. **P03** — `desrumaux-et-al-2001-...eshelby-tensor.pdf` (analytical papers) — Desrumaux, Meraghni, Benzeggagh, "Generalised Mori-Tanaka Scheme to Model Anisotropic Damage Using Numerical Eshelby Tensor," 2001.
4. **P04** — `1-s2.0-S0263822318305518-main.pdf` (analytical papers) — Tan, Somashekar, Casari, Bhattacharyya, "Healing efficiency characterization of self-repairing polymer composites based on damage continuum mechanics," Composite Structures.
5. **P05** — `Sensitivity of PMMA nanoindentation measurements to strain rate.pdf` (pmma) — J. Appl. Polym. Sci. 2015, 132, 41896.

Full selection rationale in `PILOT_PAPER_SELECTION.md`.

**Note on a selection conflict encountered mid-pilot:** partway through this pilot, a separate/concurrent process overwrote `PILOT_PAPER_SELECTION.md` and `PILOT_FILE_HASHES.csv` with a different 4-paper set drawn partly from `experimental` and `simulation papers` — outside the authorized scope for this pilot. That work was **not deleted**; it was archived intact to `archived_conflicting_run/` (including its own extraction outputs, evidence CSV, conflicts CSV, traceability CSV, QC report, tool log, and report), and the authoritative 5-paper selection and hashes were restored/rebuilt from the live source files and verified (see `PILOT_SELECTION_INTEGRITY_CHECK.md`). The archived 4-paper set is a legitimate candidate for a future, separately-approved **STAGE 1A-EXTENDED**.

## B. Extraction methods tested

- **PyMuPDF 1.28.2** (raw text) — operational, used as baseline.
- **PyMuPDF4LLM** (structured markdown, with automatic RapidOCR fallback on image-only pages) — operational, used as primary path.
- **MinerU 4.0.6** — attempted, failed (`ModuleNotFoundError` on the expected API) — NOT USABLE for this pilot.
- **PDF-Extract-Kit** — attempted, imports but no cached model weights present — NOT USABLE for this pilot without a model download (not authorized).
- **pdffigures2** — confirmed blocked (no JDK/sbt), consistent with the Stage 0 finding.

Full detail in `PILOT_PDF_EXTRACTION_QC.md` and `PILOT_TOOL_USAGE_LOG.md`.

## C. Extraction comparison

All 5 papers extracted via both PyMuPDF (raw) and PyMuPDF4LLM (markdown). For 4 of 5 papers (P01-P04), the two methods produced similar-sized output (working text layer, OCR only supplementing image regions). For **P05**, raw extraction returned only 1,400 characters (a repeated legal/watermark line — the PDF has no real text layer), while PyMuPDF4LLM's automatic OCR recovered 20,724 characters of genuine, spot-checked-correct scientific content (title, abstract, DOI, body text, numeric values all verified coherent). Equations embedded as symbolic notation were **not** reliably recovered by either method across any of the 5 papers — every referenced equation (P02 Eq.12, Eq.40-48; P04 Eq.2, Eq.3, Eq.5-9) is recorded as `AMBIGUOUS_EXTRACTION` rather than guessed. Tables extracted well (P03's two material-property tables recovered with correct structure and values).

## D. Scientific findings (only what these 5 papers directly support)

- Microcapsule shell mechanics can be measured by single-capsule compression + shell-theory model fitting (P01): UF/DCPD capsules give E_shell = 3.7 GPa, with smaller capsules sustaining higher failure loads.
- Spherical-cavity stress concentration in a pressurized cylinder has a closed-form Eshelby/Mura-based solution, cross-validated against FEA (P02) — a different geometry/loading than an infinite-matrix single capsule, but the same mechanics family.
- Anisotropic composite damage can be modeled via a two-level Mori-Tanaka + numerical Eshelby tensor scheme with Weibull-distributed constituent strengths (P03) — validated for glass-fibre/polyester, not PMMA/epoxy/microcapsule systems.
- Self-healing efficiency has at least three distinct published definitions depending on test protocol (TDCB-based, CAI-based, and a novel energy-integral method), and none of them are a single universal formula (P04) — directly supports the project's Rule 4 (keep healing mechanisms distinct, don't collapse into one empirical multiplier).
- Bulk PMMA (not thin-shell) elastic modulus and hardness are strain-rate dependent, stabilizing above ~0.2/s strain rate (P05); this paper's PMMA is a 5mm cast sheet, not a microcapsule shell.

## E. Equation findings

5 equations logged in the register's Equations sheet, **all** requiring a page/equation-number reference rather than a captured symbolic form:
- EQ-P02-01 (Eq.12, Eshelby tensor components), EQ-P02-02 (Eqs.40-48, validated stress components)
- EQ-P04-01/02 (Eq.2/Eq.3, healing-efficiency definitions), EQ-P04-03 (Eq.5-9, damage-parameter evolution)

No equation was silently "corrected" or guessed; all are marked `AMBIGUOUS_EXTRACTION` per the pilot's rule.

## F. Parameter findings

11 parameters logged (see Parameters sheet), spanning shell modulus, capsule diameter, matrix modulus/Poisson/strength (from a cited table), microcapsule concentration/diameter, healing efficiency (23.8%, energy-integral method), and PMMA glass-transition temperature/molecular weight. Every value is tagged with its evidence strength (A-E) and whether it is experimental, cited, or assumed.

## G. Conflicts

No true value-vs-value conflict was found across these 5 papers — they cover 5 essentially non-overlapping material systems, so nothing measures the *same* quantity twice. This is itself a finding, logged in `PILOT_LITERATURE_CONFLICTS.csv`: the full 39-paper extraction needs to specifically hunt for 2+ independent PMMA-shell-specific measurements to enable real conflict detection later.

## H. MATLAB traceability

Static grep-only inspection (no execution) found real, direct connections:
- `config/ProjectConfig.m` declares shell=PMMA (E=3.12 GPa), matrix=epoxy (E=3.40 GPa), capsuleDiameter=40.28 um — **none of these exact values are supported by the pilot papers** (P01's 3.7 GPa is for a UF shell, not PMMA; its diameters are 65-213 um, not ~40 um) → status `PARTIALLY_SUPPORTED`/`UNSUPPORTED`.
- The project's shell Weibull range is tagged `DG-01`/`DG-02` (data-gap) in its own code comments — independently consistent with this pilot finding no PMMA-shell Weibull evidence in any of the 5 papers.
- `phase5/weibullFailure.m` implements the same two-parameter Weibull functional form used in P03, but P03 validates it for a different material system (fibre/matrix/interface in a glass/polyester composite) → `PARTIALLY_SUPPORTED`.
- `phase4/solveGoodierCavity.m` solves a classical spherical-cavity-in-infinite-matrix problem that is mechanically related to, but not identical to, P02's finite-cylinder/internal-pressure cavity problem → `PARTIALLY_SUPPORTED`.
- No `healingEfficiency`/`damageParameter` function was found anywhere in the MATLAB project by grep — flagged `UNKNOWN / NOT YET IMPLEMENTED` pending the full-scale audit (the search may simply be using the wrong name).

Full detail in `PILOT_MATLAB_LITERATURE_TRACEABILITY.csv`. No MATLAB file was modified or executed.

## I. Tool failures

- MinerU 4.0.6: `ModuleNotFoundError` on `mineru.cli.common` — API mismatch, not usable as installed.
- PDF-Extract-Kit: imports, but no cached OCR/layout model weights present; not usable without a model download (not performed).
- pdffigures2: blocked, no JDK/sbt (matches Stage 0 finding).

## J. Recommended full-scale extraction pipeline

1. Use PyMuPDF4LLM (with its automatic OCR fallback) as the sole primary extractor — it is the only genuinely operational path on this machine and performed well on both text-layer and scanned PDFs.
2. Treat every equation reference as `AMBIGUOUS_EXTRACTION` by default; do not attempt symbolic equation capture until a dedicated formula-recognition tool is verified working (neither MinerU nor PDF-Extract-Kit currently qualify).
3. For scanned/no-text-layer PDFs (like P05), budget extra time — OCR took ~2 minutes for a 5-page paper.
4. Re-evaluate context/token-management tooling once corpus size grows past this pilot's ~200K extracted characters; none were needed at this scale.

## K. Limitations (explicitly not verified in this pilot)

- No equation was captured in symbolic/computable form for any of the 5 papers.
- P05's author byline could not be recovered (OCR garbled).
- MATLAB traceability is static/grep-based only — no code was executed, so "UNSUPPORTED" parameter findings reflect literature support only, not a claim that the MATLAB values are wrong.
- The archived 4-paper conflicting run's own outputs were preserved but not independently verified for accuracy.
- Only 2 of the project's 6 research-paper subfolders were touched; `experimental`, `simulation papers`, `reviews papers`, and `papers 1` remain fully unexamined.

---

## FINAL STATUS

**AUTHORITATIVE PILOT:** 5 papers — extraction COMPLETE, evidence register COMPLETE, MATLAB traceability COMPLETE (static-only, as scoped)

**OUT-OF-SCOPE ALTERNATE SELECTION:** 4 papers — preserved separately in `archived_conflicting_run/`, excluded from this pilot because it violated the predefined folder scope (drew from `experimental` and `simulation papers`)

**EXTRACTION:** Completed (5/5 papers, 2 genuinely operational extraction paths compared)

**EVIDENCE REGISTER:** Completed (`PILOT_SCIENTIFIC_EVIDENCE.xlsx`, 11 sheets)

**MATLAB TRACEABILITY:** Completed (static code inspection only, no execution)

**Artifacts (all under `C:\Users\vasan\OneDrive\Desktop\self healinh\claude_code project\01_literature\pilot\`):**
- `PILOT_PAPER_SELECTION.md`
- `PILOT_PAPER_SELECTION_CONFLICTING_VERSION.md`
- `PILOT_SELECTION_INTEGRITY_CHECK.md`
- `PILOT_SCIENTIFIC_EVIDENCE.xlsx`
- `PILOT_LITERATURE_CONFLICTS.csv`
- `PILOT_MATLAB_LITERATURE_TRACEABILITY.csv`
- `PILOT_PDF_EXTRACTION_QC.md`
- `PILOT_FILE_HASHES.csv`
- `PILOT_TOOL_USAGE_LOG.md`
- `STAGE_1_PILOT_REPORT.md` (this file)
- `extracted_text/` (raw + markdown extraction output for all 5 papers)
- `archived_conflicting_run/` (the preserved out-of-scope 4-paper run, untouched)

**NEXT GATE: Awaiting your approval for full 39-paper extraction. Stage 1 as a whole is NOT complete — only this 5-paper pilot is complete.**

**STOP. No further papers processed. No MATLAB code modified. Stage 2 not started.**
