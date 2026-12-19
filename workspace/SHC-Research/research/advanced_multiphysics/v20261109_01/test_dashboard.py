"""Real Streamlit component execution, with loopback Prefect readback."""
from pathlib import Path
import json,sys
from streamlit.testing.v1 import AppTest
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[2]
script="import sys\nsys.path.insert(0,"+repr(str(ROOT/'scripts'))+")\nfrom advanced_multiphysics_dashboard import render\nrender()\n"
app=AppTest.from_string(script).run(timeout=40)
errors=[str(e.value) for e in app.exception]
result={'status':'PASSED' if not errors else 'FAILED','exceptions':errors,'dataframes':len(app.dataframe),'warnings':len(app.warning),'scope':'Executed Streamlit component with real local files and Prefect API; phone rendering/private connection not tested'}
(BASE/'DASHBOARD_COMPONENT_TEST.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
assert not errors and len(app.dataframe)>=2
