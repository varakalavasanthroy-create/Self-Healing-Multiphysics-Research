from pathlib import Path
from shutil import copy2
from zipfile import ZipFile, ZIP_DEFLATED
import json

base = Path(__file__).resolve().parent
out = base / 'engineering_audit'
summary = json.loads((out/'SCAN_SUMMARY.json').read_text())
stem = 'SHC_ENGINEERING_REPORT'
copy2(out/'qa'/f'{stem}.pdf',out/f'{stem}.pdf')
for name in ['FIGURE_GUIDE.md','RESULT_INDEX.csv','ARCHIVE_COMPARISON.json','engineering_appendix.txt','report_source.txt']:
    copy2(base/name,out/name)
counts = summary['counts']
local = sum(value for key,value in counts.items() if not key.startswith('ZIP '))
archive = sum(value for key,value in counts.items() if key.startswith('ZIP '))
notes = f"""# Engineering report and audit indexes

Open SHC_ENGINEERING_REPORT.pdf or the corresponding editable DOCX. The expanded 23-page report includes 31 numbered equations, 12 annotated figures and source-linked comparison tables. Its companion guide explains the legacy Claude figure series.

The workspace scan indexed {local:,} local files and {archive:,} Claude ZIP members, including ZIP Git metadata. It profiled {summary['unique_profiled_tables']:,} distinct local delimited tables and hashed {summary['hashed_unique_local_visuals']:,} distinct local visual files within the size cap. SCAN_SUMMARY.json lists the excluded dependency, private, vendor and metadata directories. SCAN_EXCEPTIONS.csv records read exceptions. The scan does not execute source files or alter solver assets.

- WORKSPACE_FILE_MAP.csv gives paths, categories, sizes and scan status.
- MATLAB_FUNCTION_INDEX.csv lists declarations with line locations.
- ABSOLUTE_PATH_REVIEW.csv flags workstation-specific source paths by location.
- NUMERICAL_TABLE_INDEX.csv gives finite-value counts and extrema for distinct CSV/TSV tables of at most 15 MB. It keeps the original table and column as the reference. It does not assign physical meaning or units to values absent from the header.
- VISUAL_ASSET_INDEX.csv records image, animation and schematic paths. Local assets up to 32 MB were checked for exact duplicate bytes.
- FIGURE_GUIDE.md and RESULT_INDEX.csv explain selected archived and native evidence.

Coverage distinction. The indexes provide discovery across the workspace. The report supplies detailed physical interpretation for selected source-traceable benchmarks and figures. It does not independently interpret every legacy or generated result, native binary frame, workbook or duplicate. No new MATLAB, MAPDL or Fluent production solve was performed for this report.
"""
(out/'README.md').write_text(notes,encoding='utf-8')
archive_path = out/'SHC_ENGINEERING_REVIEW_PACKAGE.zip'
with ZipFile(archive_path,'w',ZIP_DEFLATED) as z:
    for p in sorted(out.iterdir()):
        if p.is_file() and p != archive_path and p.name != 'P08_CFD_numerical_sensitivity.docx':
            z.write(p,p.name)
    for name in ['audit_workspace.py','build_report.py','package_audit.py','PDE_PEAK.png','FINITE_SLIT.png']:
        z.write(base/name,name)
with ZipFile(archive_path) as z:
    assert z.testzip() is None
print(f'{local:,} local files, {archive:,} archive members. Package verified.')
