# STAGE 1.1 — RECONCILIATION OF EXISTING EXTRACTION ARTIFACTS

Three independent extraction efforts exist on disk prior to this task: the 5-paper pilot (P01-P05), the F01-F08 batch (`research/PAPER_BY_PAPER_EXTRACTION/`), and the archived 4-paper conflicting pilot run (`01_literature/pilot/archived_conflicting_run/`). This report compares them against each other and against the frozen 39-document master inventory (`MASTER_PDF_INVENTORY.csv`, doc IDs D01-D39).

## Finding 1: F03/F08 are byte-identical to pilot P04/P03 — no real conflict to resolve

Direct `diff` (exit code 0, zero differences) and SHA-256 comparison confirm:
- `F03_1-s2.0-S0263822318305518-main.pdf.md` == `P04_pymupdf4llm.md` (SHA-256 `67977f12...`)
- `F08_desrumaux-...-eshelby-tensor.pdf.md` == `P03_pymupdf4llm.md` (SHA-256 `a3d4e0ab...`)

These are not two independently-produced representations disagreeing with each other — they are the exact same output. Whatever process produced the F01-F08 batch used the same extraction tool/output as this session's pilot for these two papers (or copied it). **No content decision is required for D03 and D08** — both representations are already identical and can be treated as a single, mutually-confirmed extraction.

## Finding 2: The remaining 6 F-files (F01, F02, F04-F07) are legitimate, previously-unseen extractions

Spot-checked all 6 for content legitimacy (not just presence): each opens with a correct, real paper title/journal header consistent with its filename, formatted in the same PyMuPDF4LLM-style markdown (headers, superscript tags) as this session's own pilot output. Notably, two of these are directly high-value for the project's crack-encounter modeling:
- **F04** (`1-s2.0-S0307904X21004145-main.pdf`) — "Geometrical probability of a capsule hitting irregular crack networks: Application to capsule-based..."
- **F05** (`10.1515_secm-2022-0207.pdf`) — "A probability characteristic of crack intersecting with embedded microcapsules in capsule-based self-healing"

Both are directly relevant to `phase5/encounterProbability.m` in the MATLAB project. **Decision: accept F01, F02, F04, F05, F06, F07 as valid Stage 1 extractions.** Tool provenance for these 6 is not independently confirmable (no tool-usage log accompanies the F01-F08 batch), but content legitimacy is confirmed by direct inspection — recorded as `ACCEPTED — PROVENANCE UNVERIFIED, CONTENT SPOT-CHECKED LEGITIMATE`, not silently upgraded to the same confidence as the pilot's own logged extractions.

## Finding 3: A THIRD overlap was discovered — D01 also exists in the archived conflicting run, via a DIFFERENT tool

`archived_conflicting_run/extracted_015157_1_5.0160256.pdf.txt` (37,907 bytes, plain text, contains "View / Online / Export / Citation" UI boilerplate — consistent with a webpage/browser-based capture rather than direct PDF parsing) is a genuinely different extraction of the same source PDF as **F01** (39,307 bytes, clean PyMuPDF4LLM markdown, no UI artifacts). This is a real, useful cross-validation pair — not a conflict requiring a "winner," since the two can be compared for consistency once D01 enters equation/parameter extraction (Stage 1.6-1.7). **Decision: keep both, reference F01 as primary (cleaner format, consistent with the rest of the corpus's tooling), retain the archived plain-text version as a secondary cross-check source.**

## Finding 4: The archived run's other 3 papers (D17, D24, D37) are legitimate and were not otherwise covered

Spot-checked `extracted_1-s2.0-S0020768317305024-main.pdf.txt` (D24, pmma — "A cohesive-zone crack healing model..."), `extracted_1-s2.0-S1359835X22003803-main.pdf.txt` (D37, simulation papers — "Fatigue damage modeling in laminated composite..."), and `extracted_s41598-019-54242-7.pdf.txt` (D17, experimental — "Tracking capsule activation and crack healing..."). All three open with correct, legitimate real-paper headers. **Decision: accept all 3 into the corpus coverage.** Same caveat as Finding 2 — tool provenance unverified, content legitimacy confirmed.

## Consolidated corpus coverage after reconciliation

| Status | Doc IDs | Count | Source |
|---|---|---|---|
| Covered — pilot (PyMuPDF4LLM, logged, spot-checked) | D26, D29, D31 | 3 | `01_literature/pilot/extracted_text/` (P01, P02, P05) |
| Covered — pilot + F-batch identical (cross-confirmed) | D03, D08 | 2 | Both `01_literature/pilot/` and F01-F08 batch agree exactly |
| Covered — F-batch only (accepted, provenance unverified) | D01, D02, D04, D05, D06, D07 | 6 | `research/PAPER_BY_PAPER_EXTRACTION/` |
| Covered — archived run only (accepted, provenance unverified) | D17, D24, D37 | 3 | `01_literature/pilot/archived_conflicting_run/` |
| **Total already covered** | | **14** | |
| **Untouched — require new extraction** | D09-D16, D18-D23, D25, D27, D28, D30, D32-D34, D35, D36, D38, D39 | **25** | Not yet processed by any prior effort |

No file was deleted, overwritten, or silently merged. All three prior extraction efforts remain on disk exactly as found.
