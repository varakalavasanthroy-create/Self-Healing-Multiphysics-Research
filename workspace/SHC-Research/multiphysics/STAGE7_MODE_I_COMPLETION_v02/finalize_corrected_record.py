"""Record completed recovery without overwriting the stopped one-shot receipts."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
def source(path):
    with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    return {'path':path.as_posix(),'bytes':path.stat().st_size,'sha256':sha}
def read(name):return json.loads((HERE/name).read_text(encoding='utf8'))

if __name__=='__main__':
    assert read('WHOLE_FACE_VECTOR_GAP_CERTIFICATE.json')['all_saved_parent_fields_certified']
    assert not read('STAGE7_ADMISSION.json')['physical_Stage7_admitted']
    required=['G01_COMPOSITE16_NATIVE_READBACK.json','G01_COMPOSITE64_NATIVE_READBACK.json',
              'WHOLE_FACE_VECTOR_GAP_CERTIFICATE.json','STAGE7_ADMISSION.json','STAGE7_SCOPE_CLARIFICATION.json',
              'WORKBOOK_FINAL_VERIFICATION.json','EXECUTION_AND_FINDINGS.md','NATIVE_EXECUTION_MANIFEST.json',
              'PRESERVED_240_CASE_REGISTRY.csv']
    assert all((HERE/n).is_file() for n in required)
    screenshot=HERE/'actual_gui_screenshots/Workbench_G01_Composite64.png'
    assert screenshot.is_file()
    gui={'observed_date_client':'2026-12-07','Workbench_solved_project_reopened':True,
      'project':'D:/SHC-Research-Backups/STAGE7_MODE_I_COMPLETION_v02/G01_COMPOSITE64/G01_Composite64_Equilibrium.wbpj',
      'observed_window_title':'G01_Composite64_Equilibrium - Workbench',
      'observed_schematic_model_solution_results_green_checks':True,
      'screenshot':source(screenshot),
      'Mechanical_graphical_open_requested':True,
      'additional_Mechanical_GUI_inspection':'BLOCKED_BY_WINDOWS_SECURITY_PERMISSION_PROMPT',
      'security_prompt_dismissed_by_agent':False,'security_settings_changed':False,
      'native_simulations_repeated_for_GUI':False,
      'resource_check_before_GUI':{'available_RAM_GiB':19.27450942993164,'free_C_GiB':82.87251281738281,
         'free_D_GiB':625.1216201782227,'competing_solvers':[]}}
    with (HERE/'GUI_REOPEN_READBACK.json').open('x',encoding='utf8') as f:json.dump(gui,f,indent=2)
    receipt={'status':'CORRECTED_NATIVE_ANALYSIS_AND_PRESENTATION_COMPLETE',
       'recorded_utc':datetime.now(timezone.utc).isoformat(),
       'historical_stopped_receipts_preserved':['POSTPROCESSING_COMPLETION.json','DELIVERY_COMPLETION.json'],
       'recovery':'Corrected parent-trace adapter; native data and all frozen thresholds retained.',
       'native_solve_repeated_for_recovery':False,
       'physical_Stage7_admitted':False,
       'package_verification':'See PACKAGE_VERIFICATION.json after local ZIP assembly.',
       'sources':[source(HERE/name) for name in required]}
    with (HERE/'CORRECTED_ANALYSIS_COMPLETION.json').open('x',encoding='utf8') as f:json.dump(receipt,f,indent=2)
    print(json.dumps({'status':receipt['status'],'sources':len(receipt['sources'])},indent=2))
