# PILOT PDF EXTRACTION QC REPORT

## Tools actually tested (operationally verified, no model downloads performed)

| Tool | Version | Status |
|---|---|---|
| PyMuPDF (raw `.get_text()`) | 1.28.2 | **Operational** — used as the baseline/raw extraction path |
| PyMuPDF4LLM (`to_markdown`) | bundled with PyMuPDF 1.28.2 install | **Operational** — structured markdown extraction; internally invoked RapidOCR automatically on image-heavy pages |
| RapidOCR (via PyMuPDF4LLM's internal fallback) | bundled backend, version not independently queried | **Operational**, invoked automatically — not manually configured by the assistant |
| MinerU | 4.0.6 (pip package) | **NOT USABLE for this pilot** — `from mineru.cli.common import do_parse` raised `ModuleNotFoundError`; the installed package's API does not match the expected CLI/pipeline entry point. Not worked around; no model weights downloaded. |
| PDF-Extract-Kit | repo present, `pdf_extract_kit` module imports cleanly | **NOT USABLE for this pilot** — import succeeds but no cached OCR/layout model weights were found on disk (`find` for weight files returned nothing); running its actual document pipeline would require downloading models, which was not authorized for this pilot. |
| pdffigures2 | cloned only | **BLOCKED** (confirmed again) — no `java`/`sbt` found on PATH. |

Per the pilot's own rule 9: a package importing without error is **not** equivalent to a tool being operational for extraction. MinerU and PDF-Extract-Kit are both reported here as `NOT USABLE FOR THIS PILOT`, not `FUNCTIONAL`.

## Per-paper extraction results (raw PyMuPDF text vs. PyMuPDF4LLM structured markdown, both genuinely run)

| Paper | Pages | Raw chars | Markdown chars | OCR triggered? | Notes |
|---|---|---|---|---|---|
| P01 | 9 | 26,788 | 28,389 | Yes, pages 3-7 | Close in size — this PDF has a working text layer; OCR only supplemented image-only figure regions. |
| P02 | 16 | 35,917 | 38,212 | Yes, several pages | Similar — working text layer, OCR fills figure/table image regions. |
| P03 | 22 | 40,005 | 42,823 | Yes, several pages | Same pattern. |
| P04 | 10 | 48,232 | 50,377 | Yes, several pages | Same pattern. |
| P05 | 5 | **1,400** | **20,724** | Yes, nearly every page | **This PDF has essentially no usable text layer** (raw PyMuPDF returned only a repeated Wiley legal/watermark boilerplate line per page, 349 chars x4). PyMuPDF4LLM's automatic OCR fallback recovered the actual scientific content. |

## Spot-check of the P05 OCR recovery (the large raw-vs-markdown gap)

Per the pilot instruction not to treat character count alone as proof of correctness, the OCR'd markdown was read directly and compared against what a human would expect from the paper's known type (a standard Wiley J. Appl. Polym. Sci. research article):

**Recovered correctly:**
- Title: "Sensitivity of PMMA nanoindentation measurements to strain rate" — exact.
- Full abstract text — recovered essentially verbatim and coherent.
- DOI (10.1002/app.41896), received/accepted dates, keywords section, journal citation (J. Appl. Polym. Sci. 2015, 132, 41896) — all correct.
- Body paragraphs (Introduction, Experimental section) — recovered as coherent, readable prose; numerical values (7 strain rates: 0.01, 0.03, 0.05, 0.1, 0.2, 0.3, 0.5 /s; PMMA sheet 5 mm thick; Tg=105 degC; Mw=22,000 g/mol; indentation depth 2000 nm; 45 Hz harmonic frequency) all recovered and internally consistent.

**OCR errors observed:**
- Author byline is garbled ("Tug n  ng  ng  nn n n n hnu") — likely a Chinese-institution author list that RapidOCR could not resolve; **authors are recorded as "NOT FOUND" in the evidence register rather than guessed.**
- Superscript/exponent glyphs sometimes corrupted (e.g. "0.2 s�¹" — the negative-one superscript rendered as a replacement character).
- At least one diacritic name garbled ("Menncík" for what is very likely "Menčík").
- No equations were located in this paper's extracted text at all (this is an experimental nanoindentation paper; it may genuinely contain few/no display equations, or the equations may be in the untested pages 3-5, which contain figures/tables per the OCR log — not independently confirmed either way).

**Conclusion on this spot-check:** the large character-count increase reflects genuine content recovery, not noise duplication or OCR hallucination — but author identity and any embedded mathematical notation on this specific PDF should be treated as low-confidence pending a second-pass manual look at the rendered page images if this paper is carried into the full 39-paper extraction.

## Equation preservation (the weakest link across all 5 papers)

For every equation referenced by section text (P02 Eq.12, Eq.40-48; P04 Eq.2, Eq.3, Eq.5-9), the **prose narrating the equation was recovered**, but the **symbolic equation body itself was not linearly recovered as readable math** by either PyMuPDF's raw text layer or PyMuPDF4LLM's OCR fallback. This is recorded honestly in the Equations sheet as `AMBIGUOUS_EXTRACTION`, per the pilot's explicit rule against silently correcting or guessing equations. Tables fared much better (e.g. P03's Table 1/Table 2 material-property tables were recovered as clean Markdown tables with correct numeric values).

## Table preservation

P03's two material-property tables (Table 1: polyester matrix properties; Table 2: fibre/matrix/interface Weibull parameters) were recovered with correct row/column structure, units, and numeric values (spot-checked against the source excerpt manually).

## Recommended extraction pipeline for the full 39-paper pass

1. **Primary**: PyMuPDF4LLM `to_markdown` (with its automatic OCR fallback) — genuinely operational, no extra setup, recovers text, tables, and structure well; recovers scanned/image-only PDFs adequately for prose but not for embedded math.
2. **Equations**: do not rely on automatic text extraction for equations. Either accept `AMBIGUOUS_EXTRACTION` and record page/equation-number references only (safe default, used in this pilot), or invest separately in a dedicated formula-recognition tool (not yet available/verified on this machine — MinerU and PDF-Extract-Kit, which advertise this capability, are both currently non-operational here).
3. Do not use MinerU or PDF-Extract-Kit until either (a) MinerU's CLI/API mismatch is fixed, or (b) PDF-Extract-Kit's required model weights are deliberately downloaded with your approval.
