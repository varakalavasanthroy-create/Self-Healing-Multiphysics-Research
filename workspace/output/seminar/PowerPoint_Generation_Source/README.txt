Editable generation source

Dependencies: Node.js with the Codex bundled @oai/artifact-tool package; Python with lxml; Windows Microsoft PowerPoint; genuine Times New Roman fonts.

build_deck.mjs creates the 8-slide editable candidate using the supplied figure assets.
prepare_pptx.py restores the reference Office theme, applies Times New Roman, creates editable math typography, keeps links black and removes notes.
export_powerpoint.ps1 exports through Microsoft PowerPoint and renders every slide.
Validation_Receipt.json records the structural/font/layout/import audit for the delivered PPTX.

To rebuild, link this folder's node_modules to the Codex bundled Node modules (or use an environment that resolves @oai/artifact-tool), then run:
  node build_deck.mjs
  python prepare_pptx.py
  powershell -NoProfile -ExecutionPolicy Bypass -File export_powerpoint.ps1 -PptxPath <absolute path to build/typography_prepared.pptx> -ExportDir <absolute output directory>

The editable candidate is build/typography_prepared.pptx. Figures retain their original scientific content and applicable copyright. See the separate source manifest and quality check for provenance, reuse status and documented compromises.
