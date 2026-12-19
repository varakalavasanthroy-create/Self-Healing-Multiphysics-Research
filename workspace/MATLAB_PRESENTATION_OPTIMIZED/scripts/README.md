# Rebuild the optimized PowerPoint

The build runs on Windows with Microsoft PowerPoint desktop, Node.js and Python. Run from the presentation output folder.

```powershell
npm install --prefix scripts
python -m pip install -r scripts/requirements.txt
powershell -ExecutionPolicy Bypass -File scripts/build.ps1
```

Keep ``MATLAB_PRESENTATION_OPTIMIZED`` beside the original presentation project and the MATLAB workspace to rebuild the figures and verify the numerical source hashes. The build reads the original project and writes only to the optimized folder.

For a layout-only rebuild from retained assets, pass ``-UsePreparedFigures``. Keep ``Figure_Source_Manifest.json`` and the two figure directories beside the scripts. Set ``OFFICE_MML2OMML_XSL`` if the Office-installed MathML conversion stylesheet is elsewhere. PowerPoint exports the PDF and 1080p PNGs.

The draft uses PptxGenJS for editable text, tables and illustrations. Assembly moves those objects into the stock Office layouts and converts the equation placeholders to native Office Math. The original notes are absent from the new package.
