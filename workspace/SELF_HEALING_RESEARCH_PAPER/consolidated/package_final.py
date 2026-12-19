from pathlib import Path
import shutil,json,zipfile,hashlib
import fitz
O=Path(__file__).resolve().parent
B=O.parents[1]/'SHC-Research/reports/paper_draft/v20261116_01'
shutil.copy2(O/'page_review/CONSOLIDATED_RESEARCH_PAPER.pdf',O/'CONSOLIDATED_RESEARCH_PAPER.pdf')
shutil.copy2(B/'RESULT_EVIDENCE_LEDGER.csv',O/'RESULT_EVIDENCE_LEDGER.csv')
shutil.copy2(B/'MATLAB_ANSYS_RESULT_COMPARISON.xlsx',O/'MATLAB_ANSYS_RESULT_COMPARISON.xlsx')
d=fitz.open(O/'CONSOLIDATED_RESEARCH_PAPER.pdf')
text='\n'.join(p.get_text() for p in d)
assert len(d)==13
assert 'McDonald et al. [15]' in text and 'Peng et al. [18]' in text
assert '<i>' not in text
pages=json.loads((O/'MANUSCRIPT_CONTENT.json').read_text(encoding='utf8'))
abstract=pages[0][next(i for i,b in enumerate(pages[0]) if b[0]=='h' and b[1]=='Abstract')+1][1]
qa=f'''# Manuscript readiness check

Completed professor-review draft: 13 pages, 10 evidence-linked figures, 8 tables, 5 numbered editable equations, and 20 cited bibliographic records. Abstract: {len(abstract.split())} words.

Paper 3 is the foundation; Paper 1 supplies source-checked mathematical/literature context. The auxiliary DOCX is not assumed to have a particular AI author. Unsupported sensitivity and automation assertions were excluded.

The pre-edit comparison records 25 claim groups. The quantitative ledger records 73 paragraph/table claim groups; the source ledger pins 150 original files, all checked unchanged. These are grouped claims rather than 73 independent experiments.

The PDF was exported from the delivered DOCX with LibreOffice. All 13 pages were rendered and visually inspected for text, figures, tables, equations, and references. Repeated headers accompany tables that continue across pages. No out-of-page text boxes were found. Final citation-table remapping and italic-markup cleanup were checked in the exported PDF.

Scientific status: historical numerical evidence with current arithmetic/eigenvalue/inventory checks, not fresh production solves. No capsule-rupture, curing, healing-efficiency or toughness-recovery validation is claimed. The 240 candidates remain unexecuted production cases. Controlled CFD spatial convergence, absolute-pressure/cavitation admissibility, native neck flux and target material calibration remain open.

Bibliographic metadata is DOI-backed; original full-text scientific applicability is narrower than metadata verification. The missing original Peng PDF is explicitly disclosed. Author affiliation, funding, contributions and institutional AI-assistance disclosure require researcher confirmation before submission.

See REMAINING_RESEARCH_TASKS.md for the concrete research programme. This is suitable for professor review, not a claim of a fully validated journal submission.
'''
(O/'MANUSCRIPT_READINESS_CHECK.md').write_text(qa,encoding='utf8')
(O/'README.md').write_text('''# Consolidated professor-review manuscript

Open CONSOLIDATED_RESEARCH_PAPER.pdf or its editable DOCX counterpart. Paper 3 is the principal manuscript.

- CLAIM_COMPARISON_BEFORE_EDIT.csv and COMPARISON_SUMMARY.md: draft comparison and contradictions.
- QUANTITATIVE_CLAIM_LEDGER.csv: manuscript claim groups and source pointers.
- SOURCE_HASH_LEDGER.csv / RESULT_EVIDENCE_LEDGER.csv: original pinned numerical, figure and solver evidence.
- references.bib and references_metadata.json: bibliography and DOI metadata.
- figures/: genuine solver plots and explicitly identified schematics; provenance is included.
- MATLAB_ANSYS_RESULT_COMPARISON.xlsx: retained original comparison workbook.
- CFD_RECHECK.json and source_verification.json: current independent checks.
- MANUSCRIPT_READINESS_CHECK.md: quality checks and scope.
- REMAINING_RESEARCH_TASKS.md: specific work still required.

Original native solver files remain in SHC-Research at the ledger paths. This package does not duplicate the complete large native workspace. Scripts retain project-relative dependencies; the task-local LibreOffice renderer is excluded from the portable review archive. No original solver data were overwritten.
''',encoding='utf8')
exclude={'renderer','lo-profile','qa','page_review','__pycache__'}
target=O.parent/'CONSOLIDATED_PROFESSOR_REVIEW_PACKAGE.zip'
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
 for p in O.rglob('*'):
  if p.is_file() and not (set(p.relative_to(O).parts)&exclude):z.write(p,'consolidated/'+str(p.relative_to(O)))
print('Final pages:',len(d),'abstract words:',len(abstract.split()),'package bytes:',target.stat().st_size)
