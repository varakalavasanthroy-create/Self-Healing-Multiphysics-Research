# PILOT SELECTION INTEGRITY CHECK

Performed after discovering that a concurrent process had overwritten `PILOT_PAPER_SELECTION.md` and `PILOT_FILE_HASHES.csv` with a different (out-of-scope) 4-paper pilot run. That run's outputs were archived intact to `archived_conflicting_run/` rather than deleted. `PILOT_FILE_HASHES.csv` was rebuilt from the live source files. All checks below are against the restored, authoritative 5-paper selection.

| Paper_ID | Filename | Actual_Folder | Extracted_Output_Exists | Hash_Exists | Hash_Matches | Selection_Scope_OK | Extraction_Source_Matches | Status |
|---|---|---|---|---|---|---|---|---|
| P01 | `s11340-006-9659-3.pdf` | `pmma` (confirmed via directory listing) | Yes (`P01_pymupdf4llm.md`, `P01_rawpymupdf.txt`) | Yes | Yes (recomputed SHA-256 matches rebuilt CSV) | Yes | Yes | VALID |
| P02 | `materials-14-03057-v2.pdf` | `pmma` (confirmed via directory listing) | Yes | Yes | Yes | Yes | Yes | VALID |
| P03 | `desrumaux-et-al-2001-...eshelby-tensor.pdf` | `analytical papers` (confirmed via directory listing) | Yes | Yes | Yes | Yes | Yes | VALID |
| P04 | `1-s2.0-S0263822318305518-main.pdf` | `analytical papers` (confirmed via directory listing) | Yes | Yes | Yes | Yes | Yes | VALID |
| P05 | `Sensitivity of PMMA nanoindentation measurements to strain rate.pdf` | `pmma` (confirmed via directory listing) | Yes | Yes | Yes | Yes | Yes | VALID |

All 5 papers: **VALID**. No mismatches, no missing outputs, no blocked items.

Note: an automated string-match heuristic used during the first integrity pass produced a false `folder_ok=False` for P03/P04 due to a bug in the check string itself (backslash-escaping artifact), not a real data problem — corrected by a manual re-check against the actual `ls` directory listing captured earlier in this session, which unambiguously placed both files under `analytical papers`.

## What this integrity check does NOT claim
- It does not re-validate the scientific content of the extracted text (that is covered in `PILOT_PDF_EXTRACTION_QC.md` and the evidence register).
- It does not confirm the archived conflicting run's own hashes/extraction are correct — those were preserved as-is, unverified, for a possible future STAGE 1A-EXTENDED review.
