from pathlib import Path
import json,csv
R=Path(__file__).resolve().parents[2]/'SHC-Research'
for folder in ['MICROCAPSULE_REAL_ANSYS_SIMULATION/14_numerical_verification','MICROCAPSULE_REAL_ANSYS_SIMULATION/10_postprocessing','multiphysics/v20261115_01/project/08_results/matlab']:
 p=R/folder
 print('FOLDER',folder)
 if p.exists():
  for f in p.rglob('*'):
   if f.is_file() and f.suffix in ['.json','.csv','.npz']:print(str(f.relative_to(R)),f.stat().st_size)
for f in R.rglob('*'):
 if f.is_file() and f.suffix in ['.csv','.json'] and any(x in f.name.lower() for x in ['mesh_comparison','refinement','inventory_history','matched','mass_balance']):
  if not any(x.startswith('.') for x in f.relative_to(R).parts):print('MATCH',str(f.relative_to(R)))
