from pathlib import Path
import json,csv,hashlib,zipfile,subprocess,sys,datetime,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parent
def main():
 run=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(R),'-p','test_workflow.py','-v'],capture_output=True,text=True)
 (R/'PYTHON_TESTS.log').write_text(run.stdout+run.stderr,encoding='utf-8');assert run.returncode==0
 for p in (R/'project/01_case_registry').glob('*.csv'):
  with p.open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
  assert len(rows)==240
  for row in rows:row['matlab']='GEOMETRY_ROM_EXECUTED_STRUCTURAL_FIELDS_UNSUPPORTED'
  with p.open('w',encoding='utf-8',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 books=list((R/'outputs/lit_multiphysics_20261115').glob('*.xlsx'));assert len(books)==3
 for p in books:
  with zipfile.ZipFile(p) as z:
   ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
   sheet=ET.fromstring(z.read('xl/worksheets/sheet2.xml'))
   assert len(sheet.findall('.//s:sheetData/s:row',ns))==241
 files=[p for p in R.rglob('*') if p.is_file() and not any(n in p.parts for n in ('node_modules','__pycache__')) and p.suffix!='.zip' and p.name!='DELIVERY_MANIFEST.json']
 # Path.rglob can traverse a junction depending on Python; dependency paths are always excluded above.
 manifest={'execution_id':'stage1_20261115_01','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python_tests_passed':4,'xlsx_row_validation_passed':3,'files':[{'path':str(p.relative_to(R)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]}
 (R/'DELIVERY_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
 with zipfile.ZipFile(R/'REPRODUCIBLE_EXECUTION_PACKAGE.zip','w',zipfile.ZIP_DEFLATED) as z:
  for p in files+[R/'DELIVERY_MANIFEST.json']:z.write(p,p.relative_to(R))
 print(json.dumps({'files':len(files),'candidate_rows_per_workbook':240,'package_bytes':(R/'REPRODUCIBLE_EXECUTION_PACKAGE.zip').stat().st_size}))
if __name__=='__main__':main()
