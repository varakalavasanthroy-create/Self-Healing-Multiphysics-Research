# STAGE 1.4 — EXTRACTION PIPELINE DECISION

**Chosen pipeline: PyMuPDF4LLM (with its automatic RapidOCR fallback for image-only pages), as demonstrated and QC'd in the 5-paper pilot.**

## Why
- The only genuinely operational extraction path verified on this machine (see `00_governance/PLUGIN_CAPABILITY_AUDIT.md`).
- Handled both text-layer PDFs and a fully-scanned PDF (P05) correctly in the pilot, with OCR output spot-checked against expected content (title, abstract, DOI, numeric values all verified correct).
- Produces clean, structured markdown (headers, tables, superscripts) — consistent with the format independently found in the F01-F08 batch, suggesting it is a reasonable de facto standard for this project already.

## Alternatives rejected (not operational, not re-attempted)
- **MinerU 4.0.6** — `ModuleNotFoundError` on its expected API.
- **PDF-Extract-Kit** — imports but has no cached model weights; would require an unauthorized download.
- **pdffigures2** — blocked, no JDK/sbt.

## Known limitation carried forward
Symbolic equations are not reliably captured by this pipeline — every equation reference found during Stage 1.6 will be recorded with page/section provenance and `AMBIGUOUS_EXTRACTION` unless the surrounding prose is sufficient to state the mechanism, consistent with the pilot's approach. No equation will be guessed or silently corrected.

## Scope for the current extraction run (Stage 1.5)
25 documents (D09-D16, D18-D23, D25, D27, D28, D30, D32-D34, D35, D36, D38, D39 per `STAGE1_1_RECONCILIATION_REPORT.md`) — the papers with no prior extraction from any source. Output goes to `01_literature/full_corpus/extracted_text/`, named `<Doc_ID>_pymupdf4llm.md` to match the master inventory's ID scheme.
