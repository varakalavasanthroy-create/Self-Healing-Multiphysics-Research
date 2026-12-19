# Professor-review research package

Execution ID: paper_draft_v20261116_01. Date: 2026-11-16. Primary artifact: DRAFT_RESEARCH_PAPER.pdf (12 pages).

## Delivered
- PDF, editable DOCX, XeLaTeX source; 10 manuscript figure placements, plus one additional corrected comparison figure in RESEARCH_FIGURES. Graphical abstract is schematic; contours derive from actual saved solver fields.
- Six-sheet comparison workbook with recalculated formulas and independent cached-value checks.
- Evidence ledger, figure source/output hashes, citation applicability, root-cause CSVs/reports and missing experimental validation.
- MATLAB finite-reservoir/network sources and their previously executed test records. These records are not a new MATLAB or ANSYS execution in this authoring step.

## Actual status
Elastic fixed-crack and intact-shell benchmarks: CROSS_VERIFIED with stated restrictions. CFD: EXECUTED diagnostic with unresolved spatial sensitivity. Historical 4um screen: FAILED. Shell rupture, cure, mechanical recovery and physical validation: NOT ESTABLISHED. New native face-flux/units readback: BLOCKED by existing OS heavy-solver byte lock. No lock bypass, solver restart, physical-property tuning or acceptance-threshold change was performed.

## Reproduce safely
Keep native research sources at the root identified in RESULT_EVIDENCE_LEDGER.csv. Use a NEW output directory and set SHC_RESEARCH_ROOT to the existing SHC-Research root and SHC_PAPER_OUTPUT to that new directory; do not regenerate into this delivered version.

1. Run REPRODUCTION_SCRIPTS/build_paper_evidence_20261116.py with existing SHC-Research/.venv/Scripts/python.exe (scientific plots/independent numerical reductions).
2. Run author_paper_20261116.py with the bundled document Python runtime recorded in PACKAGE_VERIFICATION.json.
3. Run render_paper_math.py with the existing scientific venv; run render_paper_pdf.py and review_paper_layout.py with the bundled document Python runtime.
4. Copy create_comparison_workbook.mjs to the new paper directory, connect node_modules to the bundled dependency directory, and run it with bundled Node. Preserve the research root's existing reports/paper_draft/version nesting when reproducing the workbook, because its source root is resolved relative to that location.
5. Recheck PDF pages, figure provenance, numerical claims, formulas and original source hashes. Run the project's workflows.evidence_research.verify_baseline() under the existing scientific venv.

The .tex source targets XeLaTeX with Times New Roman and Cambria Math. XeLaTeX is not installed/tested here. The delivered PDF was rendered using bundled reportlab and visually inspected through Poppler page images. LibreOffice is absent. Native Word COM export stalled; only owned hidden export instances were stopped. DOCX structure, native equation count and embedded images were checked, but Word visual pagination remains unverified. No Office/security policy was changed.

Native solver case/data and transcripts remain in their original directories; this package contains paths/hashes rather than duplicating large solver datasets or licensed documents. Do not relaunch native jobs from an LLM loop. Any future simulation must use existing Prefect scheduling, concurrency and physical-evidence gates.
