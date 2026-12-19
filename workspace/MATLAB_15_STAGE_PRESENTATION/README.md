# MATLAB self-healing microcapsule presentation

Open the deck or PDF in `presentation/`. PowerPoint contains 15 widescreen slides, native equations and presenter notes. The contact sheet previews the whole deck. `Presentation_Quality_Report.md` records the checks and scientific scope.

## Source and figure files

- `source_mapping/Equation_Figure_Mapping.csv` and `.json` map report sections, equations, MATLAB functions, evidence, results and images.
- `source_mapping/Presentation_Source_Manifest.json` records accepted run provenance, source variants, asset hashes, crop bounds and exclusions.
- `figures_extracted/` contains the atlas image objects and the higher-resolution workspace originals or panel crops used in the deck.
- `figures_generated/` describes the diagrams built as editable PowerPoint shapes.
- `rendered_slides/` contains native 1920 × 1080 PowerPoint renders. `quality_checks/` contains quantitative checks and the PDF review contact sheet.

## Regeneration

The Windows build uses PowerPoint desktop, Node.js and Python. Install dependencies with `npm ci --prefix scripts` and `python -m pip install -r scripts/requirements.txt`. Run `powershell -ExecutionPolicy Bypass -File scripts/build.ps1` from this directory to audit sources, build the deck, export it and rerun the automated checks. Keep the presentation directory inside the project workspace for source-level checks.

Set `SHC_REPORT_PDF` and `SHC_ATLAS_PDF` if the input PDFs move. `OFFICE_MML2OMML_XSL` overrides the path to the Office-installed MathML transformation when the Office installation differs. The bundle includes the prepared images and mapping. `scripts/build.ps1 -UsePreparedFigures` rebuilds the presentation and renders using those copies. Plot provenance remains in the manifest.
