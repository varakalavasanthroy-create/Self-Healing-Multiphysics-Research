"""Isolated new Mechanical session: import G01 STEP, no solve or model overwrite."""
import json,sys,time
from pathlib import Path
import psutil
BASE=Path(__file__).resolve().parents[1]

def main():
    result={'scope':'Actual G01 STEP geometry import only; no solver execution','case':'G01','status':'BLOCKED','solver_executed':False}
    if psutil.virtual_memory().available<9*1024**3:
        result['reason']='Preserve existing Fluent campaign: less than9GiB available';(BASE/'validation/mechanical_import.json').write_text(json.dumps(result,indent=2));return
    if any((p.info['name'] or '').lower()=='ansyswbu.exe' for p in psutil.process_iter(['name'])):
        result['reason']='Existing Mechanical session present; preserve it';(BASE/'validation/mechanical_import.json').write_text(json.dumps(result,indent=2));return
    from ansys.mechanical.core import launch_mechanical
    m=None
    try:
        m=launch_mechanical(exec_file=r'C:\Program Files\ANSYS Inc\v261\aisol\bin\winx64\AnsysWBU.exe',batch=True,start_timeout=90,allow_input=False,cleanup_on_exit=True)
        path=str(BASE/'cad/v6/G01/G01_Mechanical.step')
        code='import json\ng=Model.GeometryImportGroup.AddGeometryImport()\ng.Import('+repr(path)+')\nbodies=ExtAPI.DataModel.GetObjectsByType(DataModelObjectCategory.Body)\njson.dumps({"body_count":len(bodies),"bodies":[{"name":b.Name,"volume":str(b.Volume)} for b in bodies]})'
        value=m.run_python_script(code)
        result.update(status='EXECUTED_IMPORT',response=value)
    except Exception as e:result.update(status='FAILED',reason=str(e)[:3000])
    finally:
        if m is not None:
            try:m.exit()
            except Exception as e:result['shutdown_error']=str(e)[:500]
    (BASE/'validation/mechanical_import.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)

if __name__=='__main__':main()
