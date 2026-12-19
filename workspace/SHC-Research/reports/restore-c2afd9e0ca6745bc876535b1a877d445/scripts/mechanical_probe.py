import json
from pathlib import Path
from ansys.mechanical.core import launch_mechanical
ROOT=Path(__file__).resolve().parents[1]
m=None
try:
    m=launch_mechanical(exec_file=r'C:\Program Files\ANSYS Inc\v261\aisol\bin\winx64\AnsysWBU.exe',batch=True,start_timeout=90,allow_input=False,cleanup_on_exit=True)
    value=m.run_python_script('str(1+1)')
    result={'status':'WORKING','scope':'Mechanical API launch and arithmetic only','response':value}
except Exception as exc:
    result={'status':'BLOCKED','error':str(exc)[:2000]}
finally:
    if m is not None: m.exit()
(ROOT/'reports/mechanical-api.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result))
