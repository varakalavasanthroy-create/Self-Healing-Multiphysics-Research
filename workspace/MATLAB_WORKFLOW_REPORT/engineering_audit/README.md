# Engineering report and audit indexes

Open SHC_ENGINEERING_REPORT.pdf or the corresponding editable DOCX. The expanded 23-page report includes 31 numbered equations, 12 annotated figures and source-linked comparison tables. Its companion guide explains the legacy Claude figure series.

The workspace scan indexed 91,453 local files and 2,430 Claude ZIP members, including ZIP Git metadata. It profiled 1,250 distinct local delimited tables and hashed 1,266 distinct local visual files within the size cap. SCAN_SUMMARY.json lists the excluded dependency, private, vendor and metadata directories. SCAN_EXCEPTIONS.csv records read exceptions. The scan does not execute source files or alter solver assets.

- WORKSPACE_FILE_MAP.csv gives paths, categories, sizes and scan status.
- MATLAB_FUNCTION_INDEX.csv lists declarations with line locations.
- ABSOLUTE_PATH_REVIEW.csv flags workstation-specific source paths by location.
- NUMERICAL_TABLE_INDEX.csv gives finite-value counts and extrema for distinct CSV/TSV tables of at most 15 MB. It keeps the original table and column as the reference. It does not assign physical meaning or units to values absent from the header.
- VISUAL_ASSET_INDEX.csv records image, animation and schematic paths. Local assets up to 32 MB were checked for exact duplicate bytes.
- FIGURE_GUIDE.md and RESULT_INDEX.csv explain selected archived and native evidence.

Coverage distinction. The indexes provide discovery across the workspace. The report supplies detailed physical interpretation for selected source-traceable benchmarks and figures. It does not independently interpret every legacy or generated result, native binary frame, workbook or duplicate. No new MATLAB, MAPDL or Fluent production solve was performed for this report.
