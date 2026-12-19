# MATLAB engineering report and audit appendices

The 20-page report contains 32 numbered equations, six source-linked figures and eleven tables. The PDF is a rendered copy of the editable Word report.

The directory traversal counted 776,625 local file entries in 82,229 directories, including caches, copies and dependency files. It separately enumerated 2,430 Claude ZIP file members, including Git metadata. Directory traversal is a metadata audit. MATLAB-focused source and asset indexing excludes unrelated content and dependency trees from detailed parsing.

- DIRECTORY_TREE.txt and PROJECT_TREE.csv give the directory and MATLAB-oriented file maps. AUDIT_SUMMARY.json defines counting scope.
- CLAUDE_IMPORT_COMPARISON.csv compares eligible archive members with the local import. The status reports 1,145 matching files and 32 absent at the corresponding import path. A missing matching path does not establish deletion.
- MATLAB_SOURCE_INDEX.csv indexes 10,671 parsed source instances across local and archived paths. MATLAB_VARIANTS.csv identifies distinct hashes sharing a basename. Exact duplicate detection uses SHA-256. Same-name variants require explicit MATLAB path precedence.
- MATLAB_IMPLEMENTATION_INDEX.csv lists scoped canonical lines, including declarations and executable statements, with source paths and line numbers. MATLAB_VALIDATION_INDEX.csv extracts matching test and tolerance statements.
- SAVED_MATLAB_TESTS.csv contains 74 scoped test entries extracted from accepted run receipts. Original receipts contain broader tests and skips.
- MATLAB_TABLE_INDEX.csv summarizes finite numeric columns for selected CSVs by source path. Headers carry their source labels and may not declare units.
- SAVED_MAT_ARRAY_INDEX.csv records 1,653 field descriptors read by MATLAB from the accepted run's in-scope phase files. Shapes describe stored HDF5 datasets. MATLAB object records and references are not expanded. Finite values and extrema are computed for directly readable real numeric datasets up to one million elements. NaN in an index field can indicate an unsupported or deliberately unexpanded representation.
- SAVED_SHELL_FIELDS.csv contains the two original analytical arrays and their coordinates, directly read from the Phase 4 MAT file. FIGURE_PROVENANCE.json gives pinned inputs for the charts.
- MATLAB_ASSET_INDEX.csv and FIGURE_GUIDE.md locate model outputs and explain the selected archived plot series. CHECKED_RESULTS.json gives exact checked optimization, sensitivity and fit quantities.

MATLAB was used in read-only mode for saved-array inspection. The report does not claim a fresh model run. Plot reconstruction uses exported MATLAB data and the included reporting script. An individual scientific interpretation for every binary asset, legacy plot, snapshot and result row was not established.
