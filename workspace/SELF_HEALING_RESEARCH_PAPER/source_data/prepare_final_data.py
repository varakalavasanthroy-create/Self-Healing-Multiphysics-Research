import json,csv,hashlib,math,shutil
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[2];W=R/'SHC-Research';O=R/'SELF_HEALING_RESEARCH_PAPER';C=W/'MICROCAPSULE_REAL_ANSYS_SIMULATION'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def write(name,rows):
 with (O/'tables'/name).open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
 rows=read(W/'multiphysics/v20261115_02/historical_cfd/matched_regions.csv');matched=[]
 for case in ['CFD01_L0_A07','CFD01_L1_A01','CFD01_L1_A02']:
  subset=[x for x in rows if x['case']==case];r=min(subset,key=lambda x:abs(float(x['time_s'])-9e-6))
  p=W/r['source'];d=np.load(p);geom=json.loads((C/'07_fluent_meshes'/('CFD01_L0' if '_L0_' in case else 'CFD01_L1')/'geometry.json').read_text())
  initial=np.load(W/subset[0]['source']);vol=float(np.sum(d['alpha']*d['areas'])*geom['equivalent_depth_m']);v0=float(np.sum(initial['alpha']*initial['areas'])*geom['equivalent_depth_m'])
  r=dict(r);r.update(independent_total_m3=vol,independent_relative_drift=abs(vol-v0)/v0,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest());matched.append(r)
 write('fluent_matched_9us.csv',matched)
 base=read(W/'imports/analytical-9e20085dd0f6/07_multiphysics_validation/STAGE7_pde_comparison.csv')
 a=float(base[0]['analyticalValue']);b=float(base[0]['pdeValue']);error=abs(a-b)/a
 checks=[{'claim':'Analytical/PDE historical peak difference','source':'STAGE7_pde_comparison.csv','calculated':error,'units':'fraction','status':'A arithmetic recheck of B historical inputs','limitation':'Fresh MATLAB solve blocked by unavailable Symbolic Math Toolbox'},
 {'claim':'240 registered candidates','source':'stage1_20261115_01 status record','calculated':240,'units':'candidate cases','status':'D planned; zero new production Mechanical/Fluent solves','limitation':'Not an executed simulation dataset'}]
 structural=json.loads((W/'research/advanced_multiphysics/v20261109_01/STRUCTURAL_EXECUTION.json').read_text())['cases'];verified=[]
 for c in structural:
  folder=Path(c['folder']); native=folder/'crack.rst';comparison=folder/'independent_comparison.json'
  if not folder.exists():folder=W/'research/advanced_multiphysics/v20261109_01/mechanical'/c['name'];native=folder/'crack.rst';comparison=folder/'independent_comparison.json'
  r=c['comparison'];v={'case':c['name'],'mode':c['family'],'elements':r['elements'],'nodes':r['nodes'],'SIF_error_percent':100*r['signed_SIF_max_normalized_error'],'J_error_percent':100*r['J_relative_error'],'native_rst_exists':native.exists(),'comparison_matches':json.loads(comparison.read_text())==r if comparison.exists() else False,'native_source':str(native.relative_to(R)) if native.exists() else 'Not available','warnings':r['warning_count']};verified.append(v)
 write('structural_native_verification.csv',verified);write('claim_verification.csv',checks)
 material=[{'parameter':'Matrix modulus','MATLAB':'3.40 GPa','CFD':'Fixed wall','quality':'Configured; no target experimental calibration'}, {'parameter':'Matrix Poisson ratio','MATLAB':'0.35','CFD':'Not applicable','quality':'Configured'}, {'parameter':'Shell modulus / Poisson ratio','MATLAB':'3.12 GPa / 0.37','CFD':'Fixed wall','quality':'Configured PMMA surrogate'}, {'parameter':'Core bulk modulus','MATLAB':'1.5 GPa','CFD':'Incompressible fixture','quality':'Configured'}, {'parameter':'Liquid density','MATLAB':'980 kg/m³','CFD':'970 kg/m³','quality':'Distinct conditional inputs'}, {'parameter':'Viscosity','MATLAB':'0.008 Pa s','CFD':'0.004 Pa s','quality':'Distinct assumed working points'}, {'parameter':'Surface tension','MATLAB':'0.032 N/m','CFD':'0.032 N/m','quality':'Assumed'}, {'parameter':'Contact angle','MATLAB':'25°','CFD':'60°','quality':'Uncalibrated; not interchangeable'}, {'parameter':'Shell rupture / interface fracture','MATLAB':'Not calibrated','CFD':'Opening prescribed','quality':'No target failure law'}]
 write('material_parameters.csv',material)
 (O/'source_data/final_data.json').write_text(json.dumps({'matlab_relative_error':error,'matched':matched,'structural':verified,'materials':material},indent=2))
 print('Matched 9 us:',[(r['case'],r['liquid_in_fixed_ROI_m3']) for r in matched]);print('Native Structural matched:',sum(r['comparison_matches'] and r['native_rst_exists'] for r in verified),'/',len(verified))
if __name__=='__main__':main()
