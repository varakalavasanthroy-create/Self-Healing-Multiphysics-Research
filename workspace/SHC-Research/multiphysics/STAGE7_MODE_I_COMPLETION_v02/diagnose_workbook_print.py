"""Read-only diagnostic of the bundled print-layout check mismatch."""
from pathlib import Path
import difflib
import runpy
import xml.etree.ElementTree as ET
from zipfile import ZipFile
here=Path(__file__).resolve().parent
helper=Path('C:/Users/Admin/.codex/plugins/cache/openai-primary-runtime/spreadsheets/26.1205.12249/skills/spreadsheets/container_tools/print_layout.py')
public=runpy.run_path(str(helper))
out=here/'workbook_review/print_diagnostic';out.mkdir(parents=True,exist_ok=True)
with ZipFile(here/'G01_MATLAB_MECHANICAL_COMPARISON.xlsx') as z:
    expected=public['print_parts'](z,outputs=['Comparison','14 stages'],inputs=['Native states'],supports=['MATLAB Python'])
    for name,value in expected.items():
        if ET.canonicalize(z.read(name))==ET.canonicalize(value):continue
        a,b=ET.fromstring(z.read(name)),ET.fromstring(value)
        ET.indent(a);ET.indent(b)
        actual=ET.tostring(a,encoding='unicode');wanted=ET.tostring(b,encoding='unicode')
        for label,text in [('actual',actual),('expected',wanted)]:
            (out/(Path(name).name+'.'+label+'.xml')).write_text(text,encoding='utf8')
        print(name)
        print('\n'.join(difflib.unified_diff(actual.splitlines(),wanted.splitlines(),fromfile='actual',tofile='expected')))
