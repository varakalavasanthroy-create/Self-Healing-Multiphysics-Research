"""Consolidate actual saved-workbook checks and source hashes without editing it."""
import hashlib
import json
from pathlib import Path

here=Path(__file__).resolve().parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(name):return json.loads((here/name).read_text(encoding='utf8'))
saved=read('WORKBOOK_SAVED_CHECKS.json');sources=read('WORKBOOK_SOURCE_RECONCILIATION.json')
reimport=read('WORKBOOK_REIMPORT_CHECK.json');recalc=read('WORKBOOK_RECALCULATION_CHECK.json')
assert saved['status']=='PASS' and sources['status']=='PASS_SAVED_SOURCE_RECONCILIATION'
assert reimport['status']=='PASS_SAVED_ARTIFACT_IMPORT' and recalc['status']=='PASS_ARTIFACT_ENGINE'
book=here/'G01_MATLAB_MECHANICAL_COMPARISON.xlsx'
assert sha(book)==saved['workbook_sha256']==sources['workbook_sha256']
names=['G01_COMPOSITE16_NATIVE_READBACK.json','G01_COMPOSITE64_NATIVE_READBACK.json',
       'matlab/MATLAB_COMPOSITE_TRACE.json','verification/COMPOSITE_TRACE_ALGEBRA.json',
       'STAGE7_ADMISSION.json','FOURTEEN_STAGE_STATUS.json']
helper=Path('C:/Users/Admin/.codex/plugins/cache/openai-primary-runtime/spreadsheets/26.1205.12249/skills/spreadsheets/container_tools/set_default_font.py')
result={'status':'PASS_WORKBOOK_FINAL_VERIFICATION','workbook':str(book),
        'bytes':book.stat().st_size,'sha256':sha(book),'authoring_tool':'Artifact Tool JS',
        'provided_bundle_version':'26.1205.12249','source_sha256':{n:sha(here/n) for n in names},
        'builder_sha256':sha(here/'build_comparison_workbook.mjs'),
        'unmodified_formatter_helper_sha256':sha(helper),
        'saved_font_style_formulas_XML_order_source_and_reimport_checks':'PASS',
        'all_four_saved_sheet_renders_visually_reviewed':'PASS',
        'native_and_mathematical_input_cells_verified':sources['native_and_mathematical_input_cells_verified'],
        'stage_status_rows_verified':sources['stage_status_rows_verified'],
        'cached_comparison_formula_values_verified':sources['comparison_cached_formula_values_verified'],
        'sampled_peak_relative_difference':0.06901160226566654,
        'sampled_peak_screen':'Over 5%, different native positions; retained',
        'physical_Stage7_admitted':False,'native_Excel_application_used':False,
        'new_engineering_solve_dispatched':False,
        'preserved_draft_and_failed_check_records':'workbook_review/ and WORKBOOK_FORMAT_AGENT.log',
        'windows_compatibility':'Process-only missing-fchmod writable-flag adapter. No dependency or global configuration changes.',
        'print_layout_correction':'Repeated bundled formatter canonicalized Print_Area/Print_Titles order; all final checks pass.'}
with (here/'WORKBOOK_FINAL_VERIFICATION.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2)
print(json.dumps(result,indent=2))
