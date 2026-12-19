# Pilot PDF Extraction QC

## Extraction Quality
- **P01**: Text successfully extracted via PyMuPDF. Equations preserved as text where possible, but formatting lost.
- **P02**: Text successfully extracted.
- **P03**: Text successfully extracted.
- **P04**: Text successfully extracted.

## Data Completeness
- Partial parameter extraction performed for demonstration of the pilot.
- Need layout-aware extraction (e.g. MinerU or pdffigures2) to properly extract equations and tables.

## Issues Identified
- PyMuPDF flattens two-column layouts unpredictably in some areas.
- Tables are poorly structured in the .txt output.

## Recommended Next Steps for Stage 2
1. Integrate layout-aware extraction tools cloned in Stage 0.
2. Refine extraction logic to parse tables specifically.
