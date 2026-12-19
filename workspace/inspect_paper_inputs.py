import json, pathlib, importlib.util
R=pathlib.Path(r'C:\Users\Admin\Desktop\vasanth_25mem4r27\SHC-Research')
A=R/'research/advanced_multiphysics/v20261109_01'
print('PACKAGES',{k:bool(importlib.util.find_spec(k)) for k in ['docx','reportlab','pypdf','matplotlib','numpy','PIL','h5py']})
c=json.loads((A/'matlab_after/checks.json').read_text());print('CHECK_KEYS',list(c));print('SHELL_KEYS',list(c['shell']) if 'shell' in c else '')
for x in json.loads((A/'FIGURE_MANIFEST.json').read_text()): print('FIG',x['figure_id'],x['outputs'][0])
M=R/'multiphysics/v20261115_01'
for p in M.rglob('*'):
 if p.is_file() and (p.suffix in ['.csv','.json','.m']) and not any(v in str(p) for v in ['baseline_snapshot','portable_regression','08_results']):
  if any(v in p.name.lower() for v in ['slit','benchmark','transport','kernel','execution']): print('NEW',p.relative_to(R))
E=M/'project/08_results/matlab/execution.json'
e=json.loads(E.read_text());print('MATLAB_EXEC_KEYS',list(e));print(json.dumps(e,ensure_ascii=False)[:3800])
F=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION'
import h5py
for rel in ['08_fluent_cases/CFD01_L0_A07/final.dat.h5','08_fluent_cases/CFD01_L0_A07/final.cas.h5']:
 with h5py.File(F/rel,'r') as f:
  found=[]
  def visit(n,v):
   if isinstance(v,h5py.Dataset) and any(s in n.lower() for s in ['flux','face','vof']): found.append((n,v.shape))
  f.visititems(visit);print('H5',rel,found[:65])
