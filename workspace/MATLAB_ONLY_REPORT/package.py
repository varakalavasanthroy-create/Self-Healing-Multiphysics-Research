from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from shutil import copy2
import csv,json,re
import fitz

O=Path(__file__).resolve().parent
stem='MATLAB_ENGINEERING_REPORT'
scan=json.loads((O/'AUDIT_SUMMARY.json').read_text())
counts=scan['counts']
source=O/'final_qa'/f'{stem}.pdf'
with fitz.open(source) as pdf:
    pages=len(pdf)
    page_text=[p.get_text() for p in pdf]
    assert all(len(t.strip())>500 for t in page_text)
    assert all(not re.search(r'(?i)\b(?:FEA|CFD|Fluent|ANSYS|MAPDL|flow analysis|structural mesh)\b',t) for t in page_text)
    assert sum(b[0]<-1 or b[1]<-1 or b[2]>p.rect.width+1 or b[3]>p.rect.height+1 for p in pdf for b in p.get_text('blocks'))==0
    assert len(list((O/'final_qa').glob('page-*.png')))==pages
copy2(source,O/f'{stem}.pdf')
with (O/'SAVED_MAT_ARRAY_INDEX.csv').open(encoding='utf-8-sig') as f:
    arrays=sum(1 for _ in csv.DictReader(f))
with (O/'SAVED_MATLAB_TESTS.csv').open(encoding='utf-8-sig') as f:
    tests=sum(1 for _ in csv.DictReader(f))
readme=f"""# MATLAB engineering report and audit appendices

The {pages}-page report contains 32 numbered equations, six source-linked figures and eleven tables. The PDF is a rendered copy of the editable Word report.

The directory traversal counted {counts['local_files']:,} local file entries in {counts['local_directories']:,} directories, including caches, copies and dependency files. It separately enumerated {counts['archive_files']:,} Claude ZIP file members, including Git metadata. Directory traversal is a metadata audit. MATLAB-focused source and asset indexing excludes unrelated content and dependency trees from detailed parsing.

- DIRECTORY_TREE.txt and PROJECT_TREE.csv give the directory and MATLAB-oriented file maps. AUDIT_SUMMARY.json defines counting scope.
- CLAUDE_IMPORT_COMPARISON.csv compares eligible archive members with the local import. The status reports {counts['claude_byte identical']:,} matching files and {counts['claude_missing path in imported tree']} absent at the corresponding import path. A missing matching path does not establish deletion.
- MATLAB_SOURCE_INDEX.csv indexes {counts['parsed_source_m']:,} parsed source instances across local and archived paths. MATLAB_VARIANTS.csv identifies distinct hashes sharing a basename. Exact duplicate detection uses SHA-256. Same-name variants require explicit MATLAB path precedence.
- MATLAB_IMPLEMENTATION_INDEX.csv lists scoped canonical lines, including declarations and executable statements, with source paths and line numbers. MATLAB_VALIDATION_INDEX.csv extracts matching test and tolerance statements.
- SAVED_MATLAB_TESTS.csv contains {tests} scoped test entries extracted from accepted run receipts. Original receipts contain broader tests and skips.
- MATLAB_TABLE_INDEX.csv summarizes finite numeric columns for selected CSVs by source path. Headers carry their source labels and may not declare units.
- SAVED_MAT_ARRAY_INDEX.csv records {arrays:,} field descriptors read by MATLAB from the accepted run's in-scope phase files. Shapes describe stored HDF5 datasets. MATLAB object records and references are not expanded. Finite values and extrema are computed for directly readable real numeric datasets up to one million elements. NaN in an index field can indicate an unsupported or deliberately unexpanded representation.
- SAVED_SHELL_FIELDS.csv contains the two original analytical arrays and their coordinates, directly read from the Phase 4 MAT file. FIGURE_PROVENANCE.json gives pinned inputs for the charts.
- MATLAB_ASSET_INDEX.csv and FIGURE_GUIDE.md locate model outputs and explain the selected archived plot series. CHECKED_RESULTS.json gives exact checked optimization, sensitivity and fit quantities.

MATLAB was used in read-only mode for saved-array inspection. The report does not claim a fresh model run. Plot reconstruction uses exported MATLAB data and the included reporting script. An individual scientific interpretation for every binary asset, legacy plot, snapshot and result row was not established.
"""
(O/'README.md').write_text(readme,encoding='utf-8')
names=[f'{stem}.pdf',f'{stem}.docx','README.md','report.txt','audit.py','inspect_saved_arrays.m','results.py','build.py','package.py','DIRECTORY_TREE.txt','PROJECT_TREE.csv','AUDIT_SUMMARY.json','CLAUDE_IMPORT_COMPARISON.csv','MATLAB_SOURCE_INDEX.csv','MATLAB_VARIANTS.csv','MATLAB_IMPLEMENTATION_INDEX.csv','MATLAB_VALIDATION_INDEX.csv','MATLAB_TABLE_INDEX.csv','MATLAB_ASSET_INDEX.csv','WORKSPACE_AUDIT_FINDINGS.csv','SAVED_MATLAB_TESTS.csv','SAVED_MAT_ARRAY_INDEX.csv','SAVED_SHELL_FIELDS.csv','FIGURE_GUIDE.md','FIGURE_PROVENANCE.json','CHECKED_RESULTS.json']
archive=O/'MATLAB_ENGINEERING_REVIEW_PACKAGE.zip'
with ZipFile(archive,'w',ZIP_DEFLATED) as z:
    for name in names:
        z.write(O/name,name)
    for path in sorted((O/'figures').iterdir()):
        z.write(path,str(path.relative_to(O)))
with ZipFile(archive) as z:
    assert z.testzip() is None
    print('Verified',len(z.namelist()),'package entries;',pages,'pages;',arrays,'MAT array descriptors;',tests,'saved test entries')
