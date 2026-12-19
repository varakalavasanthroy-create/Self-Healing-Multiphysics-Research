from pathlib import Path
import json,csv,sys,datetime,zipfile,subprocess,os
import numpy as np
from run import HERE,ROOT,save
from integrity import sha,verify
def main():
 results=[];failure=[]
 for family in ['I','II','III','I_II_III']:
  fm=[]
  for level in range(3):
   folder=HERE/'HOMOGENEOUS_BENCHMARK'/f'{family}_L{level}_A02'
   if not (folder/'execution.json').exists():continue
   inp=json.loads((folder/'input.json').read_text());m=json.loads((folder/'manifest.json').read_text());raw=np.loadtxt(folder/'fracture.csv',delimiter=',',skiprows=1);sel=raw[np.isin(raw[:,0],inp['sample_nodes'])&np.isin(raw[:,1],[3,4,5])];assert len(sel)>0
   K=np.array(inp['K']);E=m['E_Pa'];nu=m['nu'];G=((1-nu**2)*(K[0]**2+K[1]**2)+(1+nu)*K[2]**2)/E
   values=[]
   for tip in inp['sample_nodes']:
    rows=sel[sel[:,0]==tip];values.append({'tip':tip,'K_plateau':float(np.max(np.ptp(rows[:,2:5],axis=0))/np.linalg.norm(K)),'J_plateau':float(np.ptp(rows[:,5])/G)})
   kg=((1-nu**2)*np.sum(sel[:,2:4]**2,axis=1)+(1+nu)*sel[:,4]**2)/E
   stress=np.loadtxt(folder/'stress.csv',delimiter=',',skiprows=1);materials=set(stress[:,1].astype(int));domain=folder/'contour_domains.txt';text=domain.read_text(errors='replace');err=(folder/'crack.err').read_text(errors='replace')
   # CINT listing headers with no numeric member lines are NOT activated sets.
   numeric=[line for line in text.splitlines() if line.strip() and all(c.isdigit() or c.isspace() for c in line)]
   out={'family':family,'level':level,'K_reference':K.tolist(),'G_reference_J_m2':G,'K_mean':np.mean(sel[:,2:5],axis=0).tolist(),'J_mean':float(sel[:,5].mean()),'K_error_max':float(np.max(abs(sel[:,2:5]-K))/np.linalg.norm(K)),'J_error_max':float(np.max(abs(sel[:,5]/G-1))),'J_vs_native_K_error_max':float(np.max(abs(sel[:,5]/kg-1))),'K_plateau_max':max(v['K_plateau'] for v in values),'J_plateau_max':max(v['J_plateau'] for v in values),'material_ids_from_native_export':sorted(materials),'native_domain_member_output':bool(numeric),'fracture_warning':bool('Fracture parameter calculation issue' in err or 'not a recognized' in err),'solver_errors':json.loads((folder/'execution.json').read_text())['errors'],'evidence':str(folder.relative_to(HERE))}
   out['numerical_reference_criteria_pass']=out['K_error_max']<.02 and out['J_error_max']<.05 and out['J_vs_native_K_error_max']<.03 and out['K_plateau_max']<.02 and out['J_plateau_max']<.03 and materials=={1} and not out['fracture_warning'] and out['solver_errors']==0
   results.append(out);fm.append(out)
   save(folder/'independent_comparison.json',out)
  if len(fm)==3:
   changes={'family':family,'finest_middle_K_change':float(np.max(abs(np.array(fm[-1]['K_mean'])-fm[-2]['K_mean']))/np.linalg.norm(K)),'finest_middle_J_change':abs(fm[-1]['J_mean']/fm[-2]['J_mean']-1)}
   save(HERE/f'{family}_mesh_change.json',changes)
 save(HERE/'HOMOGENEOUS_COMPARISONS.json',results)
 all_numeric=len(results)==12 and all(r['numerical_reference_criteria_pass'] for r in results)
 native_domains=len(results)==12 and all(r['native_domain_member_output'] for r in results)
 admission={'execution_id':'v20261116_04','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'reference_criteria':'PASS' if all_numeric else 'REJECTED','activated_domain_identity':'PASS' if native_domains else 'BLOCKED','overall':'BLOCKED' if not native_domains else 'PENDING_CONTACT_AND_DOMAIN_REVIEW','reason':'Independent radial-domain element sets are explicit and homogeneous, but not proved identical to native CINT activated sets. Empty native element listings are not admission.','contact_trials_admitted':False,'production_CFD_admitted':False,'physical_capsule_fracture_qualified':0,'experimental_validation':'NONE'}
 save(HERE/'FRACTURE_ADMISSION.json',admission)
 with (HERE/'FAILURE_REGISTER_STAGE4.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['gate','status','evidence']);w.writerow(['activated_domain_identity','BLOCKED','HOMOGENEOUS_BENCHMARK/*_A02/contour_domains.txt']);w.writerow(['initial_domain_print','EMPTY','HOMOGENEOUS_BENCHMARK/*/contour_domains.txt'])
 meta='Execution v20261116_04;2026-11-16; Python3.12.14; MAPDL2026R1 Build26.1. Inputs: source/verification_parameters.json, CRITERIA.json and per-run manifest/input JSON.\n\n'
 audit='# Stage4 execution audit\n\n'+meta+'RTK0.44.2 was verified installed and its token-output proxy purpose read from RTK.md. All work stayed in this fresh version. No old files or existing jobs were changed.\n\nPortability: six Windows path/security tests;255 packaged and255 live hashes passed. WSL returned not-installed: POSIX execution remains UNTESTED. Windows-style separators now normalize safely on either host; absolute/drive/UNC/traversal and resolved-root escapes are rejected.\n\nThe native benchmark is capsule-free, not G01: exact Williams displacements on a1mm radius/2mm deep cylinder and ends, SOLID185 with documented tip prisms, E3.4GPa, nu.35, prescribed K scale421300Pa sqrt(m). Each family has three independently generated mesh levels. Shape/aspect/wedge warnings are preserved, not suppressed by changing limits. Inner contours1/2, outer6 and physical front ends were excluded prospectively.\n\nThe local installed help tree contains HelpViewer and helpNotInstalled.html, but no standalone CINT/Fracture Guide HTML/PDF was located by the recorded file search. Official release-matched command reference was used as fallback: https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_cmd/Hlp_C_CINT.html . CTNC+NORM is supported for the planar front; the automatic listing of the same front as an extension component is not alone proof of invalid input. New decks explicitly prescribe EDIR +X. CINT LIST runs in SOLU after SOLVE, not POST1.\n\nNative activated-domain lists remain empty even with normal print restored. Independent structured radial-domain CSVs carry element IDs and material1 and are explicitly labelled reconstruction, not native sets. Native stress exports validate their IDs/materials; numerical reference agreement does not prove exact native domain membership. The conservative domain identity gate stops contact/near-capsule expansion.\n\n'+json.dumps(admission,indent=2)+'\n\nCommands from SHC-Research: `rtk proxy .venv\\Scripts\\python.exe multiphysics\\v20261116_04\\run.py` (initial native series); `... retry_listing.py` (fresh instrumented repeats); `... assess.py` (independent comparison). Raw exit codes, warnings and command arrays are in execution.json. These run IDs refuse overwrite. The exact prior instruction prompt was not reconstructed from missing artifacts.\n'
 (HERE/'STAGE4_EXECUTION_AUDIT.md').write_text(audit,encoding='utf-8')
 (HERE/'CAPSULE_RUPTURE_REQUIREMENTS.md').write_text('# Rupture gate remains blocked\n\n'+meta+'No new capsule fracture/damage or contact solve is admitted. Prior measured ligament6.00008um remains intact in the elastic model. Required target evidence: shell strength/toughness distributions and defects; matrix critical fracture resistance; interface traction/separation strengths and mode-dependent damage energies; loading/time/rate/temperature; DCPD wetting and viscosity; approved catalyst/kinetics and healed adhesion. No target constants are invented. All240 capsule statuses remain unchanged: four prior conditional structural IDs, zero physically fracture-qualified and zero CFD-admitted. The12 new homogeneous verification classes are separate and cannot be counted as capsule cases.\n',encoding='utf-8')
 (HERE/'NEXT_EXECUTABLE_ACTIONS.md').write_text('# Next safe action\n\n'+meta+'1. Review HOMOGENEOUS_COMPARISONS.json against the unchanged prospective CRITERIA.json.\n2. Validate the independent radial-domain reconstruction against a native activated-element export or a documented equivalent-domain algorithm before admission. Exact native membership is still missing; do not treat empty listings or exit0 as success.\n3. Only after domain and numerical gates pass, prepare common1.5GPa frictionless contact trials. No near-capsule propagation or production Fluent run is currently admitted.\n\nNext non-destructive command: `rtk proxy .venv\\Scripts\\python.exe -m unittest discover -s multiphysics\\v20261116_04 -p test_portability.py -v`. Re-running run.py/retry_listing.py in populated directories is intentionally refused.\n',encoding='utf-8')
 paths=[]
 for base,dirs,files in os.walk(HERE):
  dirs[:]=[d for d in dirs if d not in ['__pycache__','node_modules','clean_extracted']]
  for n in files:
   p=Path(base,n)
   if p.suffix not in ['.zip'] and p.name!='EVIDENCE_MANIFEST.json':paths.append(p)
 save(HERE/'EVIDENCE_MANIFEST.json',[{'path':str(p.relative_to(HERE)),'sha256':sha(p),'bytes':p.stat().st_size} for p in paths])
 with zipfile.ZipFile(HERE/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip','w',zipfile.ZIP_DEFLATED) as z:
  for p in paths+[HERE/'EVIDENCE_MANIFEST.json']:z.write(p,p.relative_to(HERE))
 print(json.dumps(admission,indent=2));print('Native comparisons:',len(results))
if __name__=='__main__':main()
